# Prueba de la v0.2.0 (Etapa D) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.2.0.py  (index.html se lee de /home/claude/toque)
# Cubre: 1) con Viendo = TODO, Fechas y Calendario muestran las fechas de cualquier zona con "Sólo ver" (no se puede
# postular; aviso y botón Cambiar Busco en); con "misma Zona de Búsqueda" no aparecen. 2) BACKLINE/Técnica: título,
# Aclaraciones primero, Agregar equipos (lista entera, sin recortes), cantidad − / +, ítems sin cantidad, Quitar, ítem viejo
# "de la lista anterior". 3) Resguardo: la administración carga el backline (blP 'a'); una banda lo cambia (blA = originales,
# blP 'b'; el mock aplica las reglas); el administrador ve los originales y los restaura con confirmación (blA se borra).
import json
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
D = lambda n: (date.today()+timedelta(days=n)).isoformat()
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
def fecha(org, dia, zona, **o):
    d = {"org":org, "tipo":"busca", "fecha":dia, "hora":"21:00", "zona":zona, "local":"bar", "lugar":"Bar de " + zona, "loc":"",
         "menores":{"t":"ne", "h":22}, "grilla":[{"id":org}], "libres":1, "generos":["Rock"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
LOCAL = lambda n, **o: dict({"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}, **o)
DB = {"bandas/u1":banda("Admin Uno"), "admins/u1":{}, "bandas/u2":banda("Las Dos"), "bandas/u3":banda("Rosarinos", "Rosario"),
      "locales/L1":LOCAL("Bar Uno"), "locales/L2":LOCAL("Bar Viejo", blE="si", bl=[{"k":"consola","n":1,"d":""},{"k":"mics","n":2,"d":""}]),
      "fechas/fC":fecha("u2", D(5), "CABA"), "fechas/fR":fecha("u3", D(6), "Rosario")}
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
    ctx = br.new_context(viewport={"width":360,"height":800}); ctx.route("**/*", route)
    p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
    p.on("console", lambda m: m.type=="error" and "Failed to load resource" not in m.text and "MIME type" not in m.text and errs.append("console: "+m.text))
    p.add_init_script("window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '[\"CABA\"]'); localStorage.setItem('toque_busco_demo', '[\"CABA\"]');")
    p.goto("https://toque.test/"); p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); localStorage.removeItem('toque_viendo'); }", DB); p.reload(); p.wait_for_timeout(1500)
    main = lambda: p.inner_text("#main")
    db = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    def como(u): p.evaluate(f"localStorage.setItem('__U','{u}')"); p.reload(); p.wait_for_timeout(1500)
    # ---------- 1) TODO en Fechas y Calendario ----------
    como("u2")
    p.click("[data-tab=fechas]"); p.wait_for_timeout(500); t = main()
    check("misma zona: no aparece la de Rosario", "Bar de CABA" in t and "Bar de Rosario" not in t)
    p.click("[data-act=viendo]"); p.wait_for_timeout(400); t = main()
    check("TODO: aparece la de Rosario con Sólo ver", "Bar de Rosario" in t and p.inner_text("[data-fecha=fR]").count("Sólo ver")==1 and "Sólo ver" not in p.inner_text("[data-fecha=fC]"))
    p.click("[data-fecha=fR]"); p.wait_for_timeout(400)
    check("fecha de otra zona: aviso y sin Me postulo", "Sólo ver: esta fecha es de Rosario" in main() and p.query_selector("[data-act=postular]") is None
          and "Sólo ver" in p.inner_text("#actin") and p.query_selector("#actin [data-act=zonas]") is not None, p.inner_text("#actin"))
    check("no dice Encaja", "Encaja con tu banda" not in main())
    p.click("#hd [data-act=back]"); p.wait_for_timeout(300)
    p.click("[data-segfl=cal]"); p.wait_for_timeout(400)
    dR = D(6); p.evaluate(f"(document.querySelector('[data-cdia=\"{dR}\"]')||{{}}).click && document.querySelector('[data-cdia=\"{dR}\"]').click()"); p.wait_for_timeout(300)
    cls = p.evaluate(f"(document.querySelector('[data-cdia=\"{dR}\"]')||{{}}).className||''")
    check("Calendario TODO: el día de Rosario aparece, gris (no puede)", "e-no" in cls and "Bar de Rosario" in main(), cls)
    check("leyenda: sólo ver", "sólo ver (fuera de Busco en)" in main())
    p.click("[data-act=viendo]"); p.wait_for_timeout(300)
    cls = p.evaluate(f"(document.querySelector('[data-cdia=\"{dR}\"]')||{{}}).className||''")
    check("Calendario misma zona: el día de Rosario vacío", "e-" not in cls, cls)
    p.click("[data-segfl=fechas]"); p.wait_for_timeout(300)
    # ---------- 2) Administración carga el backline ----------
    como("u1")
    p.click("[data-tab=fechas]"); p.wait_for_timeout(300); p.click("[data-segfl=locales]"); p.wait_for_timeout(800)
    p.click("[data-loc=L1]"); p.wait_for_timeout(500); t = main()
    check("sección BACKLINE/Técnica con subtítulo", "BACKLINE/Técnica" in t and "equipos que ofrece el Local o la Producción" in t and "Cargar BACKLINE/Técnica" in t)
    p.click("[data-act=editBL]"); p.wait_for_timeout(400)
    orden = p.evaluate("() => { const a = document.querySelector('#blTop'), b = document.querySelector('#eBN'), c = document.querySelector('#blLst'); return !!(a && b && c) && !!(a.compareDocumentPosition(b) & 4) && !!(b.compareDocumentPosition(c) & 4); }")
    check("título, Aclaraciones primero y después Equipos", orden)
    check("sin equipos: elegir Sin datos / No ofrece / Ofrece", p.query_selector("#eBE") is not None)
    p.click("[data-act=blAgr]"); p.wait_for_timeout(200)
    ops = p.eval_on_selector_all(".blmenu [data-act=blAdd]", "l => l.map(e => e.dataset.k)")
    check("lista de 10 equipos", len(ops)==10 and ops[0]=="ampGuitarra" and ops[-1]=="proyector", ops)
    rec = p.evaluate("() => [...document.querySelectorAll('.blmenu .blop, .blmenu .blop *')].filter(e => e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow!=='visible').length")
    over = p.evaluate("() => { const s = document.querySelector('#shin'); return s.scrollWidth - s.clientWidth; }")
    txt = p.inner_text(".blmenu")
    check("textos enteros, sin recortes ni desborde", rec==0 and over<=1 and "Canales de Consola LIBRES (adicionales) para Teclados, Guitarras Acústicas, etc." in txt and "NO INCLUYE FIERROS PARA PLATILLOS" in txt, (rec, over))
    p.screenshot(path="/tmp/pt/020-lista.png", full_page=True)
    p.click(".blmenu [data-k=bateria]"); p.wait_for_timeout(200)
    check("agregado con cantidad 1 y la lista se cierra", p.input_value("[data-blk=bateria] [data-bln]")=="1" and p.is_hidden(".blmenu") and p.query_selector("#eBE") is None)
    p.click("[data-blk=bateria] [data-act=blMas]"); p.click("[data-blk=bateria] [data-act=blMas]")
    check("+ suma (3 toms)", p.input_value("[data-blk=bateria] [data-bln]")=="3" and "Cantidad de TOMS" in p.inner_text("[data-blk=bateria]"))
    p.click("[data-act=blAgr]"); p.click(".blmenu [data-k=pedal]"); p.wait_for_timeout(150)
    check("ítem sin cantidad (Pedal de bombo)", p.query_selector("[data-blk=pedal] [data-bln]") is None)
    p.click("[data-act=blAgr]"); p.click(".blmenu [data-k=ampGuitarra]"); p.wait_for_timeout(150)
    p.fill("[data-blk=ampGuitarra] [data-bld]", "Fender Twin 85 W")
    p.click("[data-act=blAgr]"); p.click(".blmenu [data-k=proyector]"); p.wait_for_timeout(150)
    p.click("[data-blk=proyector] [data-act=blQuitar]"); p.wait_for_timeout(150)
    check("Quitar", p.query_selector("[data-blk=proyector]") is None and p.input_value("[data-blk=ampGuitarra] [data-bld]")=="Fender Twin 85 W")
    orden = p.eval_on_selector_all("#blLst [data-blk]", "l => l.map(e => e.dataset.blk)")
    check("ordenados como la lista", orden==["ampGuitarra","bateria","pedal"], orden)
    p.fill("#eBN", "Consultar por platillos")
    p.screenshot(path="/tmp/pt/020-form.png", full_page=True)
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); L1 = db()["locales/L1"]
    check("guardado por la administración: blP 'a', sin blA", L1.get("blE")=="si" and L1.get("blP")=="a" and "blA" not in L1
          and L1.get("bl")==[{"k":"ampGuitarra","n":1,"d":"Fender Twin 85 W"},{"k":"bateria","n":3,"d":""},{"k":"pedal","n":0,"d":""}], L1)
    t = main()
    check("se ve: 3 toms, aclaración y Cargado por [Admin]", "3 toms" in t and "Consultar por platillos" in t and "Cargado por [Admin]" in t and "[Batería componentes] Pedal de bombo" in t)
    # ---------- 3) Una banda lo cambia ----------
    como("u2")
    p.click("[data-tab=fechas]"); p.wait_for_timeout(300); p.click("[data-segfl=locales]"); p.wait_for_timeout(800)
    p.click("[data-loc=L1]"); p.wait_for_timeout(500)
    check("banda: sin botones de la administración", p.query_selector("[data-act=blRestA]") is None)
    p.click("[data-act=editLocal]"); p.wait_for_timeout(300); p.fill("#eI", "barUno"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); L1 = db()["locales/L1"]
    check("banda edita otro dato: no toca el resguardo", L1.get("ig")=="barUno" and L1.get("blP")=="a" and "blA" not in L1 and not errs, errs[-2:])
    p.click("[data-act=editBL]"); p.wait_for_timeout(300)
    p.click("[data-blk=bateria] [data-act=blMenos]"); p.click("[data-act=blAgr]"); p.click(".blmenu [data-k=mics]"); p.wait_for_timeout(150)
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); L1 = db()["locales/L1"]
    check("banda cambia el backline: blP 'b' y blA = originales", L1.get("blP")=="b" and L1.get("blA",{}).get("bl")==[{"k":"ampGuitarra","n":1,"d":"Fender Twin 85 W"},{"k":"bateria","n":3,"d":""},{"k":"pedal","n":0,"d":""}]
          and L1["blA"].get("blN")=="Consultar por platillos" and any(i["k"]=="mics" for i in L1["bl"]) and not errs, (L1.get("blA"), errs[-2:]))
    check("se ve: Actualizado por una banda", "Actualizado por una banda" in main())
    p.click("[data-act=editBL]"); p.wait_for_timeout(300); p.fill("#eBN", "Otra aclaración"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); L1 = db()["locales/L1"]
    check("segundo cambio de una banda: el resguardo sigue siendo el original", L1["blA"].get("blN")=="Consultar por platillos" and L1.get("blN")=="Otra aclaración" and not errs, errs[-2:])
    # la regla rechaza un blA inventado por una banda
    bad = p.evaluate("""async () => { const F = await import('https://mock.test/firebase-firestore.js'); const db = F.getFirestore ? F.getFirestore() : null;
      const bt = F.writeBatch(db), v = F.doc(F.collection(db, 'locales', 'L1', 'versiones')), cur = JSON.parse(localStorage.getItem('__DB'))['locales/L1'];
      const antes = {nombre:cur.nombre, zona:cur.zona, tipo:cur.tipo, ig:cur.ig, carta:cur.carta, comida:cur.comida, acceso:cur.acceso, bano:cur.bano, bl:cur.bl, blE:cur.blE, blN:cur.blN, barrio:'', dir:''};
      bt.set(v, {antes, por:'u2', cuando:F.serverTimestamp()}); bt.update(F.doc(db, 'locales', 'L1'), {blA:{bl:[], blE:'no', blN:'x'}, blN:'y', blP:'b', por:'u2', ver:v.id, actualizada:F.serverTimestamp()});
      try{ await bt.commit(); return 'pasó'; }catch(e){ return String(e.code); } }""")
    check("regla: una banda no puede cambiar el resguardo", bad=="permission-denied", bad)
    # ---------- 4) El administrador restaura ----------
    como("u1")
    p.click("[data-tab=fechas]"); p.wait_for_timeout(300); p.click("[data-segfl=locales]"); p.wait_for_timeout(800)
    p.click("[data-loc=L1]"); p.wait_for_timeout(500)
    check("admin: Ver originales y Restaurar originales", p.query_selector("[data-act=blVerA]") is not None and p.query_selector("[data-act=blRestA]") is not None)
    p.click("[data-act=blVerA]"); p.wait_for_timeout(300); h = p.inner_text("#shin")
    check("originales en la hoja", "Originales de la Administración" in h and "Consultar por platillos" in h and "Otra aclaración" in h)
    p.click("#shin [data-act=blRestA]"); p.wait_for_timeout(300); h = p.inner_text("#shin")
    check("pide confirmación", "Restaurar originales" in h and p.query_selector("[data-act=advSi]") is not None and db()["locales/L1"].get("blP")=="b")
    p.click("[data-act=advSi]"); p.wait_for_timeout(900); L1 = db()["locales/L1"]
    check("restaurado: originales, blP 'a', sin blA", L1.get("blN")=="Consultar por platillos" and L1.get("blP")=="a" and "blA" not in L1 and not any(i["k"]=="mics" for i in L1["bl"]) and not errs, (L1, errs[-2:]))
    vs = [k for k in db() if k.startswith("locales/L1/versiones/")]
    check("queda copia en el historial", len(vs)>=4, len(vs))
    check("ya no hay botones de restaurar", p.query_selector("[data-act=blRestA]") is None and "Cargado por [Admin]" in main())
    p.click("#hd [data-act=back]"); p.wait_for_timeout(300)
    # ---------- 5) Ítem viejo ----------
    p.click("[data-loc=L2]"); p.wait_for_timeout(400); t = main()
    check("ítem viejo (desde la v0.2.5, del catálogo sin la tilde Local): se ve sin (lista anterior)", "(lista anterior)" not in t and "Consola" in t)
    p.click("[data-act=editBL]"); p.wait_for_timeout(300)
    check("en el formulario: se puede quitar, no agregar", "Ya no se ofrece en el catálogo" in p.inner_text("[data-blk=consola]") and p.query_selector(".blmenu [data-k=consola]") is None)
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(500)
    check("orden viejo sin cambios = No hubo cambios", "No hubo cambios" in toast(), toast())
    # ---------- 6) demo ----------
    p.evaluate("localStorage.setItem('toque_modo','demo')"); p.reload(); p.wait_for_timeout(1200)
    p.click("[data-tab=fechas]"); p.wait_for_timeout(300); p.click("[data-segfl=locales]"); p.wait_for_timeout(300)
    p.click("[data-loc=l1]"); p.wait_for_timeout(300); t = main()
    check("demo: ejemplo con toms, pedal y Cargado por la Administración", "2 toms" in t and "Pedal de bombo" in t and "Cargado por [Admin]" in t)
    p.click("[data-act=editBL]"); p.wait_for_timeout(300); p.click("[data-blk=monitores] [data-act=blQuitar]"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(400)
    check("demo: cambio de una banda → Actualizado por una banda", "Actualizado por una banda" in main())
    check("sin errores", not errs, errs[-3:])
    br.close()
print(f"{sum(res)}/{len(res)} OK")
