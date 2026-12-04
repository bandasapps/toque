# Prueba de v0.3.0 (Calendario con Eventos Próximos y texto nuevo para Compartir una fecha) con Firebase simulado.
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.3.0.py  (index.html se lee de /home/claude/toque)
# Cubre: sin día elegido y sin fechas hoy → "Eventos Próximos:" + el próximo día con fechas; con fechas hoy → hoy sin prefijo;
# día elegido sin fechas → "No hay fechas ese día" + "Ver Eventos Próximos" (muestra el bloque sin mover el día elegido);
# día con fechas → sus tarjetas; texto para compartir en formato WhatsApp (renglones exactos), vista previa en negrita,
# Copiar texto y link de WhatsApp; local sin barrio ni dirección (usa la zona); Invitad@ también ve el vínculo.
import json, datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
HOY = datetime.datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
D = lambda n: (HOY + datetime.timedelta(days=n)).isoformat()
def banda(n): return {"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
def fecha(org, dia, grilla, libres, tipo="busca", hora="21:00", **o):
    d = {"org":org, "tipo":tipo, "fecha":dia, "hora":hora, "zona":"CABA", "local":"bar", "lugar":"Bar " + org, "loc":"",
         "menores":{"t":"ne", "h":22}, "grilla":[{"id":g} for g in grilla], "libres":libres, "generos":["Rock"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
LOCAL = lambda n, **o: dict({"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}, **o)
F = {"fC": fecha("u2", D(5), ["u2"], 2),
     "fK": fecha("u2", D(3), ["u2","u3"], 0, "cerrada", hora="20:00", zona="Buenos Aires", loc="LT"),
     "fS": fecha("u3", D(9), ["u3","u2"], 0, "cerrada", hora="22:30", loc="LS")}
DB = {"bandas/u1":banda("Uno"), "bandas/u2":banda("ALMAREAS"), "bandas/u3":banda("WANG"),
      "locales/LT":LOCAL("La Trinchera Cultural", zona="Buenos Aires", barrio="Moreno", ig="latrincheracultural",
                         dir="Av. Bartolomé Mitre 3251, B1744IED Moreno, Provincia de Buenos Aires"),
      "locales/LS":LOCAL("Sala Sin Datos")}
F["fK"]["grilla"] += [{"nombre":"NOS ESTÁN QUEMANDO"}, {"nombre":"MURMUR"}]
DB.update({"fechas/" + k: v for k, v in F.items()})
ESPERADO = """Próximo *toque*: *{c}* en *Moreno*

*ALMAREAS* +

*WANG* +

*NOS ESTÁN QUEMANDO* +

*MURMUR*

· *{c}* · en LA TRINCHERA CULTURAL
https://www.instagram.com/latrincheracultural

Av. Bartolomé Mitre 3251, B1744IED Moreno, Provincia de Buenos Aires

https://www.google.com/maps/search/?api=1&query=Av.%20Bartolom%C3%A9%20Mitre%203251%2C%20B1744IED%20Moreno%2C%20Provincia%20de%20Buenos%20Aires%2C%20Moreno%2C%20Buenos%20Aires%2C%20Argentina

(*Moreno* - Buenos Aires)

."""
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860}, timezone_id="America/Argentina/Buenos_Aires", permissions=["clipboard-read","clipboard-write"]); ctx.route("**/*", route)
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    def tab(t):
        for _ in range(4):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(600)
    def ir_mes(dia):
        y, m = int(dia[:4]), int(dia[5:7]); n = (y*12 + m) - (HOY.year*12 + HOY.month)
        for _ in range(abs(n)): p.click("[data-cmes='%d']" % (1 if n > 0 else -1)); p.wait_for_timeout(150)
    dtxt = lambda dia: p.evaluate("k => { const t = new Date(k+'T12:00').toLocaleDateString('es-AR',{weekday:'long',day:'numeric',month:'long'}); return t.charAt(0).toUpperCase()+t.slice(1); }", dia)
    copiado = lambda: (p.click("[data-act=copiarCF]"), p.wait_for_timeout(300), p.evaluate("navigator.clipboard.readText()"))[2]
    tab("fechas"); p.click("[data-segfl=cal]"); p.wait_for_timeout(400)
    m = p.inner_text("#main")
    check("sin día elegido y sin fechas hoy: Eventos Próximos + próximo día", "Eventos Próximos:" in m and dtxt(D(3)) in m and p.query_selector("#main [data-fecha=fK].item") is not None, dtxt(D(3)))
    check("solo las fechas de ese día", p.query_selector("#main [data-fecha=fC].item") is None)
    # día vacío elegido
    ir_mes(D(1)); p.click(f"[data-cdia='{D(1)}']"); p.wait_for_timeout(300); m = p.inner_text("#main")
    check("día sin fechas: encabezado + No hay fechas + vínculo", dtxt(D(1)) in m and "No hay fechas ese día" in m and p.query_selector("[data-act=verProx]") is not None and "Eventos Próximos:" not in m)
    p.click("[data-act=verProx]"); p.wait_for_timeout(300); m = p.inner_text("#main")
    check("Ver Eventos Próximos muestra el bloque debajo", "No hay fechas ese día" in m and "Eventos Próximos:" in m and p.query_selector("#main [data-fecha=fK].item") is not None)
    check("el día elegido no se mueve", "sel" in (p.get_attribute(f"[data-cdia='{D(1)}']", "class") or ""))
    ir_mes(D(5)) if D(5)[:7] != D(1)[:7] else None
    p.click(f"[data-cdia='{D(5)}']"); p.wait_for_timeout(300); m = p.inner_text("#main")
    check("día con fechas: tarjetas sin prefijo ni vínculo", p.query_selector("#main [data-fecha=fC].item") and "Eventos Próximos" not in m)
    p.click(f"[data-cdia='{D(5)}']"); p.wait_for_timeout(300); m = p.inner_text("#main")
    check("al deseleccionar vuelve a Eventos Próximos", "Eventos Próximos:" in m)
    # compartir
    p.click("#main [data-fecha=fK].item"); p.wait_for_timeout(400)
    p.click("#actin [data-act=compartirF]"); p.wait_for_timeout(300)
    t = copiado(); c = p.evaluate("k => new Date(k+'T12:00').toLocaleDateString('es-AR',{weekday:'short',day:'numeric',month:'short'})", D(3)) + " 20:00 hs"
    exp = ESPERADO.replace("{c}", c)
    check("texto exacto (renglones y asteriscos)", t == exp, "" if t == exp else "\n" + t)
    vh = p.inner_html(".cf-pre")
    check("vista previa con negrita", "<b>toque</b>" in vh and "<b>NOS ESTÁN QUEMANDO</b>" in vh and "*" not in p.inner_text(".cf-pre"))
    hr = p.get_attribute("#shin a.btn.pri", "href") or ""
    check("link de WhatsApp con el texto", hr.startswith("https://api.whatsapp.com/send?text=") and "toque" in hr)
    p.screenshot(path="/tmp/pt/v030-compartir.png")
    p.click("[data-act=cerrar]"); p.wait_for_timeout(200); p.evaluate("history.back()"); p.wait_for_timeout(300)
    if p.query_selector("[data-segfl=cal]"): p.click("[data-segfl=cal]"); p.wait_for_timeout(300)
    p.screenshot(path="/tmp/pt/v030-calendario.png", full_page=True)
    p.click("[data-segfl=fechas]"); p.wait_for_timeout(300); p.click("#main [data-fecha=fS].item"); p.wait_for_timeout(400)
    p.click("#actin [data-act=compartirF]"); p.wait_for_timeout(300); t2 = copiado()
    check("local sin barrio ni dirección: usa la zona, sin mapa", t2.startswith("Próximo *toque*: *") and " en *CABA*" in t2.split("\n")[0] and "google.com/maps" not in t2 and "(*CABA*)" in t2 and t2.endswith("\n\n."), "\n" + t2)
    # con fechas hoy
    d = p.evaluate("JSON.parse(localStorage.getItem('__DB'))"); d["fechas/fHoy"] = dict(F["fC"], fecha=D(0), hora="23:59")
    p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", d); p.reload(); p.wait_for_timeout(1500)
    tab("fechas"); p.click("[data-segfl=cal]"); p.wait_for_timeout(400)
    m = p.inner_text("#main")
    check("con fechas hoy: muestra hoy sin prefijo", "Eventos Próximos" not in m and p.query_selector("#main [data-fecha=fHoy].item") is not None)
    check("sin errores de página", not errs, errs)
    br.close()
print(f"\n{sum(res)}/{len(res)} OK")
