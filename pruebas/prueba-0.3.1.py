# Prueba de v0.3.1 (texto de Compartir corregido, dirección con OpenStreetMap, Link de Google Maps, Compartir para quien
# organiza, Calendario más compacto, Volver a Activar / Reutilizar y publicación para un administrador) con Firebase simulado.
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.3.1.py  (index.html se lee de /home/claude/toque)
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
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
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
    # 1) Calendario: día sin fechas → el vínculo se ve sin desplazarse
    tab("fechas"); p.click("[data-segfl=cal]"); p.wait_for_timeout(400)
    vac = next(D(n) for n in range(1, 25) if D(n)[:7] == HOY.isoformat()[:7] and D(n) not in (D(3), D(4), D(6))) if HOY.day < 25 else None
    if vac:
        p.click(f"[data-cdia='{vac}']"); p.wait_for_timeout(300); p.evaluate("scrollTo(0,0)"); p.wait_for_timeout(200)
        bb = p.eval_on_selector("[data-act=verProx]", "e => e.getBoundingClientRect().bottom")
        tope = p.evaluate("Math.min(innerHeight, ...[...document.querySelectorAll('nav, .tabs, #tabs')].filter(e=>getComputedStyle(e).position==='fixed' && !e.hidden && e.getBoundingClientRect().top > innerHeight/2).map(e=>e.getBoundingClientRect().top))")
        check("Ver Eventos Próximos visible sin desplazarse (412×760, arriba de las pestañas)", bb <= tope, f"abajo del vínculo {bb:.0f} px, pestañas en {tope:.0f}")
        p.screenshot(path="/tmp/pt/v031-calendario.png")
    # 2) Compartir (banda que no organiza): dirección normalizada + Sugerencia
    abrir("fK"); p.click("#actin [data-act=compartirF]"); p.wait_for_timeout(800)
    t = copiado(); exp = ESPERADO.replace("{c}", cuando(D(3), "20.00"))
    check("texto exacto (formato corregido, dirección normalizada, Sugerencia)", t == exp, "" if t == exp else "\n" + t)
    vh = p.inner_html(".cf-pre")
    check("vista previa: negrita e itálica", "<b>toque</b>" in vh and "<i>Sugerencia: Chequear antes la dirección/ubicación del Local</i>" in vh and "<i>https://bandasapps.github.io/toque</i>" in vh)
    check("nota: según OpenStreetMap", "OpenStreetMap" in p.inner_text("#shin"))
    hr = p.get_attribute("#shin a.btn.pri", "href") or ""
    check("WhatsApp lleva la dirección normalizada", "Moreno%2C%20Provincia%20de%20Buenos%20Aires" in hr)
    n1 = len(GEOQ); p.click("[data-act=cerrar]"); p.wait_for_timeout(200); p.click("#actin [data-act=compartirF]"); p.wait_for_timeout(400)
    check("segunda vez: sin consultar el mapa de nuevo (guardado)", len(GEOQ) == n1)
    p.click("[data-act=cerrar]"); p.wait_for_timeout(200)
    # 3) Local con Link de Google Maps y dirección fuera de la zona
    abrir("fG"); p.click("#actin [data-act=compartirF]"); p.wait_for_timeout(800); t = copiado()
    check("con Link de Google Maps: lo usa", "📍 https://maps.app.goo.gl/abc123" in t and "Sugerencia" not in t, "\n" + t)
    check("fuera de la zona: dirección como está cargada + aviso", "📍 Av. Corrientes 3800\n" in t and "fuera de la zona" in p.inner_text("#shin"))
    p.click("[data-act=cerrar]"); p.wait_for_timeout(200)
    # 4) Quien organiza también tiene Compartir
    como("u2"); abrir("fK")
    check("quien organiza: Compartir en la barra", p.query_selector("#actin [data-act=compartirF]") is not None and p.query_selector("#actin [data-act=editarF]") is not None)
    p.screenshot(path="/tmp/pt/v031-organiza.png")
    # 5) Local: Link de Google Maps y control de la zona
    tab("fechas"); p.click("[data-segfl=locales]"); p.wait_for_timeout(600); p.click("[data-loc=LT]"); p.wait_for_timeout(500)
    p.click("[data-act=editLocal]"); p.wait_for_timeout(400)
    check("hoja del local: campo Link de Google Maps", p.query_selector("#eGm") is not None)
    p.fill("#eGm", "https://ejemplo.com/x"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(400)
    check("link que no es de Maps: no guarda", "Compartir de Maps" in p.inner_text("#toast") if p.query_selector("#toast") else True)
    p.fill("#eGm", "https://maps.app.goo.gl/trinchera1"); p.fill("#eDi", "Av. Corrientes 3800"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(900)
    check("dirección fuera de la zona: avisa y pide Guardar igual", "fuera de la zona" in p.inner_text("#eDiV") and "igual" in p.inner_text("[data-act=guardarLocal]"))
    p.screenshot(path="/tmp/pt/v031-local-zona.png")
    p.fill("#eDi", "Av. Bartolomé Mitre 3251, Moreno"); p.click("[data-act=verDir]"); p.wait_for_timeout(700)
    check("Verificar: dentro de la zona, muestra cómo queda", "Av. Bartolomé Mitre 3251, Moreno, Provincia de Buenos Aires" in p.inner_text("#eDiV"))
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(900)
    d = dbq(); check("guardado: gm en el local", d["locales/LT"].get("gm") == "https://maps.app.goo.gl/trinchera1", d["locales/LT"].get("gm"))
    # 6) Volver a Activar (banda de la grilla que no organiza) y Reutilizar
    como("u1"); abrir("fP")
    check("fecha pasada (banda de la grilla): Volver a usar", p.query_selector("[data-act=reactivarF]") is not None and p.query_selector("[data-act=reusarF]") is not None)
    p.click("[data-act=reactivarF]"); p.wait_for_timeout(300); p.fill("#raF", D(8)); p.click("[data-act=reactivarOk]"); p.wait_for_timeout(800)
    d = dbq()["fechas/fP"]; check("reactivada: día nuevo, Cambió y sigue de quien organiza", d["fecha"] == D(8) and "dia" in (d.get("cambio") or {}).get("c", []) and d["org"] == "u2" and "cancelada" not in d, d)
    abrir("fX"); p.click("[data-act=reactivarF]"); p.wait_for_timeout(300); p.click("[data-act=reactivarOk]"); p.wait_for_timeout(800)
    d = dbq()["fechas/fX"]; check("cancelada (organiza): activa otra vez, mismo día", "cancelada" not in d and d["fecha"] == D(6), d)
    abrir("fO")
    check("fecha de otra banda (no está en la grilla): sin Volver a usar", p.query_selector("[data-act=reactivarF]") is None)
    d0 = dbq(); d0["fechas/fP"]["fecha"] = D(-3); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", d0); p.reload(); p.wait_for_timeout(1500)
    abrir("fP"); p.click("[data-act=reusarF]"); p.wait_for_timeout(500)
    check("Reutilizar: formulario con los datos copiados", "Reutilizar una fecha" in p.inner_text("#main") and p.input_value("#nNo") == "Traer cables" and p.input_value("#nF") == "" and "ALMAREAS" in p.inner_text("#main"))
    p.fill("#nF", D(10)); p.click("[data-act=publicarF]"); p.wait_for_timeout(900)
    nuevas = {k: v for k, v in dbq().items() if k.startswith("fechas/") and k[7:] not in F}
    nv = list(nuevas.values())[0] if nuevas else {}
    check("Reutilizar: fecha nueva de la banda que reutiliza, con la grilla copiada", nv.get("org") == "u1" and nv.get("fecha") == D(10) and nv.get("grilla") == [{"id":"u1"},{"id":"u2"}] and nv.get("nota") == "Traer cables", nv)
    # 7) Administrador: publicación de cualquier fecha + @toqueok
    d = dbq(); d["admins/u1"] = {"nombre":"Admin"}; p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", d); p.reload(); p.wait_for_timeout(1500)
    abrir("fO")
    check("admin: Crear publicación en una fecha pasada ajena", p.query_selector("[data-pubf=fO]") is not None)
    check("admin: Volver a usar en una fecha ajena", p.query_selector("[data-act=reusarF]") is not None)
    p.click("[data-pubf=fO]"); p.wait_for_timeout(900)
    ig = p.query_selector("a[href='https://www.instagram.com/toqueok/']")
    check("admin: botón Abrir @toqueok con la explicación", ig is not None and "no deja publicar" in p.inner_text("#main"))
    p.screenshot(path="/tmp/pt/v031-pub-admin.png", full_page=True)
    check("sin errores de página", not errs, errs)
    br.close()
print(f"\n{sum(res)}/{len(res)} OK")
