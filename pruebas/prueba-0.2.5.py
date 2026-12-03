# Prueba de la v0.2.5 (catálogo único de equipos) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.2.5.py  (index.html se lee de /home/claude/toque)
# Cubre: 1) sin config/general.cat, el catálogo sale de fábrica con la tilde Banda según la lista de Equipo guardada (ítem
# propio "teclado" sumado; "consola" quitada); 2) Administración → Configuraciones → Catálogo de equipos: validaciones,
# ocultar, sacar la tilde Banda, agregar con cantidad y unidad, ordenar y guardar (cat + equipos de Banda); 3) Mi banda →
# Equipo, "Necesito que aporten", BACKLINE/Técnica (Agregar equipos) y "Equipo en el lugar" usan el catálogo; lo cargado con
# un ítem oculto se conserva; 4) otra banda toma el catálogo; 5) Valores de fábrica; 6) demo con el catálogo de fábrica.
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
def banda(n, z="CABA", **o):
    d = {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(o); return d
LOCAL = lambda n, **o: dict({"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}, **o)
EQS = [{"k":"ampGuitarra","t":"Amplificador de guitarra"},{"k":"ampBajo","t":"Amplificador de bajo"},{"k":"bateria","t":"Batería: cuerpos y fierros"},
       {"k":"platillos","t":"Batería: soportes de platillos"},{"k":"monitores","t":"Monitores"},{"k":"teclado","t":"Teclado"}]
CFG = {"ticket":{"paso":100,"min":0,"max":90000,"avMin":"a {min}","avMax":"b {max}"}, "equipos":EQS, "eqNota":"Nota de la lista.", "por":"u1", "cuando":{"__ts":1}}
DB = {"bandas/u1":banda("Admin Uno"), "admins/u1":{}, "bandas/u2":banda("Las Dos"),
      "equipos/u1":{"musicos":[{"rol":"monitores","eq":"Yamaha","pot":"","ap":True}], "equipoZonas":["CABA"], "actualizada":{"__ts":1}},
      "config/general":CFG,
      "locales/L1":LOCAL("Bar Uno", bl=[{"k":"monitores","n":2,"d":""},{"k":"mics","n":3,"d":""}], blE="si", blN="", blP="b")}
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
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent || ''")
    def como(u): p.evaluate(f"localStorage.setItem('__U','{u}')"); p.reload(); p.wait_for_timeout(1500)
    def equipo():
        p.evaluate("() => document.querySelector('[data-tab=banda]').click()"); p.wait_for_timeout(400); p.click("[data-paso=equipo]"); p.wait_for_timeout(400)
    def alLocal():
        p.click("[data-tab=fechas]"); p.wait_for_timeout(300); p.click("[data-segfl=locales]"); p.wait_for_timeout(800)
        p.click("[data-loc=L1]"); p.wait_for_timeout(500)
    def admin():
        p.reload(); p.wait_for_timeout(1500); p.click("[data-act=quien]"); p.wait_for_timeout(400); p.click("#shin [data-act=irAdmin]"); p.wait_for_timeout(1200)
    check("sin aviso de reglas desactualizadas", "desactualizadas" not in p.inner_text("body"))
    # ---------- 1) catálogo armado desde la lista de antes ----------
    equipo(); o = p.inner_text("#eR")
    check("Equipo: ofrece el ítem propio (Teclado) y no Consola (quitada antes)", "Teclado" in o and "Consola" not in o and "Pedal de bombo" not in o, o)
    check("Equipo: nombres del catálogo", "Amplificador de Guitarra" in o and "[Batería componentes] Cuerpos" in o and "Monitores de piso" in o, o)
    check("Equipo: lo cargado sigue (Monitores de piso — Yamaha)", "Monitores de piso — Yamaha" in main() and "Ya no" not in main())
    check("Equipo: aclaración general", "Nota de la lista." in main())
    # ---------- 2) Administración → Catálogo de equipos ----------
    admin(); t = main()
    check("Configuraciones: Catálogo de equipos (12 ítems, Banda 6, Local 10)", "Catálogo de equipos" in t and "12 ítems · Banda: 6 · Local: 10" in t and "Lista de Equipo" not in t, t[t.find("Catálogo"):][:120])
    p.click("[data-act=hojaCfgE]"); p.wait_for_timeout(400)
    nom = lambda: p.eval_on_selector_all("#cfgEL [data-k=n]", "l => l.map(e => e.value)")
    ks = p.eval_on_selector_all("#cfgEL [data-ek]", "l => l.map(e => e.dataset.ek)")
    check("hoja: 12 ítems en orden de fábrica + Teclado al final", ks[:3]==["ampGuitarra","ampBajo","bateria"] and ks[-1]=="teclado" and len(ks)==12, ks)
    i = lambda k: ks.index(k)
    check("hoja: tildes (Consola sin Banda y oculta; Pedal solo Local; Teclado solo Banda)",
          not p.is_checked(f"#cfgEL [data-ce='{i('consola')}'][data-k=b]") and "Mostrar" in p.inner_text(f"#cfgEL [data-ek=consola]") and p.is_checked(f"#cfgEL [data-ce='{i('pedal')}'][data-k=l]") and not p.is_checked(f"#cfgEL [data-ce='{i('pedal')}'][data-k=b]")
          and p.is_checked(f"#cfgEL [data-ce='{i('teclado')}'][data-k=b]") and not p.is_checked(f"#cfgEL [data-ce='{i('teclado')}'][data-k=l]"))
    check("hoja: guardados sin ✕ (se ocultan) y uso del local", p.query_selector("#cfgEL [data-act=cfgDelE]") is None and "En uso: 1 local" in p.inner_text("#cfgEL"))
    p.screenshot(path="/tmp/pt/025-hoja.png", full_page=True)
    # validación: Teclado visible sin tildes
    p.uncheck(f"#cfgEL [data-ce='{i('teclado')}'][data-k=b]"); p.wait_for_timeout(100)
    check("sin tildes: se marca Sin tildar", "Sin tildar" in p.inner_text("#cfgEL [data-ek=teclado]"))
    p.click("[data-act=guardarCfgE]"); p.wait_for_timeout(200)
    check("valida: ítem visible sin Banda ni Local", "Teclado" in toast() and "tilde" in toast(), toast())
    p.check(f"#cfgEL [data-ce='{i('teclado')}'][data-k=b]"); p.wait_for_timeout(100)
    # ocultar Monitores de piso, sacar Banda a Amplificador de Bajo
    p.click(f"#cfgEL [data-act=cfgOcE][data-i='{i('monitores')}']"); p.wait_for_timeout(100)
    p.uncheck(f"#cfgEL [data-ce='{i('ampBajo')}'][data-k=b]"); p.wait_for_timeout(100)
    # agregar Sampler con cantidad y unidad, y subirlo una posición
    p.click("[data-act=cfgAddE]"); p.wait_for_timeout(100); n = len(nom()) - 1
    p.fill(f"#cfgEL [data-ce='{n}'][data-k=n]", "Sampler"); p.fill(f"#cfgEL [data-ce='{n}'][data-k=a]", "Con sus cables")
    p.check(f"#cfgEL [data-ce='{n}'][data-k=cu]"); p.wait_for_timeout(150)
    check("Lleva cantidad muestra el rótulo (Cantidad) y la unidad", p.input_value(f"#cfgEL [data-ce='{n}'][data-k=c]")=="Cantidad" and p.query_selector(f"#cfgEL [data-ce='{n}'][data-k=u0]") is not None)
    p.eval_on_selector(f"#cfgEL [data-ek='{p.eval_on_selector_all('#cfgEL [data-ek]', 'l => l[l.length-1].dataset.ek')}']", "e => e.scrollIntoView()"); p.screenshot(path="/tmp/pt/025-cantidad.png")
    p.fill(f"#cfgEL [data-ce='{n}'][data-k=u0]", "unidad"); p.fill(f"#cfgEL [data-ce='{n}'][data-k=u1]", "unidades")
    p.click(f"#cfgEL [data-act=cfgUpE][data-i='{n}']"); p.wait_for_timeout(100)
    # nombre repetido
    p.click("[data-act=cfgAddE]"); p.wait_for_timeout(100); m = len(nom()) - 1; p.fill(f"#cfgEL [data-ce='{m}'][data-k=n]", "sampler")
    p.click("[data-act=guardarCfgE]"); p.wait_for_timeout(200)
    check("valida: nombre repetido", "mismo nombre" in toast(), toast())
    p.click(f"#cfgEL [data-act=cfgDelE][data-i='{m}']"); p.wait_for_timeout(100)
    p.fill("#cEN", "Aclaración nueva.")
    p.screenshot(path="/tmp/pt/025-hoja2.png", full_page=True)
    p.click("[data-act=guardarCfgE]"); p.wait_for_timeout(800)
    c = db()["config/general"]; cat = {x["k"]:x for x in c.get("cat", [])}; orden = [x["k"] for x in c.get("cat", [])]
    sam = [x for x in c.get("cat", []) if x["n"]=="Sampler"]
    check("guardado: cat con 13 ítems y Sampler (Banda, Local, cantidad, unidad, aclaración) antes de Teclado",
          len(orden)==13 and sam and sam[0].get("b") and sam[0].get("l") and sam[0].get("c")=="Cantidad" and sam[0].get("u")==["unidad","unidades"] and sam[0].get("a")=="Con sus cables"
          and orden.index(sam[0]["k"]) == orden.index("teclado") - 1 and not errs, (orden, sam, errs[-2:]))
    check("guardado: Monitores y Consola ocultos; Bajo sin Banda", cat["monitores"].get("oc") and cat["consola"].get("oc") and not cat["ampBajo"].get("b") and cat["ampBajo"].get("l"))
    eks = [x["k"] for x in c["equipos"]]
    check("guardado: equipos (para versiones anteriores) = Banda visibles", "monitores" not in eks and "ampBajo" not in eks and "teclado" in eks and sam[0]["k"] in eks and c["eqNota"]=="Aclaración nueva.", eks)
    check("resumen: 13 ítems · Banda 5 · Local 10 · 2 ocultos", "13 ítems · Banda: 5 · Local: 10 · 2 ocultos" in main(), main()[main().find("Catálogo"):][:100].replace("\n"," | "))
    # ---------- 3) lo usan Equipo, Buscar, BACKLINE y la fecha ----------
    equipo(); o = p.inner_text("#eR"); t = main()
    check("Equipo: sin Bajo ni Monitores, con Sampler", "Sampler" in o and "Amplificador de Bajo" not in o and "Monitores" not in o, o)
    check("Equipo: Monitores de piso cargado se conserva (Ya no se ofrece: se conserva)", "Monitores de piso — Yamaha" in t and "Ya no se ofrece en la lista: se conserva" in t and "quitalo" not in t)
    check("Equipo: aclaración nueva", "Aclaración nueva." in t)
    p.reload(); p.wait_for_timeout(1500); p.evaluate("() => document.querySelector('[data-tab=buscar]').click()"); p.wait_for_timeout(400)
    p.evaluate("() => { const b = [...document.querySelectorAll('#main button')].find(x => /Más filtros/.test(x.textContent)); b && b.click(); }"); p.wait_for_timeout(300)
    qe = p.eval_on_selector_all("[data-qe]", "l => l.map(e => e.dataset.qe)")
    check("Necesito que aporten: Banda visibles", "teclado" in qe and "ampBajo" not in qe and "monitores" not in qe and "pedal" not in qe, qe)
    p.keyboard.press("Escape"); p.reload(); p.wait_for_timeout(1500)
    alLocal(); t = main()
    check("local: backline con Monitores de piso (oculto, se conserva) y Micrófonos", "Monitores de piso" in t and "Micrófonos (Voces)" in t and "lista anterior" not in t, t[t.find("BACKLINE"):][:300])
    p.click("[data-act=editBL]"); p.wait_for_timeout(400)
    check("form: Monitores dice Ya no se ofrece en el catálogo", "Ya no se ofrece en el catálogo" in p.inner_text("#blLst"))
    p.click("[data-act=blAgr]"); p.wait_for_timeout(200)
    ops = p.eval_on_selector_all(".blmenu [data-act=blAdd]", "l => l.map(e => e.dataset.k)")
    check("Agregar equipos: Local visibles (con Sampler y Bajo; sin Teclado, Consola ni Monitores)", sam[0]["k"] in ops and "ampBajo" in ops and "teclado" not in ops and "consola" not in ops and "monitores" not in ops, ops)
    p.click(f".blmenu [data-k={sam[0]['k']}]"); p.wait_for_timeout(150)
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800); L1 = db()["locales/L1"]
    check("backline guardado con Sampler (cantidad 1)", any(i["k"]==sam[0]["k"] and i["n"]==1 for i in L1["bl"]) and any(i["k"]=="monitores" for i in L1["bl"]) and not errs, (L1["bl"], errs[-2:]))
    check("local: Sampler con 1 unidad", "1 unidad" in main(), main()[main().find("BACKLINE"):][:400])
    p.reload(); p.wait_for_timeout(1500); p.evaluate("() => document.querySelector('[data-tab=fechas]').click()"); p.wait_for_timeout(400); p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
    fe = p.eval_on_selector_all("[data-fe]", "l => l.map(e => e.dataset.fe)")
    check("Equipo en el lugar: Local visibles (Pedal, Proyector, Sampler; sin Teclado ni Consola)", "pedal" in fe and "proyector" in fe and sam[0]["k"] in fe and "teclado" not in fe and "consola" not in fe and "monitores" not in fe, fe)
    p.select_option("#nLoc", "L1"); p.wait_for_timeout(300)
    on = p.evaluate("[...document.querySelectorAll('[data-fe].on')].map(x=>x.dataset.fe)")
    check("al elegir el local, marca según el backline (los ofrecidos)", sam[0]["k"] in on and "mics" in on, on)
    p.screenshot(path="/tmp/pt/025-fecha.png", full_page=True)
    # ---------- 4) otra banda ----------
    como("u2"); equipo(); o = p.inner_text("#eR")
    check("u2: Equipo con el catálogo guardado", "Sampler" in o and "Amplificador de Bajo" not in o and "Teclado" in o, o)
    # regla: un catálogo de más de 40 se rechaza; no admin no guarda
    r = p.evaluate("""async () => { const F = await import("https://mock.test/firebase-firestore.js"), FB = {db:{}}; try{ await F.setDoc(F.doc(FB.db, "config", "general"), {ticket:{paso:1,min:0,max:5,avMin:"a",avMax:"b"}, equipos:[{k:"x",t:"x"}], eqNota:"", cat:[{k:"x",n:"x",b:true}], por:"u2", cuando:F.serverTimestamp()}); return "ok"; }catch(e){ return e.code; } }""")
    check("u2 (no admin) no guarda el catálogo", r=="permission-denied", r)
    como("u1")
    r = p.evaluate("""async () => { const F = await import("https://mock.test/firebase-firestore.js"), FB = {db:{}}; const cat = Array.from({length:41}, (_, i) => ({k:"x"+i, n:"x"+i, b:true}));
      try{ await F.setDoc(F.doc(FB.db, "config", "general"), {ticket:{paso:1,min:0,max:5,avMin:"a",avMax:"b"}, equipos:[{k:"x0",t:"x0"}], eqNota:"", cat, por:"u1", cuando:F.serverTimestamp()}); return "ok"; }catch(e){ return e.code; } }""")
    check("regla (simulada): más de 40 ítems se rechaza", r=="permission-denied", r)
    # ---------- 5) Valores de fábrica (los propios quedan ocultos) ----------
    admin(); p.click("[data-act=hojaCfgE]"); p.wait_for_timeout(300); p.click("[data-act=cfgFabE]"); p.wait_for_timeout(300)
    ks = p.eval_on_selector_all("#cfgEL [data-ek]", "l => l.map(e => [e.dataset.ek, /Mostrar/.test(e.textContent), !!e.querySelector('[data-k=b]').checked])"); d = {k:(oc,b) for k,oc,b in ks}
    check("fábrica: 11 de fábrica visibles + Teclado y Sampler ocultos; Consola de Banda", len(ks)==13 and d["teclado"][0] and d[sam[0]["k"]][0] and not d["consola"][0] and d["consola"][1] and not d["monitores"][0], ks)
    p.click("[data-act=cerrar]"); p.wait_for_timeout(200)
    # ---------- 6) demo ----------
    pd = ctx.new_page(); pd.on("pageerror", lambda e: errs.append(str(e)))
    pd.add_init_script("window.__UID=null; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_busco_demo', JSON.stringify(['CABA']));")
    pd.goto("https://toque.test/"); pd.evaluate("localStorage.setItem('toque_modo','demo')"); pd.reload(); pd.wait_for_timeout(900)
    if not pd.query_selector("[data-paso=equipo]"): pd.evaluate("() => { const b = document.querySelector('[data-tab=banda]'); b && b.click(); }"); pd.wait_for_timeout(300)
    if pd.query_selector("[data-paso=equipo]"):
        pd.click("[data-paso=equipo]"); pd.wait_for_timeout(300); o = pd.inner_text("#eR")
        check("demo: catálogo de fábrica para Banda (con Consola, sin Pedal)", "Consola" in o and "Amplificador de Bajo" in o and "Pedal" not in o, o)
    else: print("    (demo: no se encontró Mi banda → Equipo)", pd.inner_text("body")[:200])
    ctx.close(); br.close()
check("sin errores de página", not errs, errs[:3])
print(f"\n{sum(res)}/{len(res)} OK")
