# Prueba de v0.1.3 (puntuación por tipo de local, Quitar publicación con bandas confirmadas y sub-zonas) con Firebase
# simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.1.3.py  (index.html se lee de /home/claude/toque)
# Cubre: ranking de Mejores locales por tipo (pastillas, posición dentro del tipo), promedio solo con experiencias del tipo
# actual, "como Bar / pub" y tl al publicar; organizador sin Quitar publicación si hay bandas confirmadas (hoja que lo
# explica) y con Quitar si no; administrador quita una fecha ajena con advertencia y confirmación (también sus
# postulaciones) y borra reseñas con advertencia; sub-zonas en Lo básico (normalizadas por el catálogo, descartadas
# fuera, Visibles / Ocultas: bandas vs. equipos), en la ficha de otra banda y catálogo en Administración.
import json, datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
HOY = datetime.datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
D = lambda n: (HOY + datetime.timedelta(days=n)).isoformat()
def banda(n, **o):
    d = {"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(o); return d
def fecha(org, dia, grilla, libres, tipo="busca"):
    return {"org":org, "tipo":tipo, "fecha":dia, "hora":"21:00", "zona":"CABA", "local":"bar", "lugar":"Bar " + org, "loc":"",
         "menores":{"t":"ne", "h":22}, "grilla":grilla, "libres":libres, "generos":["Rock"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
LOCAL = lambda n, t: {"nombre":n,"zona":"CABA","tipo":t,"ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}
R = lambda l, b, n, tl=None: dict({"loc":l,"banda":b,"n":n,"txt":"ok","f":"2026-11-01"}, **({"tl":tl} if tl else {}))
DB = {"bandas/u1":banda("Uno"), "bandas/u2":banda("Dos", subz=["Villa Crespo","Narnia"]), "bandas/u3":banda("Tres", subz=["villa crespo"]),
      "admins/u3":{},
      "locales/LA":LOCAL("Bar A","bar"), "locales/LB":LOCAL("Bar B","bar"), "locales/LT":LOCAL("Teatro T","teatro"),
      "resenas/LA_u2":R("LA","u2",3), "resenas/LA_u3":R("LA","u3",5,"teatro"),          # la de u3 era de cuando LA era teatro
      "resenas/LB_u2":R("LB","u2",4,"bar"), "resenas/LT_u2":R("LT","u2",5,"teatro"),
      "fechas/fA":fecha("u1", D(5), [{"id":"u1"}], 1),                                   # sin confirmadas → se puede quitar
      "fechas/fB":fecha("u1", D(6), [{"id":"u1"},{"id":"u2"}], 1),                       # con u2 confirmada
      "fechas/fC":fecha("u1", D(7), [{"id":"u1"},{"nombre":"Los de afuera"}], 0, "cerrada"),
      "postulaciones/fB_u3":{"fecha":"fB", "banda":"u3", "org":"u1", "creado":{"__ts":6}},
      "config/subzonas":{"l":[{"n":"Palermo","v":["palermo soho"]}], "x":["Narnia"], "por":"u3", "cuando":{"__ts":1}}}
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
    ctx = br.new_context(viewport={"width":400,"height":860}, timezone_id="America/Argentina/Buenos_Aires"); ctx.route("**/*", route)
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    db = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    main = lambda: p.inner_text("#main")
    hoja = lambda: p.inner_text("#shin")
    def tab(t):
        for _ in range(4):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(600)
    def abrirF(fid):
        tab("fechas"); p.click("[data-segfl=fechas]"); p.wait_for_timeout(300); p.click(f".item[data-fecha={fid}]"); p.wait_for_timeout(500)
    # ===== 1) Puntuación por tipo
    tab("fechas"); p.click("[data-segfl=locales]"); p.wait_for_timeout(800)
    t = main()
    check("pastillas Todos / Bar / Teatro", [x.inner_text() for x in p.query_selector_all("[data-loct]")]==["Todos","Bar / pub","Teatro / sala grande"], [x.inner_text() for x in p.query_selector_all("[data-loct]")])
    check("rankings separados por tipo", "Bar / pub (hasta 100)" in t and "Teatro / sala grande (400+)" in t)
    rk = {x.get_attribute("data-loc"): x.inner_text().split("\n")[0] for x in p.query_selector_all(".item[data-loc]")}
    check("posición dentro del tipo (B 1.º, A 2.º, T 1.º)", {k:rk.get(k) for k in ["LB","LA","LT"]}=={"LB":"1","LA":"2","LT":"1"}, rk)
    check("A promedia solo la de bar (3,0 · 1 exp.)", "3,0" in p.inner_text(".item[data-loc=LA]") and "1 exp." in p.inner_text(".item[data-loc=LA]"), p.inner_text(".item[data-loc=LA]").replace("\n"," | "))
    p.click("[data-loct=teatro]"); p.wait_for_timeout(300)
    check("filtro Teatro muestra solo teatros", [x.get_attribute("data-loc") for x in p.query_selector_all(".item[data-loc]")]==["LT"])
    p.click("[data-loct='']"); p.wait_for_timeout(300)
    p.click(".item[data-loc=LA]"); p.wait_for_timeout(500); t = main()
    check("local: como Bar / pub y 2.º de 2", "1 experiencia como Bar / pub" in t and "2.º de 2 en Bar / pub" in t, t[:300].replace("\n"," | "))
    check("experiencia de otro tipo marcada", "como Teatro / sala grande" in t and "no cuenta para el puntaje actual" in t)
    p.click("#actin [data-act=exp]"); p.wait_for_timeout(300)
    check("hoja explica comparar dentro del tipo", "mismo tipo" in hoja() and "excelente como Bar / pub" in hoja())
    p.click("[data-star='4']"); p.click("[data-act=pubExp]"); p.wait_for_timeout(700)
    r = db().get("resenas/LA_u1", {})
    check("la experiencia guarda tl = bar", r.get("tl")=="bar" and r.get("n")==4, r)
    # ===== 2) Quitar publicación (organizador u1, no administrador)
    abrirF("fA")
    check("sin confirmadas: Quitar publicación normal", p.query_selector("#actin [data-act=borrarF]") is not None)
    p.click("#actin [data-act=borrarF]"); p.click("#actin [data-act=borrarF]"); p.wait_for_timeout(700)
    check("fA quitada", "fechas/fA" not in db())
    abrirF("fB")
    check("con confirmadas: no hay borrarF", p.query_selector("#actin [data-act=borrarF]") is None and p.query_selector("#actin [data-act=quitarFNo]") is not None)
    check("Cancelar la fecha avisa que no se puede quitar", "no se puede quitar" in main())
    p.click("#actin [data-act=quitarFNo]"); p.wait_for_timeout(300)
    check("hoja No se puede quitar con la banda confirmada", "No se puede quitar la publicación" in hoja() and "Dos" in hoja() and "Cancelar la fecha" in hoja(), hoja().replace("\n"," | ")[:250])
    p.click("#shin [data-act=cerrar]"); p.wait_for_timeout(200)
    check("fB sigue", "fechas/fB" in db())
    abrirF("fC"); p.click("#actin [data-act=quitarFNo]"); p.wait_for_timeout(300)
    check("bandas a mano cuentan como confirmadas (y sugiere Editar)", "Los de afuera" in hoja() and "Editar" in hoja())
    p.click("#shin [data-act=cerrar]")
    # ===== 3) Sub-zonas (u1)
    tab("banda"); p.click("[data-paso=basico]"); p.wait_for_timeout(400)
    check("Lo básico tiene 3 campos de sub-zona y Visibles marcado", len(p.query_selector_all("[id^=bSZ]"))==3 and "on" in (p.get_attribute("[data-act=szOc][data-v='0']","class") or ""))
    sug = p.evaluate("[...document.querySelectorAll('#dlSZ option')].map(o=>o.value)")
    check("sugerencias: catálogo + en uso sin revisar, sin descartadas", sug==["Palermo","Villa Crespo"], sug)
    p.fill("#bSZ0", "palermo soho"); p.fill("#bSZ1", "Narnia"); p.fill("#bSZ2", "Boedo"); p.click("#bN"); p.wait_for_timeout(1400)
    check("normaliza la variante y saca la descartada", p.input_value("#bSZ0")=="Palermo" and p.input_value("#bSZ1")=="Boedo" and p.input_value("#bSZ2")=="", [p.input_value("#bSZ%d"%i) for i in range(3)])
    d = db()
    check("visibles: en bandas y en equipos", d["bandas/u1"].get("subz")==["Palermo","Boedo"] and d["equipos/u1"].get("subz")==["Palermo","Boedo"], [d["bandas/u1"].get("subz"), d.get("equipos/u1",{}).get("subz")])
    p.click("[data-act=szOc][data-v='1']"); p.wait_for_timeout(1400); d = db()
    check("ocultas: fuera de bandas, en equipos con subzOc", "subz" not in d["bandas/u1"] and d["equipos/u1"].get("subzOc") is True and d["equipos/u1"].get("subz")==["Palermo","Boedo"])
    p.reload(); p.wait_for_timeout(1500); tab("banda"); p.click("[data-paso=basico]"); p.wait_for_timeout(400)
    check("al volver a entrar siguen ocultas y cargadas", "on" in (p.get_attribute("[data-act=szOc][data-v='1']","class") or "") and p.input_value("#bSZ0")=="Palermo")
    p.click("[data-act=szOc][data-v='0']"); p.wait_for_timeout(1400)
    check("vuelven a visibles", db()["bandas/u1"].get("subz")==["Palermo","Boedo"] and "subzOc" not in db()["equipos/u1"])
    tab("buscar"); p.wait_for_timeout(500)
    p.evaluate("document.querySelector('[data-det=u2]') && document.querySelector('[data-det=u2]').click()"); p.wait_for_timeout(500)
    t = main()
    check("ficha de otra banda: Barrios sin la descartada", "Barrios: Villa Crespo" in t and "Narnia" not in t, t[:250].replace("\n"," | "))
    # ===== 4) Administrador (u3)
    p.evaluate("localStorage.setItem('__U','u3')"); p.reload(); p.wait_for_timeout(1500)
    abrirF("fB")
    check("admin ve sección Administración en fecha ajena", "Quitar publicación (administración)" in main())
    p.click("[data-act=quitarFA]"); p.wait_for_timeout(800); h = hoja()
    check("advertencia con banda confirmada y postulación", "No se puede deshacer" in h and "Dos" in h and "1 postulación" in h and "cancele" in h, h.replace("\n"," | ")[:400])
    p.click("#shin [data-act=cerrar]"); p.wait_for_timeout(200)
    check("cancelar no borra", "fechas/fB" in db())
    p.click("[data-act=quitarFA]"); p.wait_for_timeout(800); p.click("[data-act=advSi]"); p.wait_for_timeout(900); d = db()
    check("confirmar borra fecha y postulación", "fechas/fB" not in d and "postulaciones/fB_u3" not in d, toast())
    tab("fechas"); p.click("[data-segfl=locales]"); p.wait_for_timeout(600); p.click(".item[data-loc=LB]"); p.wait_for_timeout(500)
    p.click("[data-act=borrarResA]"); p.wait_for_timeout(300)
    check("borrar reseña pide confirmación con advertencia", "Borrar reseña (administración)" in hoja() and "resenas/LB_u2" in db())
    p.click("[data-act=advSi]"); p.wait_for_timeout(800)
    check("confirmada, la reseña se borra", "resenas/LB_u2" not in db())
    tab("buscar"); p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(1200)
    check("Configuraciones muestra Sub-zonas", "Sub-zonas (barrios)" in main() and "1 en el catálogo" in main(), main()[-700:].replace("\n"," | "))
    p.click("[data-act=hojaCfgSZ]"); p.wait_for_timeout(900); h = hoja()
    check("sin revisar: Villa Crespo (2 bandas) y Boedo", "Villa Crespo" in h and "2 bandas" in h and "Boedo" in h, h.replace("\n"," | ")[:300])
    p.click("[data-act=szAprobar][data-n='Villa Crespo']"); p.wait_for_timeout(200)
    p.select_option("[data-szu='Boedo']", "0"); p.wait_for_timeout(200)   # Boedo como variante de Palermo (prueba de unificar)
    p.fill("[data-szn='1']", "Villa Crespo (CABA)"); p.click("[data-act=guardarCfgSZ]"); p.wait_for_timeout(800)
    c = db().get("config/subzonas", {})
    check("catálogo guardado: unificar, aprobar y renombrar", c.get("l")==[{"n":"Palermo","v":["palermo soho","Boedo"]},{"n":"Villa Crespo (CABA)","v":["Villa Crespo"]}] and c.get("x")==["Narnia"], c.get("l"))
    p.evaluate("document.querySelector('[data-det=u2]') && document.querySelector('[data-det=u2]').click()")
    tab("buscar"); p.evaluate("document.querySelector('[data-det=u2]') && document.querySelector('[data-det=u2]').click()"); p.wait_for_timeout(500)
    check("la ficha muestra el nombre normalizado", "Barrios: Villa Crespo (CABA)" in main(), main()[:200].replace("\n"," | "))
    br.close()
print("Errores JS:", errs or "ninguno")
print(f"{sum(res)}/{len(res)} OK")
