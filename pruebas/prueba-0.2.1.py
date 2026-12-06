# Prueba de la v0.2.1 (Etapa C: Invitad@ sin registro) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.2.1.py  (index.html se lee de /home/claude/toque)
# Cubre: 1) botón "Entrar como Invitad@" (texto de la v0.3.5) con su aclaración; método deshabilitado → mensaje. 2) Ingreso anónimo: Busco en
# (en el dispositivo), solo pestañas Buscar y Fechas, círculo "Invitad@". 3) Buscar sin % ni Más filtros; ficha sin afinidad,
# equipo, WhatsApp ni email (sí Instagram y su música) y abajo "Ingresar con tu banda". 4) Fechas, fecha, Calendario y
# Mejores locales en "sólo ver" (sin Publicar, Me postulo, Sumar local, Editar, Contar experiencia ni Reportar).
# 5) No intenta leer nada que las reglas no le dejan ni escribe nada (el mock lo anota en __ANON_NEG). 6) Red de seguridad
# de los clics. 7) Salir borra la cuenta anónima. 8) Una banda registrada sigue viendo % y Me interesa.
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
D = lambda n: (date.today()+timedelta(days=n)).isoformat()
def banda(n, z="CABA", **o):
    d = {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(o); return d
def fecha(org, dia, zona, **o):
    d = {"org":org, "tipo":"busca", "fecha":dia, "hora":"21:00", "zona":zona, "local":"bar", "lugar":"Bar de " + zona, "loc":"",
         "menores":{"t":"ne", "h":22}, "grilla":[{"id":org}], "libres":1, "generos":["Rock"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
LOCAL = lambda n, **o: dict({"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}, **o)
DB = {"bandas/u1":banda("Admin Uno"), "admins/u1":{},
      "bandas/u2":banda("Las Dos", ig="lasdos", mail="las@dos.com", equipoZonas=["CABA"], links=[{"url":"https://youtu.be/abc","titulo":"Tema uno"}]),
      "aportes/u2":{"musicos":[{"rol":"ampBajo","eq":"Ampeg secreto","pot":"300 W","ap":True}], "equipoZonas":["CABA"]},
      "bandas/u3":banda("Rosarinos", "Rosario", generos=["Jazz"]),
      "locales/L1":LOCAL("Bar Uno", blE="si", bl=[{"k":"mics","n":2,"d":""}]),
      "resenas/L1_u2":{"loc":"L1","banda":"u2","n":4,"txt":"Muy bien","f":D(-10),"tl":"bar","actualizada":{"__ts":1}},
      "fechas/fC":fecha("u2", D(5), "CABA", loc="L1"), "fechas/fK":fecha("u1", D(7), "CABA", tipo="cerrada", libres=0, grilla=[{"id":"u1"},{"id":"u2"}])}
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
    p.on("console", lambda m: m.type=="error" and "Failed to load resource" not in m.text and "MIME type" not in m.text and "permission" not in m.text and errs.append("console: "+m.text))
    p.add_init_script("['u1','u2','u3','u4','inv','demo','anon1'].forEach(k=>localStorage.getItem('toque_radar_'+k)||localStorage.setItem('toque_radar_'+k,'{\"on\":false}'));")   # v0.5.0: sin el Radar al iniciar (esta prueba es de antes)
    p.add_init_script("window.__UID=localStorage.getItem('__U')||''; window.__ANON=localStorage.getItem('__ANON')==='1'; window.__ANON_OFF=localStorage.getItem('__OFF')==='1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_u2','[\"CABA\"]'); localStorage.setItem('toque_busco_u1','[\"CABA\"]');")
    p.goto("https://toque.test/"); p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); localStorage.removeItem('toque_viendo'); localStorage.removeItem('toque_busco_inv'); }", DB); p.reload(); p.wait_for_timeout(1500)
    main = lambda: p.inner_text("#main")
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    vis = lambda sel: p.evaluate(f"(()=>{{ const e=document.querySelector('{sel}'); return !!e && !e.hidden && e.offsetParent!==null; }})()")
    # ---------- 1) Pantalla de ingreso ----------
    t = p.inner_text("#loginIn")
    check("ingreso: botón Entrar como Invitad@ y aclaración (textos de la v0.3.5)", "Entrar como Invitad@" in t and "Modo Visita (Limitad@: sólo ver Bandas, su música y “Fechas” Publicadas)" in t, t)
    p.evaluate("localStorage.setItem('__OFF','1')"); p.reload(); p.wait_for_timeout(1200)
    p.click("[data-act=invIn]"); p.wait_for_timeout(500)
    check("método deshabilitado: mensaje claro", "todavía no está habilitado" in p.inner_text("#lErr"), p.inner_text("#lErr"))
    p.evaluate("localStorage.removeItem('__OFF')"); p.reload(); p.wait_for_timeout(1200)
    # ---------- 2) Ingreso ----------
    p.click("[data-act=invIn]"); p.wait_for_timeout(1500)
    check("primera vez: ¿Dónde buscás?", "¿Dónde buscás?" in main())
    p.click("[data-zsel=CABA]"); p.click("[data-act=zListo]"); p.wait_for_timeout(1200)
    check("Busco en guardado en el dispositivo (inv)", p.evaluate("localStorage.getItem('toque_busco_inv')")=='["CABA"]')
    tabs = p.evaluate("[...document.querySelectorAll('#tabbar [data-tab]')].filter(b=>b.offsetParent!==null).map(b=>b.dataset.tab)")
    check("solo pestañas Radar (v0.5.0), Buscar y Fechas", tabs==["radar","fechas","buscar"], tabs)
    check("cabecera: el círculo dice Invitad@", p.get_attribute("#hd [data-act=quien]", "title")=="Invitad@")
    # ---------- 3) Buscar y ficha ----------
    t = main()
    check("Buscar: bandas sin % ni Más filtros, con aviso", "Las Dos" in t and "Admin Uno" in t and "afinidad" not in t and "%" not in t and p.query_selector("[data-sheet=mas]") is None and "Estás de visita" in t, t[:300])
    check("Buscar: ordenadas por nombre", t.index("Admin Uno") < t.index("Las Dos"))
    p.click("[data-det=u2]"); p.wait_for_timeout(800); t = main()
    check("ficha: su música e Instagram", "Tema uno" in t and "@lasdos" in t)
    check("ficha: sin afinidad, equipo, WhatsApp ni email", "Afinidad" not in t and "Equipo que aportan" not in t and "Ampeg" not in t and "las@dos.com" not in t and "Email" not in t and p.query_selector("a[href^='https://wa.me']") is None, t)
    a = p.inner_text("#actin")
    check("abajo: Instagram + Ingresar con tu banda (sin Me interesa)", "Ingresar con tu banda" in a and "Me interesa" not in a and p.query_selector("[data-like]") is None, a)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(300)
    # ---------- 4) Fechas, fecha, Calendario, Mejores locales ----------
    p.click("[data-tab=fechas]"); p.wait_for_timeout(800); t = main()
    check("Fechas: lista sin Publicar ni Mías, con aviso", ("Bar Uno" in t or "Bar de CABA" in t) and p.query_selector("[data-paso=publicar]") is None and p.query_selector("[data-segf=mias]") is None and "Estás de visita" in t, t[:300])
    p.click("[data-fecha=fC]"); p.wait_for_timeout(800); t = main(); a = p.inner_text("#actin")
    check("fecha: aviso sólo ver, sin Me postulo ni Escribir", "estás de visita como Invitad@" in t and p.query_selector("[data-act=postular]") is None and "Sólo ver" in a and "Ingresar con tu banda" in a and p.query_selector("a[href^='https://wa.me']") is None, a)
    check("fecha: sin Crear publicación", p.query_selector("[data-pubf]") is None)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(300)
    p.click("[data-fecha=fK]"); p.wait_for_timeout(500); a = p.inner_text("#actin")
    check("Próximo toque: Compartir + Ingresar", "Compartir" in a and "Ingresar con tu banda" in a, a)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(300)
    p.click("[data-segfl=cal]"); p.wait_for_timeout(500); t = main()
    check("Calendario: leyenda Publicada (sólo ver)", "Publicada (sólo ver)" in t and "Podés postularte" not in t and "Te postulaste" not in t, t[-300:])
    p.click(f"[data-cdia='{D(5)}']"); p.wait_for_timeout(300)
    check("Calendario: el día muestra la fecha", "Bar Uno" in main())
    p.click("[data-segfl=locales]"); p.wait_for_timeout(800); t = main()
    check("Mejores locales: sin Sumar un local", "Bar Uno" in t and p.query_selector("[data-act=nuevoLocal]") is None, t[:300])
    p.click("[data-loc=L1]"); p.wait_for_timeout(800); t = main(); a = p.inner_text("#actin")
    check("local: experiencias y backline, sin Editar ni Contar ni Reportar", "Muy bien" in t and "Micr" in t and all(p.query_selector(f"[data-act={x}]") is None for x in ["editLocal","histLocal","editBL","exp","reportar"]) and "Ingresar con tu banda" in a, a)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(300)
    # ---------- 5) Lecturas y escrituras ----------
    neg = p.evaluate("window.__ANON_NEG||[]"); wr = p.evaluate("window.__WRITES||[]")
    check("no pide nada que las reglas no dejan ni escribe", not neg and not wr, (neg, wr))
    # ---------- 6) Red de seguridad ----------
    p.evaluate("(()=>{ const b=document.createElement('button'); b.dataset.like='u2'; b.id='trampa'; document.querySelector('#main').appendChild(b); })()")
    p.click("#trampa"); p.wait_for_timeout(300)
    check("clic en Me interesa (forzado): avisa y no escribe", "Estás de visita" in toast() and not p.evaluate("window.__WRITES||[]"), toast())
    p.evaluate("(()=>{ const b=document.createElement('button'); b.dataset.tab='banda'; b.id='trampa2'; document.querySelector('#main').appendChild(b); })()")
    p.click("#trampa2"); p.wait_for_timeout(300)
    check("pestaña Mi banda (forzada): no entra", "Mi banda" not in p.inner_text("#main h1") if p.query_selector("#main h1") else True)
    # ---------- recarga: sigue como invitad@ ----------
    p.evaluate("localStorage.setItem('__ANON','1'); localStorage.setItem('__U','anon1')"); p.reload(); p.wait_for_timeout(1800)
    check("al recargar sigue como Invitad@ (en Buscar, con CABA)", p.get_attribute("#hd [data-act=quien]", "title")=="Invitad@" and "Las Dos" in main())
    # ---------- 7) Menú y Salir ----------
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(300); h = p.inner_text("#shin")
    check("menú Invitad@: Ingresar, Privacidad, Demo y Salir", all(x in h for x in ["Invitad@","Ingresar o crear la cuenta de tu banda","Política de privacidad","Probar demo","Salir"]), h)
    p.click("#shin [data-act=privacidad]"); p.wait_for_timeout(300)
    check("privacidad p2 menciona Invitad@", "Versión p2" in p.inner_text("#shin") and "Invitad@" in p.inner_text("#shin"))
    p.click("#shin [data-act=cerrar]"); p.wait_for_timeout(200)
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(300)
    with p.expect_navigation(): p.click("#shin >> text=Salir")
    p.wait_for_timeout(300)
    check("Salir borra la cuenta anónima", p.evaluate("localStorage.getItem('__DELETED')")=="anon1")
    # ---------- 8) Banda registrada: sin cambios ----------
    p.evaluate("localStorage.removeItem('__ANON'); localStorage.setItem('__U','u1')"); p.reload(); p.wait_for_timeout(1800)
    p.click("[data-tab=buscar]"); p.wait_for_timeout(800); t = main()
    tabs = p.evaluate("[...document.querySelectorAll('#tabbar [data-tab]')].filter(b=>b.offsetParent!==null).length")
    check("registrada: 6 pestañas (v0.5.0: + Radar) y % de afinidad", tabs==6 and "afinidad" in t and "Estás de visita" not in t, tabs)
    p.click("[data-det=u2]"); p.wait_for_timeout(800)
    check("registrada: Me interesa, equipo y WhatsApp", p.query_selector("[data-like=u2]") is not None and "Ampeg" in main() and p.query_selector("a[href^='https://wa.me']") is not None)
    br.close()
print("errores:", errs[:5])
print("RESULTADO:", sum(res), "/", len(res), "· errores de página:", len(errs))
