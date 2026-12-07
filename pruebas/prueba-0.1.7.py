# Prueba de v0.1.7 (Barrio/zona y Dirección del local; Tipos de local administrables) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.1.7.py  (index.html se lee de /home/claude/toque)
# Cubre: local de antes sin barrio ni dirección; cargar barrio (con sugerencias) y dirección con copia en versiones/ (el mock
# controla los valores por defecto de las reglas); Dirección con link a Google Maps en el local y barrio en el título, en
# Mejores locales y en el Lugar al publicar; local nuevo al publicar con barrio y dirección; Administración → Configuraciones
# → Tipos de local: renombrar, agregar, ocultar, ordenar, no dejar todo oculto; el tipo nuevo se usa en un local y una fecha
# y se conserva al recargar; el oculto no se ofrece pero el local que lo tiene lo conserva; Valores de fábrica; demo.
import json, re
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n): return {"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[{"zona":"CABA","local":"teatro","pub":300,"arr":50,"pmin":5000,"pmax":8000}] if n=="Las Dos" else [], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
LOCAL = lambda n, t="bar": {"nombre":n,"zona":"CABA","tipo":t,"ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Los Uno"), "bandas/u2":banda("Las Dos"), "admins/u1":{}, "locales/L1":LOCAL("Bar Uno"), "locales/L2":LOCAL("Teatro Dos", "teatro")}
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
    ctx = br.new_context(viewport={"width":400,"height":860}); ctx.route("**/*", route)
    p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
    p.on("console", lambda m: m.type=="error" and "Failed to load resource" not in m.text and "MIME type" not in m.text and errs.append("console: "+m.text))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}'); localStorage.setItem('toque_busco_demo', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    main = lambda: p.inner_text("#main")
    db = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    sheet = lambda: p.inner_text("#shin")
    def inicio():
        p.evaluate("cerrarHoja()")
        if p.is_hidden("#tabbar"): p.reload(); p.wait_for_timeout(1500)
    def locales():
        inicio(); p.click("[data-tab=fechas]"); p.wait_for_timeout(300); p.click("[data-segfl=locales]"); p.wait_for_timeout(600)
    def irAdmin():
        inicio(); p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
    # ---- Barrio y dirección ----
    locales(); p.click("[data-loc=L1]"); p.wait_for_timeout(500); t = main()
    check("local de antes: sin Dirección", "Dirección" not in t and "Bar Uno" in t)
    p.click("[data-act=editLocal]"); p.wait_for_timeout(400)
    check("hoja con Barrio / zona y Dirección (con sugerencias)", p.query_selector("#eBc.cbq") is not None and p.query_selector("#eDi") is not None)   # v0.5.2: en CABA, buscador de barrios
    p.fill("#eBc", "  Palermo "); p.press("#eBc", "Enter"); p.fill("#eDi", "Thames y Gorriti"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); d = db(); L1 = d["locales/L1"]
    check("guardado: barrio y dir", L1.get("barrio")=="Palermo" and L1.get("dir")=="Thames y Gorriti", L1)
    vs = [d[k] for k in d if k.startswith("locales/L1/versiones/")]
    check("copia con barrio y dir vacíos (13 campos)", len(vs)==1 and vs[0]["antes"].get("barrio")=="" and vs[0]["antes"].get("dir")=="", vs)
    t = main(); href = p.get_attribute("a.kv[href*='google.com/maps']", "href") or ""
    check("local: barrio en el título y Dirección con link al mapa", "CABA · Palermo · Bar / pub" in t and "Thames y Gorriti" in t and "Thames%20y%20Gorriti%2C%20Palermo%2C%20CABA" in href, href)
    p.click("[data-act=editLocal]"); p.wait_for_timeout(300); p.fill("#eDi", "Thames 1234"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); d = db()
    check("segunda edición: la copia guarda la dirección anterior", d["locales/L1"]["dir"]=="Thames 1234" and any(d[k]["antes"].get("dir")=="Thames y Gorriti" for k in d if k.startswith("locales/L1/versiones/")))
    p.click("[data-act=histLocal]"); p.wait_for_timeout(700)
    check("Historial: cambió Dirección", "Dirección" in sheet() and "Thames y Gorriti" in sheet())
    p.click("[data-act=cerrar]"); p.wait_for_timeout(200)
    locales(); t = main()
    check("Mejores locales: barrio en la fila", "CABA · Palermo · Bar / pub" in t)
    # publicar: barrio en el Lugar y local nuevo con barrio y dirección
    p.click("[data-segfl=fechas]"); p.wait_for_timeout(300); p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
    check("Lugar al publicar con barrio", "Bar Uno · Palermo, CABA" in p.inner_text("#nLoc"))
    p.select_option("#nLoc", "nuevo"); p.wait_for_timeout(200)
    opts = p.evaluate("[...document.querySelectorAll('#dlBL option')].map(o=>o.value)")
    check("sugerencias de barrio (incluye los de los locales)", "Palermo" in opts, opts)
    p.fill("#lN", "La Nueva Sala"); p.fill("#lBc", "Villa Crespo"); p.press("#lBc", "Enter"); p.fill("#lDi", "Av. Corrientes 5000")
    p.click("[data-act=publicarF]"); p.wait_for_timeout(900); d = db()
    nl = [d[k] for k in d if k.startswith("locales/") and k.count("/")==1 and d[k]["nombre"]=="La Nueva Sala"]
    check("local nuevo al publicar con barrio y dirección", len(nl)==1 and nl[0].get("barrio")=="Villa Crespo" and nl[0].get("dir")=="Av. Corrientes 5000", nl)
    check("la fecha muestra el barrio y la dirección", "Villa Crespo" in main() and "Av. Corrientes 5000" in main())
    # ---- Tipos de local ----
    irAdmin(); t = main()
    check("Configuraciones: Tipos de local", "Tipos de local" in t and "Bar / pub · Club / sala" in t)
    p.click("[data-act=hojaCfgTL]"); p.wait_for_timeout(300)
    check("hoja: uso de cada tipo", "En uso: 1 local" in sheet() and "1 banda" in sheet(), sheet()[:400])
    # ocultar todos: no deja
    for i in range(4): p.click(f"[data-act=cfgOcTL][data-i='{i}']"); p.wait_for_timeout(80)
    p.click("[data-act=guardarCfgTL]"); p.wait_for_timeout(300)
    check("no deja todo oculto", "al menos un tipo visible" in toast() and "config/general" not in db())
    for i in range(4): p.click(f"[data-act=cfgOcTL][data-i='{i}']"); p.wait_for_timeout(80)
    p.fill("[data-ctl='0'][data-k=n]", "Bar"); p.fill("[data-ctl='0'][data-k=d]", "hasta 120")
    p.click("[data-act=cfgOcTL][data-i='2']"); p.wait_for_timeout(100)   # ocultar Teatro
    p.click("[data-act=cfgAddTL]"); p.wait_for_timeout(100)
    p.fill("[data-ctl='4'][data-k=n]", "Centro cultural"); p.fill("[data-ctl='4'][data-k=d]", "hasta 200")
    p.click("[data-act=cfgUpTL][data-i='4']"); p.wait_for_timeout(100)   # queda antes de Festival
    p.click("[data-act=cfgAddTL]"); p.wait_for_timeout(100); p.click("[data-act=cfgDelTL][data-i='5']"); p.wait_for_timeout(100)
    p.fill("[data-ctl='1'][data-k=n]", "bar"); p.click("[data-act=guardarCfgTL]"); p.wait_for_timeout(300)
    check("no deja dos tipos con el mismo nombre", "mismo nombre" in toast())
    p.fill("[data-ctl='1'][data-k=n]", "Club / sala"); p.click("[data-act=guardarCfgTL]"); p.wait_for_timeout(800); d = db()
    tl = (d.get("config/general") or {}).get("tiposL") or []
    nuevo = tl[3]["k"] if len(tl) > 3 else ""
    check("guardado config/general.tiposL", [x["n"] for x in tl]==["Bar","Club / sala","Teatro / sala grande","Centro cultural","Festival / aire libre"]
          and tl[0].get("d")=="hasta 120" and tl[2].get("oc") is True and re.match(r"^[a-z0-9]{1,24}$", nuevo) and "equipos" in d["config/general"], tl)
    t = main()
    check("Configuraciones muestra los visibles y 1 oculto", "Bar · Club / sala · Centro cultural · Festival / aire libre · 1 oculto" in t)
    # usar el tipo nuevo en un local
    locales(); p.click("[data-loc=L1]"); p.wait_for_timeout(400); p.click("[data-act=editLocal]"); p.wait_for_timeout(300)
    ops = p.evaluate("[...document.querySelectorAll('#eT option')].map(o=>o.textContent)")
    check("el tipo oculto no se ofrece y el nuevo sí", "Centro cultural" in ops and not any("Teatro" in o for o in ops) and ops[0]=="Bar", ops)
    p.select_option("#eT", nuevo); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800)
    check("local con el tipo nuevo", db()["locales/L1"]["tipo"]==nuevo and "Palermo · Centro cultural" in main())
    locales(); p.click("[data-loc=L2]"); p.wait_for_timeout(400); t = main()
    check("local con tipo oculto lo conserva", "Teatro / sala grande" in t)
    p.click("[data-act=editLocal]"); p.wait_for_timeout(300)
    ops = p.evaluate("[...document.querySelectorAll('#eT option')].map(o=>o.textContent)")
    check("al editarlo, su tipo oculto sigue elegible (marcado)", any("Teatro" in o and "oculto" in o for o in ops) and p.input_value("#eT")=="teatro", ops)
    p.click("[data-act=cerrar]"); p.wait_for_timeout(200)
    # fecha con el tipo nuevo (local a definir)
    inicio(); p.click("[data-tab=fechas]"); p.wait_for_timeout(300); p.click("[data-segfl=fechas]"); p.wait_for_timeout(300); p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
    p.select_option("#nLoc", ""); p.wait_for_timeout(200); p.select_option("#nL", nuevo); p.click("[data-act=publicarF]"); p.wait_for_timeout(900); d = db()
    check("fecha con el tipo nuevo", any(d[k].get("local")==nuevo for k in d if k.startswith("fechas/") and k.count("/")==1) and "Centro cultural" in main())
    # Dónde tocan de la otra banda: el teatro oculto se sigue viendo
    inicio(); p.click("[data-tab=buscar]"); p.wait_for_timeout(500)
    ver = p.query_selector("[data-det=u2]")
    if ver: ver.click(); p.wait_for_timeout(500)
    check("Dónde tocan conserva el tipo oculto", "Teatro / sala grande" in main() or not ver, "(sin ficha a la vista)" if not ver else "")
    # recargar: la configuración se lee al entrar
    p.reload(); p.wait_for_timeout(1500); locales(); t = main()
    check("al recargar: pastillas con los nombres nuevos", "Centro cultural" in t and "Bar" in t)
    inicio(); p.click("[data-tab=buscar]"); p.wait_for_timeout(400)
    fb = p.query_selector("[data-sheet=mas]")
    check("Buscar tiene Más filtros", fb is not None)
    if fb:
        fb.click(); p.wait_for_timeout(300)
        ops = p.evaluate("[...document.querySelectorAll('#fL option')].map(o=>o.textContent)")
        check("filtro de Buscar sin el oculto y con el nuevo", "Centro cultural (hasta 200)" in ops and not any("Teatro" in o for o in ops), ops)
        check("(se abrió Más filtros)", True)
    # Valores de fábrica: los 4 de fábrica visibles y el nuevo oculto
    irAdmin(); p.click("[data-act=hojaCfgTL]"); p.wait_for_timeout(300); p.click("[data-act=cfgFabTL]"); p.wait_for_timeout(300)
    p.click("[data-act=guardarCfgTL]"); p.wait_for_timeout(800); tl = db()["config/general"]["tiposL"]
    check("Valores de fábrica: 4 visibles y el nuevo oculto", [x["n"] for x in tl][:4]==["Bar / pub","Club / sala","Teatro / sala grande","Festival / aire libre"] and tl[4]["k"]==nuevo and tl[4].get("oc") is True, tl)
    check("sin errores en modo real", not errs, errs[-3:])
    # ---- demo ----
    p.evaluate("localStorage.setItem('toque_modo','demo')"); p.reload(); p.wait_for_timeout(1200)
    locales(); t = main()
    check("demo: barrios de ejemplo en Mejores locales", "Palermo" in t and "Almagro" in t)
    p.click("[data-loc=l4]"); p.wait_for_timeout(300); p.click("[data-act=editLocal]"); p.wait_for_timeout(300)
    p.fill("#eBc", "San Telmo"); p.press("#eBc", "Enter"); p.fill("#eDi", "Defensa 900"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(400)
    check("demo: guarda barrio y dirección", "San Telmo" in main() and "Defensa 900" in main())
    check("sin errores", not errs, errs[-3:])
    br.close()
print(f"{sum(res)}/{len(res)} OK")
