# Prueba de la etapa 3.1 (v0.0.12) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-3.1.py  (index.html se lee de /home/claude/toque)
# Cubre: reportar una reseña (y que no quede marcada para los demás), Administración (reseñas reportadas: descartar y borrar),
# ocultar / volver a mostrar un local, sumar y quitar administradores, editar una banda precargada y reportar en la demo.
import json
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
d0 = (date.today()+timedelta(days=10)).isoformat()
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
LOCAL = lambda n, z="CABA": {"nombre":n,"zona":z,"tipo":"bar","ig":"","carta":"","comida":"comida","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}
RES = lambda l, b, n, t: {"loc":l,"banda":b,"n":n,"txt":t,"f":"2026-11-01"}
DB = {"bandas/u1":banda("Los Uno"), "bandas/u2":banda("Las Dos"), "bandas/u3":banda("Los Tres"), "admins/u1":{"nombre":"Lucho"},
  "locales/L1":LOCAL("Bar Uno"), "locales/L2":LOCAL("Sótano Dos"),
  "resenas/L1_u2":RES("L1","u2",2,"Muy mal todo"), "resenas/L1_u3":RES("L1","u3",5,"Excelente"), "resenas/L2_u3":RES("L2","u3",1,"Insulto"),
  "reportes/L2_u3_u2":{"res":"L2_u3","loc":"L2","banda":"u3","por":"u2","motivo":"ofensiva","nota":"agrede","cuando":{"__ts":5}},
  "fechas/F1":{"org":"u2","tipo":"busca","fecha":d0,"hora":"21:00","zona":"CABA","local":"bar","lugar":"Sótano Dos","loc":"L2","menores":{"t":"ne","h":22},"grilla":[{"id":"u2"}],"libres":2,"generos":["Rock"],"pub":100,"ticket":5000,"arr":70,"equipo":[],"nota":"","creada":{"__ts":1},"actualizada":{"__ts":1}},
  "pre/P1":{"nombre":"La Precargada","generos":["Rock"],"zona":"CABA","wa":"","ig":"laprec","mail":"","links":[{"url":"https://youtu.be/abc","titulo":"Tema A"}],"estado":"disp","por":"u1","creada":{"__ts":3}},
  "preClave/P1":{"tok":"0123456789abcdef0123456789abcdef"}}
errs = []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def page_for(ctx, uid):
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(uid)+": "+str(e)))
    p.on("console", lambda m: m.type=="error" and "permission" not in m.text and "ERR_FAILED" not in m.text and errs.append(str(uid)+" console: "+m.text))
    p.add_init_script(f"window.__UID={json.dumps(uid)}; window.TOQUE_FB_BASE='https://mock.test/';")
    p.add_init_script("""(()=>{ try{ const k = 'toque_busco_' + (window.__UID || 'demo'); if(!localStorage.getItem(k)) localStorage.setItem(k, JSON.stringify(['CABA','Buenos Aires','La Plata','Rosario','Funes'])); }catch(e){} })();""")   # v0.0.14: "Busco en" ya elegido
    return p
dbq = lambda p: json.loads(p.evaluate("localStorage.__DB"))
res = []
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
def abrir_local(p, lid):
    p.click("[data-tab=fechas]"); p.wait_for_timeout(500); p.click("[data-segfl=locales]"); p.wait_for_timeout(900)
    p.click(f"main [data-loc='{lid}']"); p.wait_for_timeout(500)
def entrar(ctx, uid):
    p = page_for(ctx, uid); p.goto("https://toque.test/"); p.wait_for_timeout(1300); return p
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860})
    ctx.route("**/*", route)
    p = page_for(ctx, "u3"); p.goto("https://toque.test/")
    p.evaluate("db => { localStorage.clear(); localStorage.setItem('__DB', JSON.stringify(db)); }", DB)
    p.reload(); p.wait_for_timeout(1300)
    # 1) u3 reporta la reseña de u2 en Bar Uno
    abrir_local(p, "L1")
    m = p.inner_text("main")
    check("u3: Reportar en la reseña ajena y no en la propia", p.query_selector("[data-act=reportar][data-r=L1_u2]") and not p.query_selector("[data-act=reportar][data-r=L1_u3]"))
    check("u3 (no admin): sin botones de administración", not p.query_selector("[data-act=borrarResA]") and not p.query_selector("[data-act=ocultarL]"))
    p.click("[data-act=reportar][data-r=L1_u2]"); p.wait_for_timeout(300)
    p.screenshot(path="/tmp/pt/31-1-reportar.png")
    p.check("input[name=rmot][value=falsa]"); p.fill("#repN", "No tocaron nunca ahí"); p.click("[data-act=enviarRep]"); p.wait_for_timeout(600)
    db = dbq(p); r = db.get("reportes/L1_u2_u3")
    check("reporte guardado", r and r["motivo"]=="falsa" and r["por"]=="u3" and r["banda"]=="u2" and r["nota"]=="No tocaron nunca ahí", r)
    check("u3 ve 'Ya la reportaste'", "Ya la reportaste" in p.inner_text("main"))
    p.reload(); p.wait_for_timeout(1300); abrir_local(p, "L1")
    check("después de recargar sigue 'Ya la reportaste'", "Ya la reportaste" in p.inner_text("main"))
    # 2) u2 (autora) no ve ninguna marca
    p2 = entrar(ctx, "u2"); abrir_local(p2, "L1")
    t = p2.inner_text("main").lower()
    check("u2: la reseña no se ve marcada como reportada", "report" not in t.replace("reportar", ""), t[:200])
    # 3) u1 administrador
    p1 = entrar(ctx, "u1"); p1.wait_for_timeout(500)
    p1.click("[data-act=quien]"); p1.wait_for_timeout(300)
    t = p1.inner_text("#shin"); check("cuenta: Administración con 2 reportadas", "Administración" in t and "2 reportadas" in t, t.replace("\n"," | "))
    check("cuenta: ya no está Importar suelto", "Importar bandas" not in t)
    p1.click("[data-act=irAdmin]"); p1.wait_for_timeout(1200)
    t = p1.inner_text("main")
    check("admin: lista con las dos reseñas y motivos", "Muy mal todo" in t and "Insulto" in t and "Falsa" in t and "No tocaron nunca ahí" in t and "Ofensiva" in t, t[:400].replace("\n"," | "))
    check("admin: administradores (vos) sin ✕ propio", "Los Uno (vos)" in t and not p1.query_selector("[data-act=quitarAdm][data-id=u1]"))
    p1.screenshot(path="/tmp/pt/31-2-admin.png", full_page=True)
    p1.click("[data-act=descartarRep][data-r=L1_u2]"); p1.wait_for_timeout(600)
    db = dbq(p1); check("descartar: reporte borrado y reseña intacta", "reportes/L1_u2_u3" not in db and "resenas/L1_u2" in db)
    b = p1.query_selector("#admIn [data-act=borrarResA][data-r=L2_u3]"); b.click(); p1.wait_for_timeout(200); p1.click("[data-act=advSi]"); p1.wait_for_timeout(700)   # v0.1.3: advertencia
    db = dbq(p1); check("borrar reseña: reseña y sus reportes borrados", "resenas/L2_u3" not in db and "reportes/L2_u3_u2" not in db)
    check("admin: ya no hay reportadas", "No hay reseñas reportadas" in p1.inner_text("main"))
    # 4) Ocultar Sótano Dos desde el local
    p1.click("[data-act=back]"); p1.wait_for_timeout(300); abrir_local(p1, "L2")
    b = p1.query_selector("[data-act=ocultarL]"); b.click(); p1.wait_for_timeout(200); b.click(); p1.wait_for_timeout(700)
    db = dbq(p1); check("local oculto en la nube", db["locales/L2"].get("oculto") is True and db["locales/L2"].get("ocultoPor")=="u1")
    check("admin ve la marca oculto", "oculto" in p1.inner_text("main"))
    p1.click("[data-act=back]"); p1.wait_for_timeout(400)
    check("ranking sin el local oculto", "Sótano Dos" not in p1.inner_text("main"))
    # u3 (no admin): ranking, fecha y publicar
    p.reload(); p.wait_for_timeout(1300); p.click("[data-tab=fechas]"); p.wait_for_timeout(500); p.click("[data-segfl=locales]"); p.wait_for_timeout(900)
    check("u3: ranking sin el oculto", "Sótano Dos" not in p.inner_text("main"))
    p.click("[data-segfl=fechas]"); p.wait_for_timeout(400); p.click("[data-fecha=F1]"); p.wait_for_timeout(600)
    t = p.inner_text("main"); check("u3: la fecha muestra el lugar sin reputación", "Sótano Dos" in t and "Ver reputación" not in t and "Comida y bebida" in t, t[:300].replace("\n"," | "))
    p.screenshot(path="/tmp/pt/31-3-fecha-oculto.png", full_page=True)
    p.click("[data-act=back]"); p.wait_for_timeout(300)
    p.evaluate("() => { const b = document.querySelector('[data-paso=publicar]'); if(b) b.click(); }"); p.wait_for_timeout(600)
    if p.query_selector("#nLoc"): check("u3: publicar sin el local oculto", "Sótano Dos" not in p.inner_html("#nLoc"))
    else: print("    (no se encontró el formulario de publicar; se saltea)")
    # Volver a mostrar desde Administración
    p1.click("[data-act=quien]"); p1.wait_for_timeout(300); p1.click("[data-act=irAdmin]"); p1.wait_for_timeout(900)
    check("admin: Locales ocultos lista Sótano Dos", "Sótano Dos" in p1.inner_text("main"))
    p1.click("#admIn [data-act=ocultarL][data-id=L2]"); p1.wait_for_timeout(700)
    db = dbq(p1); check("volver a mostrar", db["locales/L2"].get("oculto") is False)
    # 5) Administradores: sumar y quitar
    p1.click("[data-act=hojaAdm]"); p1.wait_for_timeout(400)
    p1.fill("#admQ", "dos"); p1.dispatch_event("#admQ", "input"); p1.wait_for_timeout(200)
    b = p1.query_selector("[data-act=sumarAdm][data-id=u2]"); check("buscar banda para sumar", b is not None and "Los Tres" not in p1.inner_text("#admL"))
    b.click(); p1.wait_for_timeout(150); b.click(); p1.wait_for_timeout(600)
    db = dbq(p1); check("admins/u2 creado", db.get("admins/u2", {}).get("por")=="u1")
    b = p1.query_selector("[data-act=quitarAdm][data-id=u2]"); b.click(); p1.wait_for_timeout(150); p1.click("[data-act=advSi]"); p1.wait_for_timeout(600)   # v0.1.3: advertencia
    db = dbq(p1); check("admins/u2 quitado", "admins/u2" not in db)
    # 6) Editar banda precargada (desde Importar)
    p1.click("#admIn [data-act=irImportar]"); p1.wait_for_timeout(1000)
    p1.click("#impLista [data-act=editPre][data-id=P1]"); p1.wait_for_timeout(400)
    p1.fill("#prN", "La Precargada Bis"); p1.select_option("#prZ", "La Plata"); p1.click("#shin [data-pg=Blues]")
    p1.fill("#prL", "https://youtu.be/abc\nhttps://open.spotify.com/track/xyz"); p1.click("[data-act=guardarPre]"); p1.wait_for_timeout(700)
    v = dbq(p1)["pre/P1"]
    check("pre editada", v["nombre"]=="La Precargada Bis" and v["zona"]=="La Plata" and v["generos"]==["Rock","Blues"] and v["creada"]=={"__ts":3} and len(v["links"])==2 and v["links"][0]["titulo"]=="Tema A", v)
    check("lista de Importar actualizada", "La Precargada Bis" in p1.inner_text("#impLista"))
    p1.click("[data-act=back]"); p1.wait_for_timeout(400); check("Volver desde Importar lleva a Administración", "Administración" in p1.inner_text("main"))
    # 7) Demo: reportar marca local
    pd = page_for(ctx, None); pd.goto("https://toque.test/"); pd.evaluate("localStorage.setItem('toque_modo','demo')"); pd.reload(); pd.wait_for_timeout(800)
    pd.click("[data-tab=fechas]"); pd.wait_for_timeout(300); pd.click("[data-segfl=locales]"); pd.wait_for_timeout(300); pd.click("main [data-loc=l1]"); pd.wait_for_timeout(300)
    b = pd.query_selector("[data-act=reportar]"); b.click(); pd.wait_for_timeout(300); pd.click("[data-act=enviarRep]"); pd.wait_for_timeout(300)
    check("demo: Ya la reportaste", "Ya la reportaste" in pd.inner_text("main"))
    br.close()
print("Errores de página:", errs or "ninguno")
print(f"{sum(res)}/{len(res)} OK")
