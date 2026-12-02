# Prueba de v0.1.6 (Backline del lugar) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-backline.py  (index.html se lee de /home/claude/toque)
# Cubre: local de antes = "Sin datos"; Cargar backline (cantidad y detalle) con copia en versiones/ (el mock controla que la
# copia lleve el backline con los valores por defecto de las reglas); "Ofrece" sin nada marcado no se guarda; "No hubo
# cambios"; segunda edición; Historial; "con backline" en Mejores locales; al publicar, caja del backline debajo de Lugar y
# "Equipo en el lugar" marcado solo (con Micrófonos con pie); la fecha muestra el backline en "El lugar"; local nuevo al
# publicar con el equipo marcado como backline; editar una fecha no cambia el equipo solo; demo.
import json
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
d0 = (date.today()+timedelta(days=10)).isoformat()
def banda(n): return {"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
LOCAL = lambda n: {"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Los Uno"), "bandas/u2":banda("Las Dos"), "locales/L1":LOCAL("Bar Uno"), "locales/L2":LOCAL("Otro Bar")}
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
    p.on("console", lambda m: m.type=="error" and "Failed to load resource" not in m.text and "MIME type" not in m.text and errs.append("console: "+m.text))   # sw.js / íconos: el servidor de prueba devuelve el HTML
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}'); localStorage.setItem('toque_busco_demo', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    main = lambda: p.inner_text("#main")
    db = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    p.click("[data-tab=fechas]"); p.wait_for_timeout(400); p.click("[data-segfl=locales]"); p.wait_for_timeout(800)
    p.click("[data-loc=L1]"); p.wait_for_timeout(500); t = main()
    check("local de antes: Sin datos y Cargar backline", "Backline" in t and "Sin datos del backline" in t and "Cargar backline" in t)
    p.click("[data-act=editBL]"); p.wait_for_timeout(400)
    check("hoja con Backline; la lista empieza con Micrófonos con pie", p.query_selector("#eBE") is not None and p.is_hidden("#boxBL")
          and p.inner_text("#boxBL [data-blc]") == "Micrófonos con pie" if p.query_selector("#boxBL [data-blc]") else False)
    p.select_option("#eBE", "si"); p.wait_for_timeout(150)
    check("Ofrece backline muestra la lista", p.is_visible("#boxBL"))
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(400)
    check("Ofrece sin nada marcado no se guarda", "Marcá qué equipo" in toast() and "bl" not in db()["locales/L1"])
    p.click("[data-blc=mics]"); p.fill("[data-blk=mics] [data-bln]", "2"); p.fill("[data-blk=mics] [data-bld]", "Shure SM58")
    p.click("[data-blc=bateria]"); p.fill("[data-blk=bateria] [data-bld]", "Ludwig, sin platillos ni fierros")
    p.fill("#eBN", "Traer redoblante y pedales")
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); d = db(); L1 = d["locales/L1"]
    check("guardado: bl, blE y blN", L1.get("bl")==[{"k":"mics","n":2,"d":"Shure SM58"},{"k":"bateria","n":0,"d":"Ludwig, sin platillos ni fierros"}] and L1.get("blE")=="si" and L1.get("blN")=="Traer redoblante y pedales", L1)
    vs = [k for k in d if k.startswith("locales/L1/versiones/")]
    check("copia con el backline por defecto", len(vs)==1 and d[vs[0]]["antes"]["bl"]==[] and d[vs[0]]["antes"]["blE"]=="nc", vs)
    t = main()
    check("el local muestra el backline", "Micrófonos con pie" in t and "Shure SM58" in t and "Ludwig, sin platillos ni fierros" in t and "Traer redoblante" in t and "Editar backline" in t)
    p.click("[data-act=editBL]"); p.wait_for_timeout(300)
    check("al editar vuelve cargado", p.is_visible("#boxBL") and p.input_value("[data-blk=mics] [data-bln]")=="2")
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(400)
    check("sin cambios: No hubo cambios", "No hubo cambios" in toast() and len([k for k in db() if k.startswith("locales/L1/versiones/")])==1)
    p.click("[data-act=editBL]"); p.wait_for_timeout(300); p.fill("[data-blk=mics] [data-bln]", "3"); p.click("[data-blc=monitores]")
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); d = db()
    check("segunda edición (la copia = lo de antes)", d["locales/L1"]["bl"][0]["n"]==3 and len([k for k in d if k.startswith("locales/L1/versiones/")])==2 and not errs, errs[-2:])
    p.click("[data-act=histLocal]"); p.wait_for_timeout(600); h = p.inner_text("#shin")
    check("Historial: Backline", "Cambió: Backline" in h and "2 × Micrófonos con pie (Shure SM58)" in h, h[:300].replace("\n"," | "))
    p.click("#shin [data-act=cerrar]"); p.wait_for_timeout(200)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(400)
    check("Mejores locales: con backline", "Bar Uno" in main() and "con backline" in main())
    # Publicar en un local con backline
    p.click("[data-segfl=fechas]"); p.wait_for_timeout(300); p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
    check("chips de Equipo en el lugar con Micrófonos con pie", p.query_selector("[data-fe=mics]") is not None)
    p.select_option("#nLoc", "L1"); p.wait_for_timeout(300)
    on = p.evaluate("[...document.querySelectorAll('[data-fe].on')].map(x=>x.dataset.fe)")
    check("caja del backline debajo de Lugar y equipo marcado solo", "Backline de Bar Uno" in p.inner_text("#boxBlF") and sorted(on)==["bateria","mics","monitores"], on)
    p.click("[data-fe=bateria]")
    p.click("[data-act=publicarF]"); p.wait_for_timeout(900); d = db()
    fs = [k for k in d if k.startswith("fechas/") and d[k].get("loc")=="L1"]
    check("la fecha guarda el equipo ajustado", len(fs)==1 and sorted(d[fs[0]]["equipo"])==["mics","monitores"], [d[k]["equipo"] for k in fs])
    fid = fs[0].split("/")[1] if fs else ""
    p.evaluate(f"document.querySelector('[data-fecha=\"{fid}\"]') && document.querySelector('[data-fecha=\"{fid}\"]').click()"); p.wait_for_timeout(500); t = main()
    check("la fecha muestra Equipo en el lugar y el backline del local", "Equipo en el lugar" in t and "Micrófonos con pie" in t and "Backline del local" in t and "Traer redoblante" in t, t[:400].replace("\n"," | "))
    # Editar la fecha: cambiar de local no cambia el equipo solo
    p.click("[data-act=editarF]"); p.wait_for_timeout(500); p.select_option("#nLoc", "L2"); p.wait_for_timeout(300)
    on = p.evaluate("[...document.querySelectorAll('[data-fe].on')].map(x=>x.dataset.fe)")
    check("editar: el equipo queda como estaba; L2 sin datos", sorted(on)==["mics","monitores"] and "Sin datos del backline" in p.inner_text("#boxBlF"), on)
    p.reload(); p.wait_for_timeout(1500)   # (Atrás preguntaría por descartar los cambios)
    # Local nuevo al publicar: guarda el equipo como backline
    p.click("[data-tab=fechas]"); p.wait_for_timeout(300); p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
    p.select_option("#nLoc", "nuevo"); p.wait_for_timeout(200); p.fill("#lN", "La Nueva Sala"); p.click("[data-fe=consola]"); p.click("[data-fe=mics]")
    check("tilde Guardar como backline marcado", p.is_checked("#lBL"))
    p.click("[data-act=publicarF]"); p.wait_for_timeout(900); d = db()
    nl = [d[k] for k in d if k.startswith("locales/") and k.count("/")==1 and d[k]["nombre"]=="La Nueva Sala"]
    check("local nuevo con backline", len(nl)==1 and nl[0].get("blE")=="si" and sorted(i["k"] for i in nl[0]["bl"])==["consola","mics"], nl)
    check("sin errores en modo real", not errs, errs[-3:])
    # demo
    p.evaluate("localStorage.setItem('toque_modo','demo')"); p.reload(); p.wait_for_timeout(1200)
    p.click("[data-tab=fechas]"); p.wait_for_timeout(300); p.click("[data-segfl=locales]"); p.wait_for_timeout(300)
    p.click("[data-loc=l1]"); p.wait_for_timeout(300); t = main()
    check("demo: backline de ejemplo", "Shure SM58" in t and "Traer platillos" in t)
    p.click("[data-act=editBL]"); p.wait_for_timeout(300); p.select_option("#eBE", "no"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(400)
    check("demo: No ofrece", "No ofrece backline" in main())
    check("sin errores", not errs, errs[-3:])
    br.close()
print(f"{sum(res)}/{len(res)} OK")
