# Prueba de v0.0.19 (Géneros que busca la banda en sus fechas) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-generos.py  (index.html se lee de /home/claude/toque)
# Cubre: chips "Géneros que buscás en tus fechas" en Lo básico (se guardan en genBusco); al publicar vienen marcados esos
# (no los de la banda); quitar/agregar en la fecha; "Busca:" en la tarjeta; editar la fecha; sin marcar, el campo se borra
# y vuelven los de la banda; "＋ Sumar un local" en Mejores locales para una banda que no es administradora.
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
def local(n, oculto=False):
    d = {"nombre":n, "zona":"CABA", "tipo":"bar", "ig":"", "carta":"", "comida":"nc", "acceso":"nc", "bano":"nc", "creador":"u2", "por":"u2", "ver":"", "creado":{"__ts":1}, "actualizada":{"__ts":1}}
    if oculto: d.update({"oculto":True, "ocultoPor":"u1", "ocultoCuando":{"__ts":1}})
    return d
FECHA = {"org":"u1", "tipo":"busca", "fecha":"2099-05-10", "hora":"21:00", "zona":"CABA", "local":"bar", "lugar":"Bar Uno", "loc":"l1",
  "lugarD":{"ig":"viejo", "carta":"", "comida":"nc", "acceso":"nc", "bano":"nc"},
  "menores":{"t":"ne", "h":22}, "grilla":[{"id":"u1"}, {"nombre":"Los Amigos"}], "libres":2, "generos":["Rock"], "pub":80, "ticket":5000, "arr":70,
  "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
DB = {"bandas/u1":banda("Admin Uno"), "bandas/u2":banda("Los Otros"), "admins/u1":{},
      "locales/l1":local("Bar Uno"), "locales/l2":local("Antro Oculto", True), "locales/l3":local("Café Tortoni"),
      "fechas/f1":FECHA, "postulaciones/f1_u2":{"fecha":"f1", "banda":"u2", "org":"u1", "creado":{"__ts":6}}}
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
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    db = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    def tab(t):
        for _ in range(4):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(500)
    on = lambda: [x.get_attribute("data-fg") for x in p.query_selector_all("[data-fg].on")]
    # --- Mi banda → Lo básico
    tab("banda"); p.click("[data-paso=basico]"); p.wait_for_timeout(400)
    check("Lo básico tiene Géneros que buscás en tus fechas", len(p.query_selector_all("[data-bgb]"))==18 and not p.query_selector_all("[data-bgb].on"))
    p.click("[data-bgb=Jazz]"); p.click("[data-bgb=Funk]"); p.wait_for_timeout(1300)
    b = db()["bandas/u1"]
    check("se guardan en genBusco (géneros de la banda intactos)", b.get("genBusco")==["Jazz","Funk"] and b["generos"]==["Rock"], b.get("genBusco"))
    # --- Publicar: vienen esos
    tab("fechas"); p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
    check("al publicar vienen los de Mi banda", sorted(on())==["Funk","Jazz"], on())
    check("nota de dónde vienen", "Géneros que buscás en tus fechas" in p.inner_text("#main"))
    p.click("[data-fg=Funk]"); p.click("[data-fg=Rock]")
    p.click("[data-act=publicarF]"); p.wait_for_timeout(900)
    fs = {k:v for k,v in db().items() if k.startswith("fechas/") and k!="fechas/f1"}
    f = list(fs.values())[0] if fs else {}
    check("la fecha guarda los editados", sorted(f.get("generos",[]))==["Jazz","Rock"], [f.get("generos"), toast()])
    fid = list(fs.keys())[0].split("/")[1] if fs else ""
    tab("fechas")
    tx = p.inner_text(f".item[data-fecha={fid}]") if fid else ""
    check("la tarjeta muestra Busca:", "Busca:" in tx and "Jazz" in tx, tx.replace("\n"," | "))
    # --- Editar la fecha
    p.click(f".item[data-fecha={fid}]"); p.wait_for_timeout(500); p.click("#actin [data-act=editarF]"); p.wait_for_timeout(500)
    check("editar trae los de la fecha", sorted(on())==["Jazz","Rock"], on())
    p.click("[data-fg=Jazz]"); p.click("[data-fg=Pop]"); p.click("[data-act=publicarF]"); p.wait_for_timeout(900)
    check("editar guarda quitar/agregar", sorted(db()["fechas/"+fid]["generos"])==["Pop","Rock"], db()["fechas/"+fid]["generos"])
    # --- Sin marcar: vuelve a los de la banda
    tab("banda"); p.click("[data-paso=basico]"); p.wait_for_timeout(400)
    check("Lo básico los muestra marcados", sorted(x.get_attribute("data-bgb") for x in p.query_selector_all("[data-bgb].on"))==["Funk","Jazz"])
    p.click("[data-bgb=Jazz]"); p.click("[data-bgb=Funk]"); p.wait_for_timeout(1300)
    check("sin marcar, el campo se borra", "genBusco" not in db()["bandas/u1"], db()["bandas/u1"].get("genBusco"))
    tab("fechas"); p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
    check("sin marcar, vienen los de la banda", on()==["Rock"], on())
    # --- Locales: una banda que no administra
    p.evaluate("localStorage.setItem('__U','u2')"); p.reload(); p.wait_for_timeout(1500)
    tab("fechas"); p.click("[data-segfl=locales]"); p.wait_for_timeout(500)
    check("Mejores locales tiene Sumar un local (no administradora)", p.query_selector("[data-act=nuevoLocal]") is not None)
    br.close()
print("Errores JS:", errs or "ninguno")
print(f"{sum(res)}/{len(res)} OK")
