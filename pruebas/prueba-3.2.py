# Prueba de la etapa 3.2 (v0.0.13) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-3.2.py  (index.html se lee de /home/claude/toque)
# Cubre: aviso de reglas viejas (reglasVer) y "Acepto" de la privacidad con una banda vieja (campos que las reglas ya no
# aceptan y sin "creada"); Administración → Configuraciones (tickets y lista de Equipo); que otra banda tome la configuración;
# avisos de ticket fuera de rango; que una banda no administradora no pueda guardar la configuración.
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
VIEJA = {"nombre":"Los Uno", "generos":["Rock"], "zona":"CABA", "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "musicos":[{"rol":"Guitarra","eq":"Marshall"}], "actualizada":{"__ts":1}}
DB = {"bandas/u1":VIEJA, "bandas/u2":banda("Las Dos"), "admins/u1":{"nombre":"Lucho"}, "equipos/u2":{"musicos":[{"rol":"monitores","eq":"Yamaha","pot":"","ap":False}],"equipoZonas":[]}}
errs = []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def page_for(ctx, uid, viejas=False):
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(uid)+": "+str(e)))
    p.on("console", lambda m: m.type=="error" and "permission" not in m.text and "ERR_FAILED" not in m.text and errs.append(str(uid)+" console: "+m.text))
    p.add_init_script(f"window.__UID={json.dumps(uid)}; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS={'true' if viejas else 'false'};")
    p.add_init_script("""(()=>{ try{ const k = 'toque_busco_' + (window.__UID || 'demo'); if(!localStorage.getItem(k)) localStorage.setItem(k, JSON.stringify(['CABA','Buenos Aires','La Plata','Rosario','Funes'])); }catch(e){} })();""")   # v0.0.14: "Busco en" ya elegido
    return p
dbq = lambda p: json.loads(p.evaluate("localStorage.__DB"))
res = []
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
toasts = lambda p: p.inner_text("#toast")
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860})
    ctx.route("**/*", route)
    # 1) Reglas viejas publicadas: aviso y Acepto rechazado con un mensaje claro
    p = page_for(ctx, "u1", viejas=True); p.goto("https://toque.test/")
    p.evaluate("db => { localStorage.clear(); localStorage.setItem('__DB', JSON.stringify(db)); }", DB)
    p.reload(); p.wait_for_timeout(1500)
    t = p.inner_text("main")
    check("aviso de reglas desactualizadas en Mi banda (admin)", "Reglas de Firebase desactualizadas" in t and "Publicar" in t, t[:300].replace("\n"," | "))
    check("aviso de privacidad con Acepto", p.query_selector("[data-act=aceptoPriv]") is not None)
    p.screenshot(path="/tmp/pt/32-1-reglas-viejas.png", full_page=True)
    p.click("[data-act=aceptoPriv]"); p.wait_for_timeout(500)
    check("Acepto con reglas viejas: mensaje que pide publicar las reglas", "pegá el firestore.rules" in toasts(p), toasts(p))
    check("la banda no cambió", "acepto" not in dbq(p)["bandas/u1"])
    # 2) Se publican las reglas: Revisar → sin aviso; Acepto limpia campos viejos y completa "creada"
    p.evaluate("window.__REGLAS_VIEJAS = false"); p.click("[data-act=chkReglas]"); p.wait_for_timeout(500)
    check("Revisar: el aviso desaparece", "desactualizadas" not in p.inner_text("main"))
    p.click("[data-act=aceptoPriv]"); p.wait_for_timeout(600)
    b = dbq(p)["bandas/u1"]
    check("Acepto: acepto=p1, sin 'musicos' y con 'creada'", b.get("acepto")=="p1" and "musicos" not in b and b.get("creada"), b)
    check("Acepto: el aviso de privacidad ya no está", p.query_selector("[data-act=aceptoPriv]") is None)
    # 3) Administración → Configuraciones: tickets
    p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
    t = p.inner_text("main")
    check("Configuraciones con valores de fábrica", "Configuraciones" in t and "De a $100" in t and "Hoy rigen los valores de fábrica" in t, t[:500].replace("\n"," | "))
    p.click("[data-act=hojaCfgT]"); p.wait_for_timeout(300)
    p.fill("#cMa", "100"); p.fill("#cMi", "500"); p.click("[data-act=guardarCfgT]"); p.wait_for_timeout(200)
    check("valida tope > mínimo", "mayor que el mínimo" in toasts(p) and "config/general" not in dbq(p))
    p.fill("#cP", "500"); p.fill("#cMi", "1000"); p.fill("#cMa", "20000")
    p.fill("#cAMa", "Tope de la casa: {max}."); p.screenshot(path="/tmp/pt/32-2-tickets.png")
    p.click("[data-act=guardarCfgT]"); p.wait_for_timeout(600)
    c = dbq(p).get("config/general", {})
    check("config guardada (tickets)", c.get("ticket", {}).get("paso")==500 and c["ticket"]["min"]==1000 and c["ticket"]["max"]==20000 and c["ticket"]["avMax"]=="Tope de la casa: {max}." and c.get("por")=="u1" and len(c.get("equipos", []))==6, c)
    check("resumen actualizado", "De a $500" in p.inner_text("main") and "$20.000" in p.inner_text("main"))
    # 4) Lista de Equipo: renombrar, quitar y agregar
    p.click("[data-act=hojaCfgE]"); p.wait_for_timeout(300)
    # (desde la v0.2.5: Catálogo de equipos; "quitar" de Banda = sacar la tilde Banda)
    p.fill("#cfgEL [data-ce='0'][data-k=n]", "Ampli de guitarra"); p.uncheck("#cfgEL [data-ce='1'][data-k=b]"); p.wait_for_timeout(100)
    p.click("[data-act=cfgAddE]"); p.wait_for_timeout(100)
    n = len(p.query_selector_all("#cfgEL [data-k=n]")); p.fill(f"#cfgEL [data-ce='{n-1}'][data-k=n]", "Teclado / sintetizador")
    p.fill("#cEN", "Aclaración nueva.")
    p.screenshot(path="/tmp/pt/32-3-equipo.png")
    p.click("[data-act=guardarCfgE]"); p.wait_for_timeout(600)
    c = dbq(p)["config/general"]; ks = [x["k"] for x in c["equipos"]]; ts = [x["t"] for x in c["equipos"]]
    check("config guardada (equipo)", ts[0]=="Ampli de guitarra" and ks[0]=="ampGuitarra" and "ampBajo" not in ks and ts[-1]=="Teclado / sintetizador" and c["eqNota"]=="Aclaración nueva." and c["ticket"]["paso"]==500, c["equipos"])
    p.screenshot(path="/tmp/pt/32-4-admin.png", full_page=True)
    # 5) Otra banda (no admin) toma la configuración
    p2 = page_for(ctx, "u2"); p2.goto("https://toque.test/"); p2.wait_for_timeout(1500)
    check("u2: sin aviso de reglas", "desactualizadas" not in p2.inner_text("main"))
    p2.click("[data-paso=equipo]"); p2.wait_for_timeout(400)
    o = p2.inner_text("#eR")
    check("u2: Equipo con la lista nueva", "Ampli de guitarra" in o and "Teclado / sintetizador" in o and "Amplificador de Bajo" not in o)
    check("u2: su equipo de antes sigue (monitores)", "Monitores de piso — Yamaha" in p2.inner_text("main"))
    check("u2: aclaración configurada", "Aclaración nueva." in p2.inner_text("main"))
    p2.click("[data-act=back]") if p2.query_selector("[data-act=back]") else None; p2.wait_for_timeout(300)
    p2.click("[data-paso=shows]"); p2.wait_for_timeout(400)
    if p2.query_selector("[data-act=addShowF], [data-act=nuevoShow]"): p2.click("[data-act=addShowF], [data-act=nuevoShow]"); p2.wait_for_timeout(300)
    if p2.query_selector("#sMax"):
        p2.fill("#sMax", "50000"); p2.dispatch_event("#sMax", "change"); p2.wait_for_timeout(200)
        check("u2: aviso de tope con el texto configurado", "Tope de la casa: $20.000." in toasts(p2), toasts(p2))
        check("u2: el ticket se ajusta al tope", p2.input_value("#sMax")=="20000")
        p2.fill("#sMin", "200"); p2.dispatch_event("#sMin", "change"); p2.wait_for_timeout(200)
        check("u2: aviso de mínimo", "no puede ser menor a $1.000" in toasts(p2) and p2.input_value("#sMin")=="1000", toasts(p2))
        p2.screenshot(path="/tmp/pt/32-5-shows.png", full_page=True)
    else: print("    (no se encontró el formulario de Dónde tocan; se saltea)", p2.inner_text("main")[:200])
    # 6) u2 no puede guardar la configuración
    r = p2.evaluate("""async () => { const F = await import("https://mock.test/firebase-firestore.js"), FB = {db:{}}; try{ await F.setDoc(F.doc(FB.db, "config", "general"), {ticket:{paso:1,min:0,max:5,avMin:"a",avMax:"b"}, equipos:[{k:"x",t:"x"}], eqNota:"", por:"u2", cuando:F.serverTimestamp()}); return "ok"; }catch(e){ return e.code; } }""")
    check("u2 (no admin) no guarda config", r=="permission-denied", r)
    # 7) Demo: valores de fábrica
    pd = page_for(ctx, None); pd.goto("https://toque.test/"); pd.evaluate("localStorage.setItem('toque_modo','demo')"); pd.reload(); pd.wait_for_timeout(800)
    if not pd.query_selector("[data-paso=equipo]"): pd.click("[data-tab=banda]"); pd.wait_for_timeout(300)
    if not pd.query_selector("[data-paso=equipo]"): print("    demo:", pd.inner_text("body")[:300].replace("\n"," | "))
    pd.click("[data-paso=equipo]", timeout=5000); pd.wait_for_timeout(300)
    o = pd.inner_text("#eR"); check("demo: lista de Equipo de fábrica", "Amplificador de Bajo" in o and "Teclado" not in o, o)
    br.close()
print("Errores de página:", errs or "ninguno")
print(f"{sum(res)}/{len(res)} OK")
