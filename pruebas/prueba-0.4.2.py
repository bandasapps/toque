# Prueba de v0.4.2: Link de Google Maps clickeable debajo del campo, "N bandas · M fechas" de Sub-zonas con ventana de uso
# (links que abren en otra ventana) y link propio de cada fecha (?fecha=ID, también ?banda=UID&sz=Barrio).
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.4.2.py
import json, datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
HOY = datetime.datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
D = lambda n: (HOY + datetime.timedelta(days=n)).isoformat()
def banda(n, **o): return dict({"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}, **o)
LOCAL = lambda n, **o: dict({"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}, **o)
def fecha(org, dia, grilla, **o):
    d = {"org":org, "tipo":"cerrada", "fecha":dia, "hora":"21:00", "zona":"CABA", "local":"bar", "lugar":"", "loc":"",
         "menores":{"t":"ne", "h":22}, "grilla":[{"id":g} for g in grilla], "libres":0, "generos":["Rock"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
DB = {"bandas/u1":banda("Uno", subz=["Villa Crespo"]), "bandas/u2":banda("ALMAREAS", subz=["villa crespo","Palermo Soho"]), "bandas/u3":banda("WANG", subz=["Boedo"]), "admins/u1":{"nombre":"Lucho"},
      "locales/LV":LOCAL("Bar Villa", barrio="Villa Crespo", dir="Corrientes 5000", gm="https://maps.app.goo.gl/abc"),
      "locales/LS":LOCAL("Sala Sin Datos"),
      "fechas/fA":fecha("u1", D(3), ["u1","u2"], loc="LV"),
      "fechas/fB":fecha("u2", D(5), ["u2"], loc="LS", tipo="incompleta", libres=2),
      "fechas/fViejo":fecha("u2", D(-120), ["u2","u3"], loc="LV"),
      "config/subzonas":{"l":[{"n":"Palermo","v":["palermo soho"]}], "x":[], "por":"u1", "cuando":{"__ts":1}}}
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    if u.startswith("https://nominatim.openstreetmap.org/"): return r.fulfill(body="[]", content_type="application/json", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    def abrir(url="https://toque.test/", uid="u1", busco=True):
        ctx = br.new_context(viewport={"width":412,"height":760}, timezone_id="America/Argentina/Buenos_Aires", permissions=["clipboard-read","clipboard-write"]); ctx.route("**/*", route)
        p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
        ini = f"window.__UID='{uid}'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false;"
        if busco: ini += f"localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}'); localStorage.setItem('toque_busco_inv', '{json.dumps(ZS)}'); localStorage.setItem('toque_busco_demo', '{json.dumps(ZS)}');"
        p.add_init_script(ini)
        p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB)
        p.goto(url); p.wait_for_timeout(1800)
        return ctx, p
    main = lambda p: p.inner_text("#main")
    hoja = lambda p: p.inner_text("#shin")
    toast = lambda p: p.inner_text("#toast")

    # 1) Link de Google Maps clickeable debajo del campo
    c, p = abrir()
    p.click("[data-tab=fechas]"); p.wait_for_timeout(600); p.click("[data-segfl=locales]"); p.wait_for_timeout(600); p.click("[data-loc=LV]"); p.wait_for_timeout(500)
    p.click("[data-act=editLocal]"); p.wait_for_timeout(400)
    a = p.query_selector("#eGmLk a")
    check("Maps: vínculo debajo del campo", a and a.get_attribute("href")=="https://maps.app.goo.gl/abc" and a.get_attribute("target")=="_blank", a and a.get_attribute("href"))
    p.fill("#eGm", "https://maps.app.goo.gl/xyz9"); p.wait_for_timeout(100)
    check("Maps: se actualiza al escribir", p.get_attribute("#eGmLk a", "href")=="https://maps.app.goo.gl/xyz9")
    p.fill("#eGm", "https://otro.com/x"); p.wait_for_timeout(100)
    check("Maps: aviso si no es de Google Maps", "No parece" in p.inner_text("#eGmLk") and not p.query_selector("#eGmLk a"))
    p.fill("#eGm", ""); p.wait_for_timeout(100)
    check("Maps: vacío no muestra nada", p.inner_text("#eGmLk").strip()=="" and not p.is_visible("#eGmLk"))
    p.screenshot(path="/tmp/pt/v042-maps.png")
    p.click("[data-act=cerrar]"); p.wait_for_timeout(300)

    # 2) Link propio de la fecha (en la fecha y en Compartir)
    p.click("[data-act=back]"); p.wait_for_timeout(400); p.click("[data-segfl=fechas]"); p.wait_for_timeout(400); p.click("[data-fecha=fA]"); p.wait_for_timeout(500)
    check("fecha: renglón Link de esta fecha", "Link de esta fecha" in main(p))
    p.click("[data-act=linkFc]"); p.wait_for_timeout(300)
    clip = p.evaluate("navigator.clipboard.readText()")
    check("fecha: Copiar link", clip=="https://bandasapps.github.io/toque/?fecha=fA", clip)
    p.click("#actin [data-act=compartirF]"); p.wait_for_timeout(500)
    h = hoja(p)
    check("Compartir: el texto lleva el link de la fecha", "bandasapps.github.io/toque/?fecha=fA" in h, h[-120:])
    check("Compartir: Copiar link en la hoja", p.query_selector("#shin [data-act=linkFc]") is not None)
    p.screenshot(path="/tmp/pt/v042-compartir.png")
    p.click("[data-act=cerrar]"); p.wait_for_timeout(300)

    # 3) Sub-zonas: cuentas clickeables y ventana de uso
    p.click("[data-act=back]"); p.wait_for_timeout(400); p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(1000)
    p.click("[data-act=hojaCfgSZ]"); p.wait_for_timeout(1500)
    h = hoja(p)
    check("Sub-zonas: Villa Crespo 2 bandas · 1 fecha", "2 bandas · 1 fecha" in h, h.replace("\n"," | ")[:300])
    p.click("#cfgSZ a.szc[data-n='Villa Crespo']"); p.wait_for_timeout(400)
    dl = p.query_selector("#szUso")
    check("ventana de uso abierta", dl is not None and dl.is_visible())
    hrefs = p.eval_on_selector_all("#szUso a.kv", "l => l.map(a => [a.getAttribute('href'), a.getAttribute('target'), a.innerText])")
    check("bandas: Uno (Lo básico) y ALMAREAS (Perfil)", any("?banda=u1&sz=Villa%20Crespo" in x[0] and "Lo básico" in x[2] for x in hrefs) and any("?banda=u2&sz=Villa%20Crespo" in x[0] and "Perfil" in x[2] for x in hrefs), hrefs)
    check("fechas: fA con su link", any(x[0].endswith("?fecha=fA") for x in hrefs) and not any("fViejo" in x[0] for x in hrefs))
    check("todo en otra ventana (target _blank)", all(x[1]=="_blank" for x in hrefs))
    p.screenshot(path="/tmp/pt/v042-subzonas.png")
    p.click("#szUso [data-szx]"); p.wait_for_timeout(200)
    check("Cerrar la ventana", p.query_selector("#szUso") is None and p.is_visible("#sheet"))
    p.click("#cfgSZ a.szc[data-i='0']"); p.wait_for_timeout(300)
    check("catálogo: Palermo (variante palermo soho) → ALMAREAS", "ALMAREAS" in p.inner_text("#szUso") and "palermo soho" in p.inner_text("#szUso").lower())
    p.keyboard.press("Escape"); p.go_back(); p.wait_for_timeout(300)
    c.close()

    # 4) Abrir por link con la sesión abierta
    c, p = abrir("https://toque.test/?fecha=fB")
    check("?fecha=fB abre la fecha", "Sala Sin Datos" in main(p) and "Link de esta fecha" in main(p), main(p)[:80])
    check("la URL queda limpia", p.url=="https://toque.test/", p.url)
    c.close()
    c, p = abrir("https://toque.test/?fecha=fViejo_")
    check("fecha vieja (fuera de las cargadas) se lee sola; '_' final de WhatsApp ignorado", "Bar Villa" in main(p) and "ya pasó" in main(p), main(p)[:120])
    p.wait_for_timeout(300); p.evaluate("()=>{}")
    c.close()
    c, p = abrir("https://toque.test/?fecha=noexiste")
    check("fecha que no existe: aviso", "No se encontró" in toast(p), toast(p))
    c.close()
    c, p = abrir("https://toque.test/?banda=u2&sz=Villa%20Crespo")
    mk = p.query_selector("mark.szmk")
    check("?banda=u2&sz=… abre la ficha con el barrio marcado", "ALMAREAS" in main(p) and mk and mk.inner_text().lower()=="villa crespo", main(p)[:300].replace("\n"," | ") + " · " + toast(p))
    p.screenshot(path="/tmp/pt/v042-banda.png")
    c.close()
    c, p = abrir("https://toque.test/?banda=u1&sz=Villa%20Crespo")
    check("?banda=propia abre Mi banda → Lo básico", p.query_selector("#bSZ0") is not None and p.input_value("#bSZ0")=="Villa Crespo")
    c.close()

    # 5) Sin sesión: el link espera al ingreso (Invitad@)
    c, p = abrir("https://toque.test/?fecha=fA", uid="")
    lg = p.inner_text("#login")
    check("ingreso: aviso del link", "Al entrar se abre la fecha" in lg, lg[:200])
    p.click("[data-act=invIn]"); p.wait_for_timeout(2000)
    check("Invitad@: se abre la fecha del link", "Bar Villa" in main(p) and "Invitad@" in main(p), main(p)[:150])
    check("Invitad@: puede copiar el link", p.query_selector("[data-act=linkFc]") is not None)
    c.close()
    # 6) Demo: sin renglón de link
    c, p = abrir(uid="")
    p.click("[data-act=irDemo]"); p.wait_for_timeout(800); p.click("[data-tab=fechas]"); p.wait_for_timeout(500)
    p.click("[data-fecha]"); p.wait_for_timeout(400)
    check("demo: sin link propio", "Link de esta fecha" not in main(p))
    c.close()
    br.close()
print("errores de página:", errs)
print(f"{sum(res)}/{len(res)} OK")
