# Prueba de la v0.2.4 con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.2.4.py  (index.html se lee de /home/claude/toque)
# Cubre: 1) "Última actualización: <banda> · <fecha>" en BACKLINE/Técnica del local y en Administración → Locales (blU / blT:
# solo cambian si cambia el backline; los de un administrador = [Admin]; el mock aplica las reglas); 2) "Cargado por [Admin]";
# 3) la Puntuación del local no se solapa con "N experiencias como…"; 4) Tu cuenta con la miniatura circular de la Principal
# (a la derecha, sin tocar "Invitar bandas a TOQUE"); 5) Mi banda → Equipo: Agregar equipo, Marca / modelo, Potencia, Agregar,
# Zonas y Listo, en ese orden.
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
FOTO = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
def banda(n, z="CABA", **o):
    d = {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(o); return d
LOCAL = lambda n, **o: dict({"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}, **o)
RES = lambda l, b, n: {"loc":l, "banda":b, "n":n, "txt":"Muy bien", "f":"2026-11-20", "tl":"bar", "actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Admin Uno", fotoP="f1"), "bandas/u1/fotos/f1":{"d":FOTO, "w":1, "h":1, "subida":{"__ts":1}}, "admins/u1":{},
      "bandas/u2":banda("Las Dos"), "equipos/u1":{"musicos":[], "equipoZonas":["CABA"], "actualizada":{"__ts":1}},
      "locales/L1":LOCAL("Bar Uno"), "resenas/L1_u2":RES("L1", "u2", 4), "resenas/L1_u1":RES("L1", "u1", 5)}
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
    p.add_init_script("window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '[\"CABA\"]');")
    p.goto("https://toque.test/"); p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); localStorage.removeItem('toque_viendo'); }", DB); p.reload(); p.wait_for_timeout(1500)
    main = lambda: p.inner_text("#main")
    db = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    def como(u): p.evaluate(f"localStorage.setItem('__U','{u}')"); p.reload(); p.wait_for_timeout(1500)
    def alLocal():
        p.click("[data-tab=fechas]"); p.wait_for_timeout(300); p.click("[data-segfl=locales]"); p.wait_for_timeout(800)
        p.click("[data-loc=L1]"); p.wait_for_timeout(500)
    check("sin aviso de reglas desactualizadas", "reglas" not in p.inner_text("body").lower() or "desactualizadas" not in p.inner_text("body").lower())
    # ---------- 1 y 2) Última actualización y [Admin] ----------
    alLocal()
    check("local sin backline: sin línea de Última actualización", "Última actualización" not in main())
    # 3) Puntuación sin solaparse
    g = p.evaluate("""() => { const m = [...document.querySelectorAll('#main .match')].find(x => /experiencia/.test(x.textContent)); const a = m.children[0].getBoundingClientRect(), b = m.children[1].getBoundingClientRect();
        return {numDer: a.right, txtIzq: b.left, ancho: a.width, scroll: m.children[0].scrollWidth, cw: m.children[0].clientWidth}; }""")
    check("Puntuación: el número no se mete en el texto", g["numDer"] <= g["txtIzq"] and g["scroll"] <= g["cw"] + 1, g)
    p.screenshot(path="/tmp/pt/024-puntuacion.png")
    p.click("[data-act=editBL]"); p.wait_for_timeout(400); p.fill("#eBN", "Traer pedales")
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); L1 = db()["locales/L1"]
    check("admin carga el backline: blU u1 y blT", L1.get("blU")=="u1" and isinstance(L1.get("blT"), dict) and L1.get("blP")=="a" and not errs, (L1, errs[-2:]))
    t = main()
    check("se ve Cargado por [Admin] y Última actualización: [Admin] · fecha", "Cargado por [Admin]" in t and "Cargado por la Administración" not in t and "Última actualización: [Admin] · " in t, t[t.find("BACKLINE"):][:400])
    # otro dato (no el backline) no cambia blU / blT
    t0 = L1["blT"]; p.click("[data-act=editLocal]"); p.wait_for_timeout(300); p.fill("#eI", "barUno"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); L1 = db()["locales/L1"]
    check("editar otro dato no toca blU / blT", L1.get("ig")=="barUno" and L1.get("blT")==t0 and L1.get("blU")=="u1" and not errs, errs[-2:])
    # una banda lo cambia
    como("u2"); alLocal()
    p.click("[data-act=editBL]"); p.wait_for_timeout(300); p.fill("#eBN", "Traer pedales y platillos"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); L1 = db()["locales/L1"]
    check("banda cambia el backline: blU u2, blT nuevo", L1.get("blU")=="u2" and L1.get("blT")!=t0 and L1.get("blP")=="b" and not errs, (L1, errs[-2:]))
    check("se ve Última actualización: Las Dos · fecha", "Última actualización: Las Dos · " in main())
    p.screenshot(path="/tmp/pt/024-backline.png", full_page=True)
    # la regla rechaza un blU ajeno
    bad = p.evaluate("""async () => { const F = await import('https://mock.test/firebase-firestore.js'); const db = F.getFirestore ? F.getFirestore() : null;
      const bt = F.writeBatch(db), v = F.doc(F.collection(db, 'locales', 'L1', 'versiones')), cur = JSON.parse(localStorage.getItem('__DB'))['locales/L1'];
      const antes = {nombre:cur.nombre, zona:cur.zona, tipo:cur.tipo, ig:cur.ig, carta:cur.carta, comida:cur.comida, acceso:cur.acceso, bano:cur.bano, bl:cur.bl, blE:cur.blE, blN:cur.blN, barrio:'', dir:''};
      bt.set(v, {antes, por:'u2', cuando:F.serverTimestamp()}); bt.update(F.doc(db, 'locales', 'L1'), {blN:'zz', blU:'u1', blT:F.serverTimestamp(), por:'u2', ver:v.id, actualizada:F.serverTimestamp()});
      try{ await bt.commit(); return 'pasó'; }catch(e){ return String(e.code); } }""")
    check("regla: una banda no puede poner a otra en blU", bad=="permission-denied", bad)
    # Administración → Locales
    como("u1")
    p.click("[data-act=quien]"); p.wait_for_timeout(400)
    # 4) Tu cuenta: miniatura circular
    p.wait_for_timeout(500)
    g = p.evaluate("""() => { const f = document.querySelector('#shin .cuFoto'), r = x => x.getBoundingClientRect(); if(!f) return null;
        const h = r(document.querySelector('#shin .cuHead h3')), e = r(document.querySelector('#shin .cuHead .note')), o = r(document.querySelector('#shin [data-act=invitar]')), c = r(f);
        return {w: c.width, h: c.height, alto2: e.bottom - h.top, izq: c.left, txtDer: Math.max(h.right, e.right), abajo: c.bottom, inv: o.top, img: !!f.querySelector('img'), rad: getComputedStyle(f).borderRadius}; }""")
    check("Tu cuenta: miniatura con la foto, circular", g and g["img"] and g["rad"]=="50%" and abs(g["w"]-g["h"])<1, g)
    check("Tu cuenta: a la derecha de las 2 líneas", g and g["izq"] >= g["txtDer"], g)
    check("Tu cuenta: tamaño cerca (o un poco más) del alto de las 2 líneas", g and g["alto2"] - 2 <= g["h"] <= g["alto2"] + 12, g)
    check("Tu cuenta: no toca Invitar bandas a TOQUE", g and g["abajo"] < g["inv"], g)
    p.screenshot(path="/tmp/pt/024-cuenta.png")
    p.click("#shin [data-act=irAdmin]"); p.wait_for_timeout(1200)
    t = p.inner_text("#admLl")
    check("Administración → Locales: Última actualización (BACKLINE): Las Dos · fecha", "Última actualización (BACKLINE): Las Dos · " in t, t[:300])
    # 5) Mi banda → Equipo
    p.reload(); p.wait_for_timeout(1500); p.evaluate("() => document.querySelector('[data-tab=banda]').click()"); p.wait_for_timeout(500)
    p.click("[data-paso=equipo]"); p.wait_for_timeout(500)
    orden = p.evaluate("""() => { const y = el => el ? el.getBoundingClientRect().top + scrollY : null;
        const lab = t => [...document.querySelectorAll('#main label.f')].find(l => l.textContent.startsWith(t));
        return {agregarEq: y(lab('Agregar equipo')), marca: y(lab('Marca')), btnAgregar: y(document.querySelector('[data-act=addEq]')), zonas: y(lab('Zonas')), listo: y(document.querySelector('#main [data-act=back]'))}; }""")
    vals = [orden[k] for k in ("agregarEq","marca","btnAgregar","zonas","listo")]
    check("Equipo: Agregar equipo → Marca → [Agregar] → Zonas → [Listo]", None not in vals and vals == sorted(vals), orden)
    p.fill("#eE", "Fender"); p.click("[data-act=addEq]"); p.wait_for_timeout(500)
    check("Equipo: se agrega y el orden sigue", "Fender" in main() and p.query_selector("[data-act=addEq]") is not None)
    p.screenshot(path="/tmp/pt/024-equipo.png", full_page=True)
    ctx.close(); br.close()
check("sin errores de página", not errs, errs[:3])
print(f"\n{sum(res)}/{len(res)} OK")
