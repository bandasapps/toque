# Prueba de la etapa 4.1c (v0.0.16) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-4.1c.py  (index.html se lee de /home/claude/toque)
# Cubre: Configuraciones → Zonas (agregar, renombrar, quitar, ordenar, alcance, validaciones); bandas con el nombre viejo de
# una zona o con una localidad del alcance como zona; "Busco en" con el alcance; localidad en Lo básico; Aviso a la banda
# oculta (Sí/No); reglas viejas publicadas (guardar sin localidad).
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
ZONAS_CFG = [{"z":z, "d":""} for z in ZS]
DB = {"bandas/u1":banda("Admin Uno"), "bandas/u2":banda("Las de Funes", "Funes"), "bandas/u3":banda("Los de Berisso", "Berisso"), "admins/u1":{},
      "config/general":{"ticket":{"paso":100,"min":0,"max":90000,"avMin":"a","avMax":"b"},"equipos":[{"k":"ampGuitarra","t":"Amplificador de guitarra"}],"eqNota":"x","zonas":ZONAS_CFG,"por":"u1","cuando":{"__ts":1}}}
errs = []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def page_for(ctx, uid, viejas=False, busco=ZS):
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(uid)+": "+str(e)))
    p.on("console", lambda m: m.type=="error" and "permission" not in m.text and "ERR_FAILED" not in m.text and errs.append(str(uid)+" console: "+m.text))
    p.add_init_script(f"window.__UID={json.dumps(uid)}; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS={'true' if viejas else 'false'};"
                      f"localStorage.setItem('toque_busco_{uid}', '{json.dumps(busco)}');")
    return p
dbq = lambda p: json.loads(p.evaluate("localStorage.__DB"))
res = []
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
main = lambda p: p.inner_text("main")
toasts = lambda p: p.inner_text("#toast")
def irAdmin(p):
    p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
def campo(p, i, k): return f"#cfgZL [data-cz='{i}'][data-k='{k}']"
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860})
    ctx.route("**/*", route)
    p = page_for(ctx, "u1"); p.goto("https://toque.test/")
    p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); }", DB)
    p.reload(); p.wait_for_timeout(1500)
    irAdmin(p)
    t = main(p)
    check("Configuraciones muestra Zonas y Aviso a la banda oculta", "Zonas" in t and "Aviso a la banda oculta" in t and "Sí: la banda ve" in t, t[-600:].replace("\n"," | "))
    # 1) Editor de zonas
    p.click("[data-act=hojaCfgZ]"); p.wait_for_timeout(300)
    check("editor con las 5 zonas", len(p.query_selector_all("#cfgZL [data-k='z']"))==5)
    p.fill(campo(p,2,"al"), "Berisso, Ensenada, Rosario")   # Rosario es zona: tiene que rechazarlo
    p.click("[data-act=guardarCfgZ]"); p.wait_for_timeout(300)
    check("rechaza una zona dentro del alcance", "ya es una zona" in toasts(p), toasts(p))
    p.fill(campo(p,2,"al"), "Berisso, Ensenada")
    p.fill(campo(p,4,"z"), "Funes y Roldán"); p.fill(campo(p,4,"al"), "Roldán")
    p.click("[data-act=cfgDelZ][data-i='3']"); p.wait_for_timeout(100)        # quita Rosario
    p.click("[data-act=cfgAddZ]"); p.wait_for_timeout(100)
    p.fill(campo(p,4,"z"), "Mar del Plata"); p.fill(campo(p,4,"d"), "y alrededores"); p.fill(campo(p,4,"al"), "Batán")
    p.click("[data-act=cfgUpZ][data-i='4']"); p.wait_for_timeout(100)        # Mar del Plata antes de Funes y Roldán
    check("muestra 'Antes: Funes' al renombrar", "Antes: Funes" in p.inner_text("#cfgZL"))
    p.screenshot(path="/tmp/pt/41c-1-zonas.png", full_page=True)
    p.click("[data-act=guardarCfgZ]"); p.wait_for_timeout(600)
    z = dbq(p)["config/general"]["zonas"]
    check("orden guardado", [x["z"] for x in z]==["CABA","Buenos Aires","La Plata","Mar del Plata","Funes y Roldán"], [x["z"] for x in z])
    check("alcance y nombre anterior guardados", z[2]["al"]==["Berisso","Ensenada"] and z[4].get("an")==["Funes"] and z[3]["al"]==["Batán"], z)
    # 2) Aviso a la banda oculta: No
    p.click("[data-act=hojaCfgO]"); p.wait_for_timeout(300)
    p.click("[data-act=cfgOcSel][data-v='0']"); p.wait_for_timeout(100)
    p.screenshot(path="/tmp/pt/41c-2-aviso.png")
    p.click("[data-act=guardarCfgO]"); p.wait_for_timeout(600)
    c = dbq(p)["config/general"]
    check("ocAviso false guardado sin perder las zonas", c.get("ocAviso") is False and len(c.get("zonas",[]))==5)
    check("Configuraciones dice No", "No: se oculta sin que la banda se entere" in main(p))
    p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(Object.assign(JSON.parse(localStorage.__DB), {'ocultas/u3':{por:'u1',cuando:{__ts:1}}})))", None)
    # 3) Banda con el nombre viejo (Funes) y banda con una localidad como zona (Berisso)
    p2 = page_for(ctx, "u2", busco=["Funes"]); p2.goto("https://toque.test/"); p2.wait_for_timeout(1800)
    db = dbq(p2)
    check("u2: zona Funes pasa a 'Funes y Roldán' y se guarda", db["bandas/u2"]["zona"]=="Funes y Roldán", db["bandas/u2"]["zona"])
    check("u2: su Busco en también pasa al nombre nuevo", "Funes y Roldán" in p2.inner_text("#hd"), p2.inner_text("#hd"))
    p2.click("[data-act=zonas]"); p2.wait_for_timeout(300)
    t = main(p2)
    check("Busco en muestra el alcance", "Incluye: Berisso, Ensenada" in t and "Incluye: Batán" in t and "Rosario" not in t, t[:400].replace("\n"," | "))
    p2.screenshot(path="/tmp/pt/41c-3-busco.png", full_page=True)
    p2.click("[data-zsel='La Plata']"); p2.click("[data-act=zListo]"); p2.wait_for_timeout(500)
    # 4) Localidad en Lo básico
    p2.click("[data-tab=banda]"); p2.wait_for_timeout(300); p2.click("[data-paso=basico]"); p2.wait_for_timeout(300)
    check("Funes y Roldán tiene alcance: aparece Localidad", p2.query_selector("#bLoc") is not None)
    p2.select_option("#bZ", "La Plata"); p2.wait_for_timeout(200)
    check("al elegir La Plata aparece Localidad con Berisso y Ensenada", "Berisso" in p2.inner_text("#bLoc") and "Ensenada" in p2.inner_text("#bLoc"))
    p2.select_option("#bLoc", "Ensenada"); p2.wait_for_timeout(1300)
    b2 = dbq(p2)["bandas/u2"]
    check("se guarda zona y localidad", b2["zona"]=="La Plata" and b2.get("localidad")=="Ensenada", b2)
    p2.screenshot(path="/tmp/pt/41c-4-basico.png", full_page=True)
    p2.select_option("#bZ", "CABA"); p2.wait_for_timeout(1300)
    b2 = dbq(p2)["bandas/u2"]
    check("al pasar a una zona sin alcance se borra la localidad", b2["zona"]=="CABA" and "localidad" not in b2 and p2.query_selector("#bLoc") is None, b2)
    p2.select_option("#bZ", "La Plata"); p2.wait_for_timeout(200); p2.select_option("#bLoc", "Berisso"); p2.wait_for_timeout(1300)
    p2.close()
    # 5) La banda oculta con aviso No: no ve nada; el admin ve en Buscar la zona y localidad
    p3 = page_for(ctx, "u3", busco=["La Plata"]); p3.goto("https://toque.test/"); p3.wait_for_timeout(1800)
    t = main(p3)
    check("u3 (zona Berisso → La Plata) se guarda en La Plata", dbq(p3)["bandas/u3"]["zona"]=="La Plata")
    check("u3 oculta con aviso No: sin aviso en Mi banda", "Banda oculta" not in t and "oculta" not in t.lower(), t[:300].replace("\n"," | "))
    p3.click("[data-tab=buscar]"); p3.wait_for_timeout(600)
    check("u3 en Buscar (La Plata) ve a Las de Funes con su localidad", "Las de Funes" in main(p3) and "La Plata · Berisso" in main(p3), main(p3)[:300].replace("\n"," | "))
    p3.close()
    # 6) Aviso Sí: la banda oculta lo vuelve a ver
    p.click("[data-act=hojaCfgO]"); p.wait_for_timeout(300); p.click("[data-act=cfgOcSel][data-v='1']"); p.click("[data-act=guardarCfgO]"); p.wait_for_timeout(600)
    check("ocAviso true guardado", dbq(p)["config/general"].get("ocAviso") is True)
    p3 = page_for(ctx, "u3", busco=["La Plata"]); p3.goto("https://toque.test/"); p3.wait_for_timeout(1800)
    check("u3 con aviso Sí: ve Banda oculta", "Banda oculta" in main(p3))
    p3.close()
    # 7) Valores de fábrica en el editor
    p.click("[data-act=hojaCfgZ]"); p.wait_for_timeout(300); p.click("[data-act=cfgFabZ]"); p.wait_for_timeout(200)
    check("valores de fábrica: 5 zonas con Rosario", len(p.query_selector_all("#cfgZL [data-k='z']"))==5 and p.input_value(campo(p,3,"z"))=="Rosario")
    p.click("#shin [data-act=cerrar]"); p.wait_for_timeout(200)
    # 8) Reglas viejas: guardar una banda sin localidad sigue andando (el simulado de reglas viejas no acepta "acepto": se saca)
    p.evaluate("db => { const d = JSON.parse(localStorage.__DB); delete d['bandas/u2'].localidad; delete d['bandas/u2'].acepto; d['bandas/u2'].zona='CABA'; d['bandas/u2'].zonas=['CABA']; localStorage.setItem('__DB', JSON.stringify(d)); }", None)
    p4 = page_for(ctx, "u2", viejas=True); p4.goto("https://toque.test/"); p4.wait_for_timeout(1500)
    p4.click("[data-tab=banda]"); p4.wait_for_timeout(300); p4.click("[data-paso=basico]"); p4.wait_for_timeout(300)
    p4.fill("#bN", "Las de Funes 2"); p4.dispatch_event("#bN", "change"); p4.wait_for_timeout(1300)
    check("reglas viejas: guarda la banda sin localidad", dbq(p4)["bandas/u2"]["nombre"]=="Las de Funes 2")
    p4.close()
    p.close()
    print("Errores de página:", errs or "ninguno")
    print(f"{sum(res)}/{len(res)} OK")
