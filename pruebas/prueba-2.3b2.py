# Prueba de la etapa 2.3b2 (v0.0.10) con Firebase simulado. Uso en el entorno de Claude:
#   cp -r pruebas/mock /tmp/pt/mock && python3 -I pruebas/prueba-2.3b2.py  (index.html se lee de /home/claude/toque)
import json, sys, time
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
from datetime import date, timedelta
d0 = (date.today()+timedelta(days=10)).isoformat()
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
def fecha(org, lugar, ld=None, loc=None, z="CABA"):
    f = {"org":org,"tipo":"busca","fecha":d0,"hora":"21:00","zona":z,"local":"bar","lugar":lugar,"menores":{"t":"ne","h":22},"grilla":[{"id":org}],"libres":2,"generos":["Rock"],"pub":100,"ticket":5000,"arr":70,"equipo":[],"nota":"","creada":{"__ts":1},"actualizada":{"__ts":1}}
    if ld: f["lugarD"] = ld
    if loc: f["loc"] = loc
    return f
LOCAL = lambda n, z="CABA", ig="": {"nombre":n,"zona":z,"tipo":"bar","ig":ig,"carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Los Uno"), "bandas/u2":banda("Las Dos"),
  "locales/L1":LOCAL("Bar Uno", ig="baruno"),
  "resenas/L1_u2":{"loc":"L1","banda":"u2","n":4,"txt":"Bien","f":"2026-11-01"},
  "fechas/f1":fecha("u1","bar uno ",{"ig":"otro","carta":"","comida":"comida","acceso":"si","bano":"nc"}),
  "fechas/f2":fecha("u1","El Nuevo",{"ig":"elnuevo","carta":"https://a.com/c.pdf","comida":"bebida","acceso":"no","bano":"si"}),
  "fechas/f4":fecha("u1","El Nuevo",None),
  "fechas/f3":fecha("u2","Otro de Dos",{"ig":"otro2","carta":"","comida":"nc","acceso":"nc","bano":"nc"}),
  "fechas/f5":fecha("u2","",None),
}
errs = []
def page_for(ctx, uid):
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(uid+": "+str(e)))
    p.on("console", lambda m: m.type=="error" and errs.append(uid+" console: "+m.text))
    p.add_init_script(f"window.__UID={json.dumps(uid)}; window.TOQUE_FB_BASE='https://mock.test/';")
    p.add_init_script("""(()=>{ try{ const k = 'toque_busco_' + (window.__UID || 'demo'); if(!localStorage.getItem(k)) localStorage.setItem(k, JSON.stringify(['CABA','Buenos Aires','La Plata','Rosario','Funes'])); }catch(e){} })();""")   # v0.0.14: "Busco en" ya elegido
    return p
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width":400,"height":860})
    ctx.route("**/*", route)
    p = page_for(ctx, "u1")
    p.goto("https://toque.test/")
    p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); localStorage.removeItem('toque_modo'); }", DB)
    p.reload(); p.wait_for_timeout(1200)
    p.click("[data-tab=fechas]"); p.wait_for_timeout(1500)
    db = p.evaluate("JSON.parse(localStorage.__DB)")
    print("f1.loc", db["fechas/f1"].get("loc"), "| f2.loc", db["fechas/f2"].get("loc"), "| f4.loc", db["fechas/f4"].get("loc"), "| f3.loc", db["fechas/f3"].get("loc"))
    nl = [k for k in db if k.startswith("locales/") and k!="locales/L1"]
    print("locales nuevos", [(k, db[k]["nombre"], db[k]["ig"], db[k]["comida"], db[k]["carta"]) for k in nl])
    print("toast:", p.inner_text("#toast") if p.query_selector("#toast") else "")
    p.screenshot(path="/tmp/pt/1-lista.png", full_page=True)
    # abrir f1
    p.click("[data-fecha=f1]"); p.wait_for_timeout(500)
    print("hero:", p.inner_text(".hero h1"), "| reput:", p.inner_text("main").count("Ver reputación"))
    p.screenshot(path="/tmp/pt/2-fecha.png", full_page=True)
    p.click("[data-loc=L1]"); p.wait_for_timeout(500)
    t = p.inner_text("main"); print("local tiene Próximas:", "Próximas fechas acá" in t, "| fechas listadas:", p.eval_on_selector_all("main [data-fecha]", "e=>e.map(x=>x.dataset.fecha)"))
    p.screenshot(path="/tmp/pt/3-local.png", full_page=True)
    # Publicar con local existente
    p.click("[data-act=back]"); p.wait_for_timeout(300); p.click("[data-act=back]"); p.wait_for_timeout(300)
    def publicar(sel, nombre=None, zona=None):
        if not p.query_selector("[data-paso=publicar]"): p.click("[data-act=back]"); p.wait_for_timeout(400)
        p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
        opts = p.eval_on_selector_all("#nLoc option", "e=>e.map(x=>x.textContent)")
        if sel=="nuevo":
            p.select_option("#nLoc", "nuevo"); 
            if zona: p.select_option("#nZ", zona)
            p.fill("#lN", nombre); p.fill("#lI", "@salan")
        else: p.select_option("#nLoc", sel)
        p.click("[data-act=publicarF]"); p.wait_for_timeout(700)
        return opts
    before = set(json.loads(p.evaluate("localStorage.__DB")).keys())
    opts = publicar("L1"); print("opciones:", opts)
    print("toast:", p.inner_text("#toast"))
    publicar("nuevo", "BAR UNO"); print("toast dup:", p.inner_text("#toast"))
    publicar("nuevo", "Sala Nueva", "Buenos Aires"); print("toast nuevo:", p.inner_text("#toast"))
    print("hero:", p.inner_text(".hero h1"), "| reput:", "Ver reputación" in p.inner_text("main"))
    p.screenshot(path="/tmp/pt/4-publicada.png", full_page=True)
    db = json.loads(p.evaluate("localStorage.__DB"))
    for k in sorted(set(db)-before): print("  nuevo", k, {x:db[k].get(x) for x in ("lugar","loc","zona","lugarD","nombre","ig")})
    # cuenta 2
    p2 = page_for(ctx, "u2"); p2.goto("https://toque.test/"); p2.wait_for_timeout(1200)
    p2.click("[data-tab=fechas]"); p2.wait_for_timeout(1500)
    db = json.loads(p2.evaluate("localStorage.__DB"))
    print("u2: f3.loc", db["fechas/f3"].get("loc"), "| f5.loc", db["fechas/f5"].get("loc"))
    p2.click("[data-fecha=f2]"); p2.wait_for_timeout(500); print("u2 ve f2:", p2.inner_text(".hero h1"), "Ver reputación" in p2.inner_text("main"))
    p2.screenshot(path="/tmp/pt/5-u2.png", full_page=True)
    print("errores:", errs)
    b.close()
