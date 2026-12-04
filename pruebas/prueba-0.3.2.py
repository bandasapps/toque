# Prueba de v0.3.2 (Compartir la Fecha editable: modo Edición / Lectura, Guardar Cambios, Deshacer / Rehacer, Volver al
# Texto Inicial; formato de las publicaciones: "21.00 hs", "en LOCAL", dirección + barrio + zona, "Entradas a") con Firebase simulado.
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.3.2.py  (index.html se lee de /home/claude/toque)
# Nominatim (OpenStreetMap) se simula: "Mitre 3251" → Moreno, Provincia de Buenos Aires; "Corrientes" → CABA (Almagro).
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
         "equipo":[], "nota":"Traer cables", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
LOCAL = lambda n, **o: dict({"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}, **o)
F = {"fK": fecha("u2", D(3), ["u2","u3"], 0, "cerrada", hora="20:00", zona="Buenos Aires", loc="LT"),
     "fG": fecha("u3", D(4), ["u3"], 0, "cerrada", hora="21:30", zona="Buenos Aires", loc="LG"),
     "fP": fecha("u2", D(-3), ["u2","u1"], 1, "incompleta", loc="LS"),
     "fX": fecha("u1", D(6), ["u1"], 2, cancelada={"__ts":3}),
     "fO": fecha("u3", D(-2), ["u3"], 2)}
DB = {"bandas/u1":banda("Uno"), "bandas/u2":banda("ALMAREAS"), "bandas/u3":banda("WANG"),
      "locales/LT":LOCAL("La Trinchera Cultural", zona="Buenos Aires", barrio="Moreno", ig="latrincheracultural", dir="Av. Bartolomé Mitre 3251, Moreno"),
      "locales/LG":LOCAL("Sala Corrientes", zona="Buenos Aires", dir="Av. Corrientes 3800", gm="https://maps.app.goo.gl/abc123"),
      "locales/LS":LOCAL("Sala Sin Datos")}
F["fK"]["grilla"] += [{"nombre":"NOS ESTÁN QUEMANDO"}, {"nombre":"MURMUR"}]
DB.update({"fechas/" + k: v for k, v in F.items()})
ESPERADO = """·
📢 Próximo *toque*
▶️· *{c}* en *Moreno*


*ALMAREAS* +

*WANG* +

*NOS ESTÁN QUEMANDO* +

*MURMUR*


📆· *{c}*

🔊· en LA TRINCHERA CULTURAL
https://www.instagram.com/latrincheracultural

📍 Av. Bartolomé Mitre 3251, Moreno, Provincia de Buenos Aires

📍 _Sugerencia: Chequear antes la dirección/ubicación del Local_

(*Moreno* - Buenos Aires)


_https://bandasapps.github.io/toque_
·"""
GEO = {"mitre": {"road":"Avenida Bartolomé Mitre","house_number":"3251","town":"Moreno","county":"Partido de Moreno","state":"Buenos Aires","postcode":"B1744","country":"Argentina"},
       "corrientes": {"road":"Avenida Corrientes","house_number":"3800","suburb":"Almagro","city":"Buenos Aires","state":"Ciudad Autónoma de Buenos Aires","postcode":"C1194","country":"Argentina"}}
GEOQ = []
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    if u.startswith("https://nominatim.openstreetmap.org/"):
        GEOQ.append(u); q = u.lower()
        a = GEO["mitre"] if "mitre" in q else GEO["corrientes"] if "corrientes" in q else None
        return r.fulfill(body=json.dumps([{"address":a}] if a else []), content_type="application/json", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra and not cond else ""))
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":412,"height":760}, timezone_id="America/Argentina/Buenos_Aires", permissions=["clipboard-read","clipboard-write"]); ctx.route("**/*", route)
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    dbq = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    def como(u):
        d = dbq(); p.evaluate("u => localStorage.setItem('__U', u)", u); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", d); p.reload(); p.wait_for_timeout(1500)
    def tab(t):
        for _ in range(4):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(600)
    def abrir(fid):
        tab("fechas"); p.click("[data-segfl=fechas]"); p.wait_for_timeout(300)
        if not p.query_selector(f"#main [data-fecha={fid}].item"): p.click("[data-segf=todas]"); p.wait_for_timeout(300)
        if not p.query_selector(f"#main [data-fecha={fid}].item"):   # pasadas y canceladas: desde el Calendario
            dia = dbq()["fechas/" + fid]["fecha"]; p.click("[data-segfl=cal]"); p.wait_for_timeout(300)
            y, m = int(dia[:4]), int(dia[5:7]); n = (y*12 + m) - (HOY.year*12 + HOY.month)
            for _ in range(abs(n)): p.click("[data-cmes='%d']" % (1 if n > 0 else -1)); p.wait_for_timeout(150)
            p.click(f"[data-cdia='{dia}']"); p.wait_for_timeout(300)
        p.click(f"#main [data-fecha={fid}].item"); p.wait_for_timeout(500)
    copiado = lambda: (p.click("[data-act=copiarCF]"), p.wait_for_timeout(300), p.evaluate("navigator.clipboard.readText()"))[2]
    cuando = lambda dia, h: p.evaluate("k => new Date(k+'T12:00').toLocaleDateString('es-AR',{weekday:'short',day:'numeric',month:'short'})", dia) + " " + h + " hs"
    preg = lambda ok: (p.wait_for_selector("#preg"), p.click("#preg [data-preg='%d']" % (1 if ok else 0)), p.wait_for_timeout(250))
    # 1) Compartir la Fecha: modo Lectura, Edición, Deshacer / Rehacer, Guardar, Volver al Texto Inicial
    abrir("fK"); p.click("#actin [data-act=compartirF]"); p.wait_for_timeout(800)
    check("título 'Compartir la Fecha'", p.inner_text("#shin h3") == "Compartir la Fecha")
    t0 = copiado(); exp = ESPERADO.replace("{c}", cuando(D(3), "20.00"))
    check("texto inicial igual que en la v0.3.1", t0 == exp, "" if t0 == exp else "\n" + t0)
    check("Lectura: botones Deshacer, Rehacer y Guardar desactivados", p.is_disabled("#cfUndo") and p.is_disabled("#cfRedo") and p.is_disabled("#cfGuardar"))
    check("conserva Cerrar, Copiar texto y WhatsApp", all(p.query_selector(s) for s in ["#shin [data-act=cerrar]", "#shin [data-act=copiarCF]", "#cfWa"]))
    p.click(".cf-pre"); p.wait_for_timeout(300)
    check("tocar el recuadro: modo Edición con los signos de WhatsApp", p.query_selector("#cfTa") is not None and p.input_value("#cfTa") == t0)
    p.screenshot(path="/tmp/pt/v032-edicion.png")
    p.fill("#cfTa", t0.replace("📢 Próximo *toque*", "📢 Próximo *toque* ¡Vengan!")); p.wait_for_timeout(900)
    p.fill("#cfTa", p.input_value("#cfTa") + "\nCambio 2"); p.wait_for_timeout(900)
    check("Edición: WhatsApp lleva el texto editado", "Cambio%202" in (p.get_attribute("#cfWa", "href") or ""))
    p.click("#cfUndo"); p.wait_for_timeout(250)
    check("Deshacer en Edición: vuelve al cambio anterior (signos)", "¡Vengan!" in p.input_value("#cfTa") and "Cambio 2" not in p.input_value("#cfTa"))
    p.click("#cfRedo"); p.wait_for_timeout(250)
    check("Rehacer en Edición", "Cambio 2" in p.input_value("#cfTa"))
    p.click("#cfGuardar"); p.wait_for_timeout(200)
    check("Guardar Cambios pregunta", "¿Desea guardar los cambios efectuados?" in p.inner_text("#preg"))
    preg(True)
    check("guardado: vuelve a Lectura con el texto formateado", p.query_selector("#cfTa") is None and "<b>toque</b> ¡Vengan!" in p.inner_html(".cf-pre") and "Cambio 2" in p.inner_text(".cf-pre"))
    p.click("#cfUndo"); p.wait_for_timeout(250)
    check("Deshacer en Lectura: formateado y sin el último cambio", p.query_selector("#cfTa") is None and "Cambio 2" not in p.inner_text(".cf-pre") and "¡Vengan!" in p.inner_text(".cf-pre"))
    p.click("#cfRedo"); p.wait_for_timeout(250)
    check("Rehacer en Lectura", "Cambio 2" in p.inner_text(".cf-pre"))
    t1 = copiado(); check("Copiar texto: el editado", "¡Vengan!" in t1 and "Cambio 2" in t1)
    p.click("[data-act=cerrar]"); p.wait_for_timeout(200); p.click("#actin [data-act=compartirF]"); p.wait_for_timeout(400)
    check("al volver a abrir: sigue el texto editado", "Cambio 2" in p.inner_text(".cf-pre"))
    p.click("#cfIni"); p.wait_for_timeout(200)
    check("Volver al Texto Inicial: pregunta y advierte", "Se va a perder cualquier cambio efectuado" in p.inner_text("#preg"))
    preg(False); check("Cancelar: no cambia", "Cambio 2" in p.inner_text(".cf-pre"))
    p.click(".cf-pre"); p.wait_for_timeout(200); p.click("#cfIni"); preg(True)
    check("confirmado: texto inicial en Lectura, sin historia", p.query_selector("#cfTa") is None and copiado() == exp and p.is_disabled("#cfUndo") and p.is_disabled("#cfIni"))
    p.screenshot(path="/tmp/pt/v032-lectura.png")
    p.click("[data-act=cerrar]"); p.wait_for_timeout(200)
    # 2) Publicación: texto del posteo e imágenes
    como("u2"); abrir("fK"); p.click("[data-pubf=fK]"); p.wait_for_timeout(1500)
    tx = p.input_value("#pubTxt")
    check("posteo: hora 20.00 hs", " · 20.00 hs" in tx, "\n" + tx)
    check("posteo: 'en' antes del local", "📍 en La Trinchera Cultural (@latrincheracultural)" in tx, "\n" + tx)
    check("posteo: renglón de dirección (calle, barrio, zona)", "\nAv. Bartolomé Mitre 3251, Moreno, Buenos Aires\n" in tx, "\n" + tx)
    check("posteo: Entradas a en su renglón", "\n🎟️ Entradas a $5.000\n" in tx, "\n" + tx)
    for dis in ["afiche", "fotos", "minimal"]:
        for fmt in ["h9", "hz"]:
            p.click(f"[data-pdis={dis}]"); p.click(f"[data-pfmt={fmt}]"); p.wait_for_timeout(900)
            u = p.evaluate("document.querySelector('#pubC').toDataURL('image/png')")
            open(f"/tmp/pt/v032-pub-{dis}-{fmt}.png", "wb").write(__import__("base64").b64decode(u.split(",", 1)[1]))
    check("sin errores de página", not errs, errs)
    br.close()
print(f"\n{sum(res)}/{len(res)} OK")
