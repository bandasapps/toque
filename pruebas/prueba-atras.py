# Prueba del botón Atrás (v0.0.17) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-atras.py  (index.html se lee de /home/claude/toque)
# Cubre: pestañas (vuelve a la anterior), detalle de banda, filtro sin pregunta, hoja con texto (pregunta), Publicar una fecha
# (pregunta), cambios de zonas (pregunta), salir de la app (pregunta, Quedarme, Atrás con la pregunta abierta, Salir).
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Admin Uno"), "bandas/u2":banda("Los Otros"), "admins/u1":{}}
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
    p.on("pageerror", lambda e: p.url.startswith("https://toque.test") and errs.append(str(e)))   # al salir queda about:blank (sin localStorage)
    p.add_init_script("['u1','u2','u3','u4','inv','demo','anon1'].forEach(k=>localStorage.getItem('toque_radar_'+k)||localStorage.setItem('toque_radar_'+k,'{\"on\":false}'));")   # v0.5.0: sin el Radar al iniciar (esta prueba es de antes)
    p.add_init_script(f"window.__UID='u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_u1', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    atras = lambda: (p.evaluate("history.back()"), p.wait_for_timeout(350))
    preg = lambda: p.query_selector("#preg") and p.inner_text("#preg")
    on = lambda t: p.eval_on_selector(f"[data-tab={t}]", "e=>e.classList.contains('on')")
    # pestañas
    p.click("[data-tab=buscar]"); p.wait_for_timeout(300)
    check("al tocar, queda la entrada propia en el historial", p.evaluate("history.state && history.state.toque")==1)
    p.click("[data-tab=fechas]"); p.wait_for_timeout(300)
    atras(); check("Atrás en Fechas vuelve a Buscar", on("buscar"))
    # detalle de banda
    p.click("[data-det]"); p.wait_for_timeout(300); check("abre el detalle", "Volver" in p.inner_text("#hd"))
    atras(); check("Atrás en el detalle vuelve a la lista", on("buscar") and "Volver" not in p.inner_text("#hd") and not preg())
    # filtro: cierra sin preguntar
    p.click("[data-sheet=mas]"); p.wait_for_timeout(300); p.fill("#fP", "120")
    atras(); check("filtro con cambios: Atrás lo cierra sin preguntar", not p.eval_on_selector("#sheet","e=>e.classList.contains('on')") and not preg())
    # hoja de formulario con texto
    p.evaluate("abrirHoja('<h3>x</h3><textarea id=\"tx\"></textarea>')"); p.fill("#tx", "hola")
    atras(); check("hoja con texto: pregunta antes de cerrar", "Descartar lo que escribiste" in (preg() or ""))
    atras(); check("Atrás con la pregunta abierta: la cierra y la hoja sigue", not preg() and p.eval_on_selector("#sheet","e=>e.classList.contains('on')"))
    atras(); p.click("#preg [data-preg='1']"); p.wait_for_timeout(200)
    check("Descartar cierra la hoja", not p.eval_on_selector("#sheet","e=>e.classList.contains('on')"))
    # Publicar una fecha
    p.click("[data-tab=fechas]"); p.wait_for_timeout(400); p.click("[data-paso=publicar]"); p.wait_for_timeout(300)
    atras(); check("Publicar sin escribir: vuelve sin preguntar", not preg() and not p.query_selector("#nNo"))
    p.click("[data-paso=publicar]"); p.wait_for_timeout(300); p.fill("#nNo", "nota")
    atras(); check("Publicar con texto: pregunta", "Descartar la fecha" in (preg() or ""))
    p.click("#preg [data-preg='0']"); p.wait_for_timeout(200)
    check("Seguir: queda el formulario con lo escrito", p.input_value("#nNo")=="nota")
    atras(); p.click("#preg [data-preg='1']"); p.wait_for_timeout(300)
    check("Descartar: vuelve a Fechas", on("fechas") and not p.query_selector("#nNo"))
    # zonas
    p.click("[data-act=zonas]"); p.wait_for_timeout(300); p.click("[data-zsel='Rosario']"); p.wait_for_timeout(200)
    atras(); check("zonas con cambios: pregunta", "cambios de zonas" in (preg() or ""))
    p.click("#preg [data-preg='1']"); p.wait_for_timeout(300); check("Descartar zonas: vuelve sin cambiar", on("fechas") and "Rosario" in p.evaluate("JSON.stringify(BUSCO)") if p.evaluate("typeof BUSCO")!="undefined" else on("fechas"))
    # salida
    atras(); check("Fechas → Buscar (pila)", on("buscar"))
    atras(); check("Buscar → Mi banda (pila)", on("banda"))
    atras(); check("en la primera pantalla: pregunta si sale", "Salir de TOQUE" in (preg() or ""))
    p.click("#preg [data-preg='0']"); p.wait_for_timeout(200); check("Quedarme: sigue en la app", not preg() and p.url.startswith("https://toque.test"))
    atras(); p.click("#preg [data-preg='1']"); p.wait_for_timeout(900)
    check("Salir: deja la app", not p.url.startswith("https://toque.test") or "Atrás otra vez" in p.inner_text("#toast"), p.url)
    check("sin errores de página", not errs, errs)
    br.close()
print(f"\n{sum(res)}/{len(res)} OK")
