# Prueba de la etapa 2.4 (v0.0.11) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-2.4.py  (index.html se lee de /home/claude/toque)
# Cubre: aceptar la privacidad (banda vieja), importar CSV (admin), sin reclamar en Buscar, reclamo con link (bueno y malo),
# invitación general, privacidad desde el ingreso y Borrar mi cuenta.
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Los Uno"), "bandas/u2":banda("Las Dos"), "admins/u1":{},
  "intereses/u1_u2":{"de":"u1","para":"u2"}, "intereses/u2_u1":{"de":"u2","para":"u1"},
  "resenas/L1_u2":{"loc":"L1","banda":"u2","n":4,"txt":"Bien","f":"2026-11-01"},
  "locales/L1":{"nombre":"Bar Uno","zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}}
CSV = 'nombre;generos;zona;whatsapp;instagram;email;links\nLa Nueva;rock|Blues|Polka;caba;+54 9 11 2222-3333;@lanueva;;https://youtu.be/abc\nLas Dos;Rock;CABA;;;;\nSin Zona;Rock;;;;;\n"Banda; con punto y coma";Pop;GBA Sur;;https://instagram.com/bpc/;mal@;\n'
errs = []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def page_for(ctx, uid, viejo=False):
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(uid)+": "+str(e)))
    p.on("console", lambda m: m.type=="error" and "permission" not in m.text and errs.append(str(uid)+" console: "+m.text))
    p.add_init_script(f"window.__UID={json.dumps(uid)}; window.__VIEJO={json.dumps(viejo)}; window.TOQUE_FB_BASE='https://mock.test/';")
    p.add_init_script("""(()=>{ try{ const k = 'toque_busco_' + (window.__UID || 'demo'); if(!localStorage.getItem(k)) localStorage.setItem(k, JSON.stringify(['CABA','Buenos Aires','La Plata','Rosario','Funes'])); }catch(e){} })();""")   # v0.0.14: "Busco en" ya elegido
    return p
dbq = lambda p: json.loads(p.evaluate("localStorage.__DB"))
def check(nombre, cond, extra=""):
    print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860})
    ctx.route("**/*", route)
    p = page_for(ctx, "u1")
    p.goto("https://toque.test/")
    p.evaluate("db => { localStorage.clear(); localStorage.setItem('__DB', JSON.stringify(db)); }", DB)
    p.reload(); p.wait_for_timeout(1200)
    # 1) Banda vieja: aviso de privacidad y Acepto
    check("aviso privacidad en Mi banda", "Política de privacidad" in p.inner_text("main"))
    p.click("[data-act=aceptoPriv]"); p.wait_for_timeout(500)
    d = dbq(p)["bandas/u1"]; check("acepto guardado", d.get("acepto")=="p2"); check("aviso se va", "aceptoPriv" not in p.inner_html("main"))
    # zonas ahora llega a bandas/{uid} (se arma antes de bt.set)
    p.click("[data-paso=basico]"); p.wait_for_timeout(300); p.fill("#bW", "5491199999999"); p.dispatch_event("#bW", "change"); p.wait_for_timeout(1200)
    d = dbq(p)["bandas/u1"]; check("zonas en bandas/u1", d.get("zonas")==["CABA"], d.get("zonas")); p.click("[data-act=back]"); p.wait_for_timeout(300)
    # 2) Importar (admin)
    p.click("[data-act=quien]"); p.wait_for_timeout(300)
    t = p.inner_text("#shin"); check("cuenta: invitar/administración/privacidad/borrar", all(x in t for x in ["Invitar bandas","Administración","Política de privacidad","Borrar mi cuenta"]))
    # v0.0.12: Importar quedó dentro de Administración
    p.click("[data-act=irAdmin]"); p.wait_for_timeout(600); p.click("#admIn [data-act=irImportar]"); p.wait_for_timeout(800)
    p.fill("#csvT", CSV); p.click("[data-act=csvVer]"); p.wait_for_timeout(300)
    res = p.inner_text("#csvRes"); print("   revisión:", res.replace("\n"," | ")[:600])
    check("2 ok, 1 ya está, 1 error", "2 para importar · 1 ya están · 1 con errores" in res)
    p.screenshot(path="/tmp/pt/24-1-revision.png", full_page=True)
    p.click("[data-act=csvImportar]"); p.wait_for_timeout(1200)
    db = dbq(p); pre = {k:v for k,v in db.items() if k.startswith("pre/")}; cl = {k:v for k,v in db.items() if k.startswith("preClave/")}
    check("2 pre y 2 claves", len(pre)==2 and len(cl)==2, list(pre.values()))
    nueva = [k for k,v in pre.items() if v["nombre"]=="La Nueva"][0].split("/")[1]
    pc = [k for k,v in pre.items() if v["nombre"]!="La Nueva"][0].split("/")[1]
    v = pre["pre/"+nueva]; check("datos limpios", v["generos"]==["Rock","Blues"] and v["zona"]=="CABA" and v["wa"]=="5491122223333" and v["ig"]=="lanueva" and len(v["links"])==1, v)
    v2 = pre["pre/"+pc]; check("comillas y ;", v2["nombre"]=="Banda; con punto y coma" and v2["ig"]=="bpc" and v2["mail"]=="", v2)
    check("lista de links", p.inner_text("#impLista").count("Copiar link")==2, p.inner_text("#impLista")[:120])
    p.screenshot(path="/tmp/pt/24-2-importado.png", full_page=True)
    tok = db["preClave/"+nueva]["tok"]
    # 3) Buscar: sin reclamar
    p.click("[data-act=back]"); p.wait_for_timeout(300); p.click("[data-act=back]"); p.wait_for_timeout(300); p.click("[data-tab=buscar]"); p.wait_for_timeout(900)
    check("Buscar muestra sin reclamar", p.inner_text("main").count("sin reclamar")==2)
    p.click(f"[data-det='{nueva}']"); p.wait_for_timeout(400)
    check("detalle: Me interesa deshabilitado", p.is_disabled("#actin button:first-child")); check("admin: copiar link", p.query_selector("[data-act=linkPre]") is not None)
    p.screenshot(path="/tmp/pt/24-3-detalle.png", full_page=True)
    # 4) Pantalla de ingreso con link personal (sin cuenta) y privacidad desde ahí
    p0 = page_for(ctx, None); p0.goto(f"https://toque.test/?reclamar={nueva}.{tok}"); p0.wait_for_timeout(900)
    check("banner reclamo en ingreso", "Tu banda ya está en TOQUE" in p0.inner_text("#loginIn")); check("URL limpia", "reclamar" not in p0.url, p0.url)
    p0.click("[data-act=privacidad]"); p0.wait_for_timeout(500)
    top = p0.evaluate("() => { const e = document.elementFromPoint(200, 780); return e && e.closest('#sheet') ? 'sheet' : (e && e.closest('#login') ? 'login' : String(e && e.id)); }")
    check("privacidad por encima del ingreso", top=="sheet", top); p0.screenshot(path="/tmp/pt/24-4-priv-login.png")
    p0.click("#shin [data-act=cerrar]"); p0.wait_for_timeout(300); check("se cierra", not p0.evaluate("document.querySelector('#sheet').classList.contains('on')"))
    # 5) Reclamo con el link (cuenta nueva u3; el link quedó guardado en el navegador)
    p3 = page_for(ctx, "u3"); p3.goto("https://toque.test/"); p3.wait_for_timeout(1300)
    check("alta con aviso de reclamo", "Estás reclamando La Nueva" in p3.inner_text("main"))
    p3.click("[data-act=altaSig]"); p3.wait_for_timeout(300)
    check("nombre precargado", p3.input_value("#bN")=="La Nueva" and p3.input_value("#bI")=="lanueva")
    p3.click("[data-act=altaCrear]"); p3.wait_for_timeout(300); check("pide aceptar privacidad", "aceptá la Política" in p3.inner_text("#toast"))
    p3.check("#aPriv"); p3.click("[data-act=altaCrear]"); p3.wait_for_timeout(900)
    db = dbq(p3); check("banda u3 creada con acepto", db.get("bandas/u3",{}).get("acepto")=="p2")
    check("reclamo hecho y pre borrada", ("reclamos/"+nueva) in db and ("pre/"+nueva) not in db and ("preClave/"+nueva) not in db)
    check("toast reclamo", "Reclamaste La Nueva" in p3.inner_text("#toast"), p3.inner_text("#toast"))
    p3.screenshot(path="/tmp/pt/24-5-reclamada.png", full_page=True)
    # 6) Link con clave mala (u4): falla el reclamo, se crea como nueva al tocar otra vez
    p4 = page_for(ctx, "u4"); p4.goto(f"https://toque.test/?reclamar={pc}.malamalamalamala00"); p4.wait_for_timeout(1300)
    p4.click("[data-act=altaSig]"); p4.wait_for_timeout(300); p4.check("#aPriv"); p4.click("[data-act=altaCrear]"); p4.wait_for_timeout(700)
    check("clave mala: avisa", "ya no es válido" in p4.inner_text("#toast"), p4.inner_text("#toast"))
    db = dbq(p4); check("no se creó ni se borró", "bandas/u4" not in db and ("pre/"+pc) in db)
    p4.click("[data-act=altaCrear]"); p4.wait_for_timeout(700)
    db = dbq(p4); check("segunda vez: banda nueva, pre sigue", "bandas/u4" in db and ("pre/"+pc) in db and "Estás reclamando" not in p4.inner_text("main"))
    # 7) Invitación general (u5)
    p5 = page_for(ctx, "u5")
    p5.goto("https://toque.test/?invita=u1"); p5.wait_for_timeout(1300)
    p5.click("[data-act=altaSig]"); p5.wait_for_timeout(300); p5.fill("#bN", "Los Cinco"); p5.click("[data-bg=Rock]"); p5.check("#aPriv"); p5.click("[data-act=altaCrear]"); p5.wait_for_timeout(800)
    db = dbq(p5); check("invito = u1", db.get("bandas/u5",{}).get("invito")=="u1", db.get("bandas/u5"))
    check("invitación usada se borra", p5.evaluate("localStorage.getItem('toque_inv')") is None)
    # 8) Borrar mi cuenta (u2): primero con ingreso viejo, después reciente
    p2v = page_for(ctx, "u2", viejo=True); p2v.goto("https://toque.test/"); p2v.wait_for_timeout(1200)
    p2v.click("[data-act=quien]"); p2v.wait_for_timeout(200); p2v.click("[data-act=hojaBorrar]"); p2v.wait_for_timeout(200)
    p2v.click("[data-act=borrarCuenta]"); p2v.click("[data-act=borrarCuenta]"); p2v.wait_for_timeout(300)
    check("ingreso viejo: pide volver a entrar", "cerrá sesión y volvé a entrar" in p2v.inner_text("#bcMsg") and "bandas/u2" in dbq(p2v))
    p2v.close()
    p2 = page_for(ctx, "u2"); p2.goto("https://toque.test/"); p2.wait_for_timeout(1200)
    p2.click("[data-act=quien]"); p2.wait_for_timeout(200); p2.click("[data-act=hojaBorrar]"); p2.wait_for_timeout(200)
    p2.screenshot(path="/tmp/pt/24-6-borrar.png")
    p2.click("[data-act=borrarCuenta]"); p2.click("[data-act=borrarCuenta]"); p2.wait_for_timeout(800)
    db = dbq(p2); quedan = [k for k in db if "u2" in k.split("/")[1] and not k.startswith("locales")]
    check("borrado completo", not quedan and p2.evaluate("window.__DELETED")=="u2", quedan)
    check("local de u2 queda", "locales/L1" in db)
    print("errores:", errs)
    br.close()
