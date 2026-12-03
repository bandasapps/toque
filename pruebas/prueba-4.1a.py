# Prueba de la etapa 4.1a (v0.0.14) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-4.1a.py  (index.html se lee de /home/claude/toque)
# Cubre: pantalla "¿Dónde buscás?" la primera vez (selección múltiple, Todas, al menos una); vínculo de la cabecera
# ("Busco en: X" / "Zonas [n]") que vuelve a la pantalla; que se recuerde (usuarios/{uid} y el navegador); filtro en Buscar,
# Fechas (las propias siempre) y Mejores locales; pasaje de zonas viejas (GBA Sur → Buenos Aires; "Interior" pide zona nueva);
# reglas viejas publicadas (queda en el navegador); banda nueva que arranca con la primera zona elegida; demo.
import json
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
d0 = (date.today()+timedelta(days=10)).isoformat()
def banda(n, z="CABA", shows=None): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":shows or [], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
def fecha(org, z):
    return {"org":org,"tipo":"busca","fecha":d0,"hora":"21:00","zona":z,"local":"bar","lugar":"","loc":"","menores":{"t":"ne","h":22},"grilla":[{"id":org}],"libres":2,"generos":["Rock"],"pub":100,"ticket":5000,"arr":70,"equipo":[],"nota":"","creada":{"__ts":1},"actualizada":{"__ts":1}}
LOCAL = lambda n, z: {"nombre":n,"zona":z,"tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Los Uno", "GBA Sur", [{"zona":"GBA Norte","local":"bar","pub":80,"pmin":3000,"pmax":5000,"arr":70}]),
      "bandas/u2":banda("Las Dos CABA"), "bandas/u3":banda("Los Tres Rosario", "Rosario"), "bandas/u4":banda("Las Cuatro Viejas", "Interior"),
      "fechas/f1":fecha("u2", "La Plata"), "fechas/f2":fecha("u1", "Funes"), "fechas/f3":fecha("u2", "CABA"),
      "locales/L1":LOCAL("Bar CABA", "CABA"), "locales/L2":LOCAL("Bar Funes", "Funes")}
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
    return p
dbq = lambda p: json.loads(p.evaluate("localStorage.__DB"))
res = []
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
hd = lambda p: " ".join(p.inner_text("#hd").split())
main = lambda p: p.inner_text("main")
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860})
    ctx.route("**/*", route)
    # 1) Primera vez: pantalla de filtro
    p = page_for(ctx, "u1"); p.goto("https://toque.test/")
    p.evaluate("db => { localStorage.clear(); localStorage.setItem('__DB', JSON.stringify(db)); }", DB)
    p.reload(); p.wait_for_timeout(1500)
    t = main(p)
    check("primera vez: ¿Dónde buscás? con las 5 zonas", "¿Dónde buscás?" in t and all(z in t for z in ["CABA","Buenos Aires","La Plata","Rosario","Funes","Ciudad Autónoma de Buenos Aires","GBA"]), t[:300].replace("\n"," | "))
    check("barra de pestañas oculta y sin vínculo en la cabecera", p.is_hidden("#tabbar") and "Busco en" not in hd(p))
    check("Listo deshabilitado sin zonas", p.is_disabled("[data-act=zListo]"))
    check("sin botón Cancelar la primera vez", p.query_selector("[data-act=zCancel]") is None)
    p.screenshot(path="/tmp/pt/41a-1-filtro.png", full_page=True)
    p.click("[data-zsel='CABA']"); p.wait_for_timeout(100)
    check("al marcar CABA: Buscar en CABA", "Buscar en CABA" in p.inner_text("[data-act=zListo]"))
    p.click("[data-act=zListo]"); p.wait_for_timeout(700)
    check("cabecera: Busco en: CABA", "Busco en: CABA" in hd(p), hd(p))
    db = dbq(p)
    check("guardado en usuarios/u1", db.get("usuarios/u1",{}).get("buscoEn")==["CABA"], db.get("usuarios/u1"))
    check("guardado en el navegador", p.evaluate("localStorage.getItem('toque_busco_u1')")=='["CABA"]')
    check("banda vieja: GBA Sur y GBA Norte → Buenos Aires", db["bandas/u1"]["zona"]=="Buenos Aires" and db["bandas/u1"]["shows"][0]["zona"]=="Buenos Aires", db["bandas/u1"]["zona"])
    p.screenshot(path="/tmp/pt/41a-2-cabecera.png")
    p.click("[data-tab=buscar]"); p.wait_for_timeout(500)
    t = main(p)
    check("Buscar: solo la de CABA", "Las Dos CABA" in t and "Los Tres Rosario" not in t and "Las Cuatro Viejas" not in t, t[:300].replace("\n"," | "))
    # 2) Cambiar desde el vínculo: dos zonas
    p.click("#hd [data-act=zonas]"); p.wait_for_timeout(300)
    check("el vínculo vuelve a la pantalla con CABA marcada y Cancelar", "¿Dónde buscás?" in main(p) and p.query_selector("[data-zsel='CABA'].on") and p.query_selector("[data-act=zCancel]"))
    p.click("[data-zsel='Rosario']"); p.click("[data-act=zListo]"); p.wait_for_timeout(500)
    check("cabecera: Busco en: 2 Zonas (v0.1.11)", "2 Zonas" in hd(p) and "Busco en" in hd(p), hd(p))
    t = main(p)
    check("vuelve a Buscar con la de Rosario también", "Los Tres Rosario" in t and "Las Dos CABA" in t and "tus 2 zonas" in t, t[:200].replace("\n"," | "))
    check("usuarios/u1 con las dos", dbq(p)["usuarios/u1"]["buscoEn"]==["CABA","Rosario"])
    p.click("[data-sheet=zona]"); p.wait_for_timeout(200)
    t = p.inner_text("#shin")
    check("hoja Zona: solo mis zonas y link a cambiarlas", "Cualquiera de mis zonas" in t and "Rosario" in t and "La Plata" not in t and "Cambiar mis zonas" in t, t.replace("\n"," | "))
    p.click("#ov"); p.wait_for_timeout(200)
    # 3) Fechas y Mejores locales
    p.click("[data-tab=fechas]"); p.wait_for_timeout(600)
    t = main(p)
    check("Fechas: la de CABA y la propia (Funes) sí; La Plata no", t.count("Se busca banda")>=1 and "La Plata" not in t and "Funes" in t and "CABA" in t, t[:400].replace("\n"," | "))
    p.click("[data-segfl=locales]"); p.wait_for_timeout(500)
    t = main(p)
    check("Mejores locales: Bar CABA sí, Bar Funes no", "Bar CABA" in t and "Bar Funes" not in t, t[:300].replace("\n"," | "))
    p.click("#hd [data-act=zonas]"); p.wait_for_timeout(200)
    p.click("[data-act=zTodas]"); p.wait_for_timeout(100)
    check("Todas marca las 5", len(p.query_selector_all("main .opt.on"))==5 and "Desmarcar todas" in main(p))
    p.click("[data-act=zTodas]"); p.wait_for_timeout(100)
    check("Desmarcar todas: Listo deshabilitado", len(p.query_selector_all("main .opt.on"))==0 and p.is_disabled("[data-act=zListo]"))
    p.click("[data-act=zCancel]"); p.wait_for_timeout(300)
    check("Cancelar deja 2 Zonas", "2 Zonas" in hd(p))
    # 4) Se recuerda al volver a entrar
    p.reload(); p.wait_for_timeout(1500)
    check("al volver a entrar no pregunta y sigue 2 Zonas", "¿Dónde buscás?" not in main(p) and "2 Zonas" in hd(p), hd(p))
    p.evaluate("localStorage.removeItem('toque_busco_u1')"); p.reload(); p.wait_for_timeout(1500)
    check("otro dispositivo (sin el navegador): lo toma de la cuenta", "2 Zonas" in hd(p))
    p.close()
    # 5) Reglas viejas + cuenta nueva: queda en el navegador y la banda arranca con la primera zona
    p = page_for(ctx, "u9", viejas=True); p.goto("https://toque.test/"); p.wait_for_timeout(1500)
    check("cuenta nueva: primero el filtro", "¿Dónde buscás?" in main(p))
    p.click("[data-zsel='Funes']"); p.click("[data-zsel='La Plata']"); p.click("[data-act=zListo]"); p.wait_for_timeout(600)
    check("sigue al alta de la banda", "Alta de tu banda" in main(p), main(p)[:150].replace("\n"," | "))
    check("con reglas viejas no se escribe usuarios/u9", "usuarios/u9" not in dbq(p))
    check("pero queda en el navegador (orden de la lista)", p.evaluate("localStorage.getItem('toque_busco_u9')")=='["La Plata","Funes"]')
    p.click("[data-act=altaSig]"); p.wait_for_timeout(300)
    check("Lo básico: zona = La Plata (primera elegida)", p.eval_on_selector("#bZ", "e=>e.value")=="La Plata")
    check("la lista del registro muestra el detalle", "La Plata (y alrededores)" in p.inner_text("#bZ"))
    p.reload(); p.wait_for_timeout(1500)
    check("al volver: no pregunta (lo toma del navegador)", "¿Dónde buscás?" not in main(p))
    p.close()
    # 6) Banda con zona "Interior": tiene que elegir una nueva
    p = page_for(ctx, "u4"); p.goto("https://toque.test/"); p.wait_for_timeout(1200)
    p.click("[data-zsel='CABA']"); p.click("[data-act=zListo]"); p.wait_for_timeout(500)
    p.click("[data-paso=basico]") if p.query_selector("[data-paso=basico]") else None; p.wait_for_timeout(400)
    sel = p.query_selector("#bZ")
    check("Interior: Lo básico pide elegir zona", sel is not None and "antes: Interior" in sel.inner_text() and sel.evaluate("e=>e.value")=="", main(p)[:200].replace("\n"," | "))
    check("la banda Interior no se pisó", dbq(p)["bandas/u4"]["zona"]=="Interior")
    p.close()
    # 7) Demo
    p = page_for(ctx, None); p.goto("https://toque.test/"); p.wait_for_timeout(800)
    p.evaluate("localStorage.setItem('toque_modo','demo')"); p.reload(); p.wait_for_timeout(800)
    check("demo: primero el filtro", "¿Dónde buscás?" in main(p))
    p.click("[data-zsel='La Plata']"); p.click("[data-act=zListo]"); p.wait_for_timeout(400)
    p.click("[data-tab=buscar]"); p.wait_for_timeout(300)
    t = main(p)
    check("demo: Busco en: La Plata y Buscar filtrado", "Busco en: La Plata" in hd(p) and "2 bandas" in t, t[:300].replace("\n"," | "))
    p.screenshot(path="/tmp/pt/41a-3-demo.png", full_page=True)
    p.reload(); p.wait_for_timeout(800)
    check("demo: se recuerda", "Busco en: La Plata" in hd(p))
    br.close()
check("sin errores de JavaScript", not errs, errs[:5])
print(f"\n{sum(res)}/{len(res)} OK")
