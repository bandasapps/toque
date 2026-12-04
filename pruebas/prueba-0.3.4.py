# Prueba de v0.3.4 (texto de Compartir según el ejemplo del usuario: "+" en su renglón, link de Maps sin 📍, tres renglones
# en blanco antes del link de TOQUE; "Provincia de Buenos Aires" → "Prov. de Buenos Aires" en Compartir y publicaciones).
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.3.4.py  (index.html se lee de /home/claude/toque)
# Nominatim (OpenStreetMap) se simula: "Mitre 3251" → Moreno, Provincia de Buenos Aires; "Corrientes" → CABA (Almagro); otra → sin resultado.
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
     "fO": fecha("u3", D(-2), ["u3"], 2),
     "fV": fecha("u2", D(5), ["u2"], 0, "cerrada", zona="Buenos Aires", loc="LP")}
DB = {"bandas/u1":banda("Uno"), "bandas/u2":banda("ALMAREAS"), "bandas/u3":banda("WANG"),
      "locales/LT":LOCAL("La Trinchera Cultural", zona="Buenos Aires", barrio="Moreno", ig="latrincheracultural", dir="Av. Bartolomé Mitre 3251, Moreno", gm="https://maps.app.goo.gl/riMcQNj3T6ogArSy6"),
      "locales/LG":LOCAL("Sala Corrientes", zona="Buenos Aires", dir="Av. Corrientes 3800"),
      "locales/LP":LOCAL("Club Platense", zona="Buenos Aires", dir="Calle 7 1234, Provincia de Buenos Aires"),
      "locales/LS":LOCAL("Sala Sin Datos")}
F["fK"]["grilla"] += [{"nombre":"NOS ESTÁN QUEMANDO"}, {"nombre":"MURMUR"}]
DB.update({"fechas/" + k: v for k, v in F.items()})
ESPERADO = """·
📢 Próximo *toque*
▶️· *{c}* en *Moreno*


*ALMAREAS*
+
*WANG*
+
*NOS ESTÁN QUEMANDO*
+
*MURMUR*


📆· *{c}*

🔊· en LA TRINCHERA CULTURAL
https://www.instagram.com/latrincheracultural

📍 Av. Bartolomé Mitre 3251, Moreno, Prov. de Buenos Aires

https://maps.app.goo.gl/riMcQNj3T6ogArSy6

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
    # 1) Compartir: texto exacto del ejemplo del usuario (dirección normalizada con "Prov.", link de Maps sin 📍)
    abrir("fK"); p.click("#actin [data-act=compartirF]"); p.wait_for_timeout(800)
    t = copiado(); exp = ESPERADO.replace("{c}", cuando(D(3), "20.00"))
    check("texto exacto (ejemplo del usuario)", t == exp, "" if t == exp else "\n" + t)
    vh = p.inner_html(".cf-pre")
    check("vista previa: bandas en negrita y '+' solo", "<b>WANG</b>\n+\n<b>NOS ESTÁN QUEMANDO</b>" in vh, vh[:400])
    hr = p.get_attribute("#shin a.btn.pri", "href") or ""
    check("WhatsApp lleva 'Prov. de Buenos Aires'", "Prov.%20de%20Buenos%20Aires" in hr and "Provincia" not in hr)
    p.screenshot(path="/tmp/pt/v034-compartir.png", full_page=True)
    p.click("[data-act=cerrar]"); p.wait_for_timeout(200)
    # 2) Sin Link de Google Maps: la Sugerencia sin 📍; una sola banda sin "+"
    abrir("fG"); p.click("#actin [data-act=compartirF]"); p.wait_for_timeout(800)
    t2 = copiado()
    check("Sugerencia sin 📍", "\n\n_Sugerencia: Chequear antes la dirección/ubicación del Local_\n\n" in t2 and "📍 _Sug" not in t2, "\n" + t2)
    check("una banda: sin '+'", "\n*WANG*\n\n\n📆" in t2 and "\n+\n" not in t2, "\n" + t2)
    check("tres renglones en blanco antes del link de TOQUE", t2.endswith(")\n\n\n\n_https://bandasapps.github.io/toque_\n·"), repr(t2[-60:]))
    p.click("[data-act=cerrar]"); p.wait_for_timeout(200)
    # 3) Publicación con la dirección cargada que dice "Provincia de Buenos Aires"
    como("u2"); abrir("fV"); p.click("[data-pubf=fV]"); p.wait_for_timeout(1500)
    tx = p.input_value("#pubTxt")
    check("posteo: 'Prov. de Buenos Aires'", "\nCalle 7 1234, Prov. de Buenos Aires, Buenos Aires\n" in tx and "Provincia" not in tx, "\n" + tx)
    for dis in ["afiche", "fotos", "minimal"]:
        p.click(f"[data-pdis={dis}]"); p.click("[data-pfmt=h9]"); p.wait_for_timeout(900)
        u = p.evaluate("document.querySelector('#pubC').toDataURL('image/png')")
        open(f"/tmp/pt/v034-pub-{dis}.png", "wb").write(__import__("base64").b64decode(u.split(",", 1)[1]))
    # 4) Publicación de la fecha con dirección normalizada (ya buscada al compartir)
    p.evaluate("history.back()"); p.wait_for_timeout(300)
    abrir("fK"); p.click("[data-pubf=fK]"); p.wait_for_timeout(1500)
    tx = p.input_value("#pubTxt")
    check("posteo con dirección normalizada: sin 'Provincia'", "Provincia" not in tx and "Av. Bartolomé Mitre 3251, Moreno, Buenos Aires" in tx, "\n" + tx)
    check("sin errores de página", not errs, errs)
    br.close()
print(f"\n{sum(res)}/{len(res)} OK")
