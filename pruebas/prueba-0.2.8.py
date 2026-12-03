# Prueba de la v0.2.8 (chips grises de "Equipos que hay en el lugar:" con relleno gris y letra blanca) con Firebase
# simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.2.8.py  (index.html se lee de /home/claude/toque)
# Cubre: gris (no figura en el Backline) = fondo gris y letra blanca; sin marcar (figura) = sin relleno; marcado = naranja;
# "fuera" = amarillo; leyenda con el mismo gris; el comportamiento de los toques es el de la v0.2.6 (ver prueba-0.2.6.py).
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
      "locales/L1":LOCAL("Bar Uno", bl=[{"k":"monitores","n":2,"d":""}], blE="si", blN="", blP="b"), "locales/L2":LOCAL("Sala Sin Datos")}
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
    cls = lambda k: p.get_attribute(f"#boxEqF [data-fe='{k}']", "class") or ""
    est = lambda sel: p.eval_on_selector(sel, "e => { const c = getComputedStyle(e); return [c.backgroundColor, c.color, c.opacity]; }")
    p.evaluate("() => document.querySelector('[data-tab=fechas]').click()"); p.wait_for_timeout(400); p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
    p.select_option("#nLoc", "L1"); p.wait_for_timeout(300)
    gr = p.evaluate("[...document.querySelectorAll('#boxEqF [data-fe].gris')].map(x=>x.dataset.fe)")
    g = gr[0]; bg, col, op = est(f"#boxEqF [data-fe='{g}']")
    check("gris: fondo gris (#6d6358) y letra blanca, sin transparencia", bg=="rgb(109, 99, 88)" and col=="rgb(255, 255, 255)" and op=="1", (bg, col, op))
    p.click("#boxEqF [data-fe=monitores]"); p.wait_for_timeout(150)   # del backline: se desmarca sin preguntar
    bg2, col2, _ = est("#boxEqF [data-fe=monitores]")
    check("figura en el Backline pero sin marcar: sin relleno", bg2 in ("rgba(0, 0, 0, 0)", "transparent") and col2 != "rgb(255, 255, 255)", (bg2, col2))
    check("se distinguen por el relleno", bg != bg2)
    p.click("#boxEqF [data-fe=monitores]"); p.wait_for_timeout(150)
    check("marcado: sigue naranja", "on" in cls("monitores").split() and est("#boxEqF [data-fe=monitores]")[0]=="rgb(51, 34, 26)")
    p.click(f"#boxEqF [data-fe='{g}']"); p.wait_for_timeout(150); p.click("#preg [data-preg='1']"); p.wait_for_timeout(150)
    check("gris → Marcar como Disponible: amarillo (como antes)", "fuera" in cls(g).split() and est(f"#boxEqF [data-fe='{g}']")[0]=="rgb(58, 44, 21)")
    p.click(f"#boxEqF [data-fe='{g}']"); p.wait_for_timeout(150)
    check("otro toque: vuelve a gris relleno", "gris" in cls(g).split() and est(f"#boxEqF [data-fe='{g}']")[:2]==["rgb(109, 99, 88)", "rgb(255, 255, 255)"])
    lg = est("#boxEqF .eqley .chip.gris")
    check("leyenda: 'Gris' con el mismo relleno", lg[:2]==["rgb(109, 99, 88)", "rgb(255, 255, 255)"], lg)
    p.click("#boxEqF [data-fe=monitores]"); p.wait_for_timeout(150)   # para la captura: uno sin marcar (figura) al lado de los grises
    p.locator("#boxEqF").screenshot(path="/tmp/pt/v0.2.8.png")
    ctx.close(); br.close()
check("sin errores de página", not errs, errs[:3])
print(f"\n{sum(res)}/{len(res)} OK")
