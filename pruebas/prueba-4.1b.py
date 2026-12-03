# Prueba de la etapa 4.1b (v0.0.15) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-4.1b.py  (index.html se lee de /home/claude/toque)
# Cubre: textos más largos en la lista de Equipo (120 por ítem, aclaración 600; desde la v0.2.5, Catálogo de equipos) y que no se pierdan las zonas guardadas;
# Ocultar banda (desde el detalle y desde Administración) y Ocultarme; que una banda no administradora no vea las ocultas
# (Buscar, Fechas, detalle, grilla) y que la oculta vea el aviso; volver a mostrar; reglas viejas publicadas.
import json
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
d0 = (date.today()+timedelta(days=10)).isoformat()
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
def fecha(org, grilla=None):
    return {"org":org,"tipo":"busca","fecha":d0,"hora":"21:00","zona":"CABA","local":"bar","lugar":"Bar X","loc":"","menores":{"t":"ne","h":22},"grilla":grilla or [{"id":org}],"libres":2,"generos":["Rock"],"pub":100,"ticket":5000,"arr":70,"equipo":[],"nota":"","creada":{"__ts":1},"actualizada":{"__ts":1}}
ZONAS_CFG = [{"z":z, "d":""} for z in ZS]
DB = {"bandas/u1":banda("Admin Uno"), "bandas/u2":banda("Las Dos"), "bandas/u3":banda("Los Tres Ocultables"), "admins/u1":{},
      "config/general":{"ticket":{"paso":100,"min":0,"max":90000,"avMin":"a","avMax":"b"},"equipos":[{"k":"ampGuitarra","t":"Amplificador de guitarra"}],"eqNota":"x","zonas":ZONAS_CFG,"por":"u1","cuando":{"__ts":1}},
      "fechas/f3":fecha("u3"), "fechas/f2":fecha("u2", [{"id":"u2"},{"id":"u3"}])}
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
    p.add_init_script(f"window.__UID={json.dumps(uid)}; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS={'true' if viejas else 'false'};"
                      f"localStorage.setItem('toque_busco_{uid}', '{json.dumps(ZS)}');")
    return p
dbq = lambda p: json.loads(p.evaluate("localStorage.__DB"))
res = []
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
main = lambda p: p.inner_text("main")
toasts = lambda p: p.inner_text("#toast")
L110, L500 = "Batería completa: " + "x"*92, "Aclaración " + "y"*489
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860})
    ctx.route("**/*", route)
    p = page_for(ctx, "u1"); p.goto("https://toque.test/")
    p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); }", DB)
    p.reload(); p.wait_for_timeout(1500)
    # 1) Lista de Equipo con textos largos
    p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
    p.click("[data-act=hojaCfgE]"); p.wait_for_timeout(300)
    check("ítem de Equipo: área de texto de 120 y aclaración de 600",
          p.eval_on_selector("#cfgEL [data-ce='0'][data-k=n]", "e=>e.tagName+e.maxLength")=="INPUT120" and p.eval_on_selector("#cEN", "e=>e.maxLength")==600)
    p.fill("#cfgEL [data-ce='0'][data-k=n]", L110); p.fill("#cEN", L500)
    p.screenshot(path="/tmp/pt/41b-1-equipo.png")
    p.click("[data-act=guardarCfgE]"); p.wait_for_timeout(600)
    c = dbq(p)["config/general"]
    check("guardado: ítem de 110 y aclaración de 500", c["equipos"][0]["t"]==L110 and c["eqNota"]==L500, (len(c["equipos"][0]["t"]), len(c["eqNota"])))
    check("las zonas guardadas no se perdieron", c.get("zonas")==ZONAS_CFG, c.get("zonas"))
    # 2) Administración: sección Bandas ocultas y Ocultar una banda
    t = main(p)
    check("sección Bandas ocultas con Ocultarme", "Bandas ocultas" in t and "Ocultarme" in t and "Visible para todas las bandas" in t, t[:200])
    p.click("[data-act=hojaOcB]"); p.wait_for_timeout(300)
    check("hoja Ocultar una banda lista las otras", "Los Tres Ocultables" in p.inner_text("#shin") and "Las Dos" in p.inner_text("#shin"))
    p.fill("#ocbQ", "tres"); p.wait_for_timeout(100)
    b = "#ocbL [data-act=ocultarB][data-id=u3]"
    p.click(b); p.wait_for_timeout(100)
    check("pide confirmar", "Tocá de nuevo" in p.inner_text(b))
    p.click(b); p.wait_for_timeout(600)
    db = dbq(p)
    check("ocultas/u3 creado por u1", db.get("ocultas/u3",{}).get("por")=="u1", db.get("ocultas/u3"))
    t = main(p)
    check("figura en la lista de ocultas con Volver a mostrar", "Los Tres Ocultables" in t and p.query_selector("main [data-act=ocultarB][data-id=u3]") is not None)
    # 3) Ocultarme
    me_b = "main [data-act=ocultarB][data-id=u1]"
    p.click(me_b); p.wait_for_timeout(100); p.click(me_b); p.wait_for_timeout(600)
    check("ocultas/u1 (el administrador se oculta)", "ocultas/u1" in dbq(p) and "Volver a mostrarme" in main(p))
    p.screenshot(path="/tmp/pt/41b-2-admin.png", full_page=True)
    # 4) El administrador sigue viendo la oculta (con marca) en el detalle y en Buscar
    p.click("main [data-det=u3]"); p.wait_for_timeout(400)
    t = main(p)
    check("admin: detalle con marca oculta y Volver a mostrar", "Los Tres Ocultables" in t and "Banda oculta: solo la ven los administradores" in t and "Volver a mostrar" in t, t[:200].replace("\n"," | "))
    p.screenshot(path="/tmp/pt/41b-3-detalle.png", full_page=True)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(300); p.click("#hd [data-act=back]"); p.wait_for_timeout(300)
    p.click("[data-tab=buscar]"); p.wait_for_timeout(500)
    check("admin: Buscar muestra la oculta", "Los Tres Ocultables" in main(p), main(p)[:200].replace("\n"," | "))
    p.click("[data-tab=banda]"); p.wait_for_timeout(300)
    check("admin oculto: aviso en Mi banda con el camino para volver", "Banda oculta" in main(p) and "Administración → Bandas ocultas" in main(p))
    # 5) Banda común: no ve las ocultas
    p2 = page_for(ctx, "u2"); p2.goto("https://toque.test/"); p2.wait_for_timeout(1500)
    check("u2: Mi banda sin aviso", "Banda oculta" not in main(p2))
    p2.click("[data-tab=buscar]"); p2.wait_for_timeout(600)
    t = main(p2)
    check("u2: Buscar sin la oculta ni el admin oculto", "Los Tres Ocultables" not in t and "Admin Uno" not in t, t[:300].replace("\n"," | "))
    p2.click("[data-tab=fechas]"); p2.wait_for_timeout(700)
    t = main(p2)
    check("u2: Fechas sin la de la banda oculta (ve solo la suya)", t.count("Organiza")==1 and "Los Tres" not in t and p2.query_selector("main [data-fecha=f3]") is None, t[:400].replace("\n"," | "))
    p2.click("main [data-fecha=f2]"); p2.wait_for_timeout(300)
    t = main(p2)
    check("u2: en la grilla la oculta figura como 'una banda' y sin vínculo", "una banda" in t and "Los Tres" not in t and p2.query_selector("main [data-det=u3]") is None, t[:300].replace("\n"," | "))
    p2.close()
    # 6) La banda oculta ve el aviso y no puede volver a mostrarse
    p3 = page_for(ctx, "u3"); p3.goto("https://toque.test/"); p3.wait_for_timeout(1800)
    t = main(p3)
    check("u3: aviso Banda oculta en Mi banda (sin pasos de administración)", "Banda oculta" in t and "Administración → Bandas ocultas" not in t, t[:300].replace("\n"," | "))
    p3.screenshot(path="/tmp/pt/41b-4-oculta.png", full_page=True)
    ok = p3.evaluate("async()=>{ try{ const F = await import('https://mock.test/firebase-firestore.js'); await F.deleteDoc(F.doc({}, 'ocultas', 'u3')); return 'borró'; }catch(e){ return e.code; } }")
    check("u3: no puede borrar su ocultas (sin permiso)", ok=="permission-denied", ok)
    p3.close()
    # 7) Volver a mostrar
    p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
    p.click("main [data-act=ocultarB][data-id=u3]"); p.wait_for_timeout(600)
    p.click("main [data-act=ocultarB][data-id=u1]"); p.wait_for_timeout(600)
    db = dbq(p)
    check("volver a mostrar: se borran ocultas/u3 y ocultas/u1", "ocultas/u3" not in db and "ocultas/u1" not in db)
    p2 = page_for(ctx, "u2"); p2.goto("https://toque.test/"); p2.wait_for_timeout(1500)
    p2.click("[data-tab=buscar]"); p2.wait_for_timeout(600)
    check("u2: vuelve a ver las dos", "Los Tres Ocultables" in main(p2) and "Admin Uno" in main(p2))
    p2.close()
    # 8) Reglas viejas publicadas: no se oculta nada, sin errores; ocultar da error claro
    p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(Object.assign(JSON.parse(localStorage.__DB), {'ocultas/u3':{por:'u1',cuando:{__ts:1}}})))", None)
    p4 = page_for(ctx, "u2", viejas=True); p4.goto("https://toque.test/"); p4.wait_for_timeout(1500)
    p4.click("[data-tab=buscar]"); p4.wait_for_timeout(600)
    check("reglas viejas: se ven todas (no se puede leer ocultas)", "Los Tres Ocultables" in main(p4))
    p4.close()
    p.close()
    print("Errores de página:", errs or "ninguno")
    print(f"{sum(res)}/{len(res)} OK")
