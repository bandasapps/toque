# Prueba de v0.0.18 (Editar una fecha + Locales en Administración) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-editar.py  (index.html se lee de /home/claude/toque)
# Cubre: botón Editar solo para quien organiza; formulario precargado; Atrás vuelve a la fecha; guardar cambios (creada intacta,
# marca cambio con hora/día, lugarD viejo se quita); "No hubo cambios"; pasar a Próximo toque; la banda postulada ve "Cambió"
# en la lista hasta abrir la fecha y el aviso en la fecha; Locales en Administración (lista con ocultos, buscar, agregar,
# editar un oculto con copia, ocultar).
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
    preg = lambda: p.query_selector("#preg") and p.inner_text("#preg")
    def abrirF1():
        p.click("[data-tab=fechas]"); p.wait_for_timeout(600); p.click("[data-fecha=f1]"); p.wait_for_timeout(500)
    # --- Editar (cuenta u1, organiza)
    abrirF1()
    check("la fecha propia tiene Editar", p.query_selector("#actin [data-act=editarF]") is not None)
    p.click("#actin [data-act=editarF]"); p.wait_for_timeout(500)
    check("formulario de edición precargado", p.inner_text("#main h1")=="Editar la fecha" and p.input_value("#nH")=="21:00" and p.input_value("#nLoc")=="l1" and p.input_value("#nO")=="Los Amigos" and p.input_value("#nN")=="2" and p.input_value("#nT")=="5000",
          [p.input_value("#nH"), p.input_value("#nLoc"), p.input_value("#nO")])
    check("el botón dice Guardar cambios", "Guardar cambios" in p.inner_text("[data-act=publicarF]"))
    p.evaluate("history.back()"); p.wait_for_timeout(400)
    check("Atrás sin cambios vuelve a la fecha", p.query_selector("#actin [data-act=editarF]") is not None and not preg())
    p.click("#actin [data-act=editarF]"); p.wait_for_timeout(400); p.fill("#nH", "22:30")
    p.evaluate("history.back()"); p.wait_for_timeout(300)
    check("Atrás con cambios pregunta", "cambios de la fecha" in (preg() or ""))
    p.click("#preg [data-preg='0']"); p.wait_for_timeout(200)
    p.fill("#nNo", "Traer cables"); p.click("[data-act=publicarF]"); p.wait_for_timeout(700)
    f = db()["fechas/f1"]
    check("guarda hora y nota", f["hora"]=="22:30" and f["nota"]=="Traer cables", [f["hora"], f["nota"]])
    check("marca cambio = hora, con hora del servidor", f.get("cambio",{}).get("c")==["hora"] and isinstance(f["cambio"].get("t"), dict), f.get("cambio"))
    check("creada y org quedan como estaban; lugarD viejo se quita", f["creada"]=={"__ts":5} and f["org"]=="u1" and "lugarD" not in f)
    check("grilla conserva Los Amigos", f["grilla"]==[{"id":"u1"},{"nombre":"Los Amigos"}], f["grilla"])
    check("vuelve a la fecha con aviso", "Cambios guardados" in toast() and p.query_selector("#actin [data-act=editarF]") is not None, toast())
    # sin cambios
    nW = p.evaluate("window.__WRITES.length")
    p.click("#actin [data-act=editarF]"); p.wait_for_timeout(400); p.click("[data-act=publicarF]"); p.wait_for_timeout(500)
    check("sin cambios: no escribe y avisa", p.evaluate("window.__WRITES.length")==nW and "No hubo cambios" in toast(), toast())
    # día + Próximo toque
    p.click("#actin [data-act=editarF]"); p.wait_for_timeout(400)
    p.fill("#nF", "2099-05-11"); p.check("[name=tipo][value=cerrada]"); p.wait_for_timeout(100)
    check("al elegir Próximo toque se esconde Cuántas faltan", p.eval_on_selector("#boxLib", "e=>e.hidden"))
    p.click("[data-act=publicarF]"); p.wait_for_timeout(700)
    f = db()["fechas/f1"]
    check("día cambiado y cerrada (libres 0)", f["fecha"]=="2099-05-11" and f["tipo"]=="cerrada" and f["libres"]==0, [f["fecha"], f["tipo"], f["libres"]])
    check("marca acumula día y hora", f["cambio"]["c"]==["dia","hora"], f["cambio"])
    check("la postulación sigue", "postulaciones/f1_u2" in db())
    # lugar: a definir
    p.click("#actin [data-act=editarF]"); p.wait_for_timeout(400); p.select_option("#nLoc", ""); p.click("[data-act=publicarF]"); p.wait_for_timeout(700)
    f = db()["fechas/f1"]
    check("lugar a definir: marca lugar", f["loc"]=="" and f["cambio"]["c"]==["dia","hora","lugar"], [f["loc"], f["cambio"]])
    p.click("#actin [data-act=editarF]"); p.wait_for_timeout(400); p.select_option("#nLoc", "l1"); p.click("[data-act=publicarF]"); p.wait_for_timeout(700)
    check("vuelve a Bar Uno", db()["fechas/f1"]["loc"]=="l1")
    # --- Locales en Administración (u1 es administrador)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(400)
    p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
    txt = p.inner_text("#admIn")
    check("sección Locales con los ocultos primero", "Locales" in txt and txt.find("Antro Oculto") < txt.find("Bar Uno") and "oculto" in txt and "3 locales en total" in txt)
    p.fill("#admLq", "tortoni"); p.wait_for_timeout(200)
    check("buscar sin tildes filtra", "Café Tortoni" in p.inner_text("#admLl") and "Bar Uno" not in p.inner_text("#admLl"))
    p.fill("#admLq", "")
    p.click("#admIn [data-act=editLocalA][data-id=l2]"); p.wait_for_timeout(300)
    p.fill("#eI", "antro.oculto"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(700)
    l2 = db()["locales/l2"]
    check("editar un local oculto: guarda, sigue oculto y deja copia", l2["ig"]=="antro.oculto" and l2["oculto"]==True and l2["ver"] and ("locales/l2/versiones/" + l2["ver"]) in db(), l2)
    check("después de editar sigue en Administración", p.query_selector("#admIn") is not None)
    p.click("#admIn [data-act=nuevoLocal]"); p.wait_for_timeout(300)
    p.fill("#eN", "La Trastienda"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(700)
    nuevos = [k for k,v in db().items() if k.startswith("locales/") and k.count("/")==1 and v.get("nombre")=="La Trastienda"]
    check("agregar local: se crea y se abre", len(nuevos)==1 and "La Trastienda" in p.inner_text("#main h1"))
    p.evaluate("history.back()"); p.wait_for_timeout(500)
    check("Volver desde el local nuevo: Administración", p.query_selector("#admIn") is not None)
    b = "#admIn [data-act=ocultarL][data-id=l3]"
    p.click(b); p.wait_for_timeout(150); p.click(b); p.wait_for_timeout(700)
    check("ocultar desde la lista", db()["locales/l3"].get("oculto")==True)
    # --- La banda postulada (u2) ve la marca
    p.evaluate("localStorage.setItem('__U','u2')"); p.reload(); p.wait_for_timeout(1500)
    p.click("[data-tab=fechas]"); p.wait_for_timeout(800)
    item = p.query_selector("[data-fecha=f1]")
    check("u2 (postulada) ve 'Cambió' en la lista", item is not None and "Cambió" in item.inner_text())
    p.click("[data-fecha=f1]"); p.wait_for_timeout(500)
    m = p.inner_text("#main")
    check("en la fecha: aviso con lo que cambió", "cambió el día, la hora y el lugar" in m, m[:200])
    check("u2 no ve el botón Editar", p.query_selector("#actin [data-act=editarF]") is None)
    p.evaluate("history.back()"); p.wait_for_timeout(500)
    item = p.query_selector("[data-fecha=f1]")
    check("después de abrirla, la marca se va de la lista", item is not None and "Cambió" not in item.inner_text())
    br.close()
print("Errores de página:", errs or "ninguno")
print(f"{sum(res)}/{len(res)} OK")
