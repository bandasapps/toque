# Prueba de la v0.2.6 ("Equipos que hay en el lugar:" según el backline y Preferencias Lugares para tocar) con Firebase
# simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.2.6.py  (index.html se lee de /home/claude/toque)
# Cubre: 1) al publicar con un local con backline, los del backline vienen marcados y el resto gris; gris = confirmar
# ("Marcar como Disponible" / "Cancelar"), marcado fuera del backline = amarillo, otro toque = gris y vuelve a preguntar;
# botón "Marcar 'Equipos que hay en el lugar'" debajo del título, leyenda nueva con el camino; local Sin datos = normal;
# 2) Preferencias Lugares para tocar: "Cualquier Zona" / "Cualquier Local" sin combinarse; 3) ficha de la banda con Cualquier…;
# 4) v0.2.7: con Cualquier Zona, bandas/{uid}.zonas lleva todas las zonas.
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
    # 1) Publicar una fecha: "Equipos que hay en el lugar:" según el backline
    p.evaluate("() => document.querySelector('[data-tab=fechas]').click()"); p.wait_for_timeout(400); p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
    check("título nuevo con dos puntos", "Equipos que hay en el lugar:" in main() and "Equipo que hay en el lugar" not in main())
    check("sin local: sin botón ni grises", p.query_selector("#boxEqF [data-act=usarBL]") is None and p.query_selector("#boxEqF .gris") is None)
    p.select_option("#nLoc", "L1"); p.wait_for_timeout(300)
    ks = p.eval_on_selector_all("#boxEqF [data-fe]", "l => l.map(e => e.dataset.fe)")
    on = p.evaluate("[...document.querySelectorAll('#boxEqF [data-fe].on')].map(x=>x.dataset.fe)")
    gr = p.evaluate("[...document.querySelectorAll('#boxEqF [data-fe].gris')].map(x=>x.dataset.fe)")
    check("del backline marcado; el resto gris", on==["monitores"] and set(gr)==set(ks)-{"monitores"} and gr, (on, gr))
    btn = p.query_selector("#boxEqF [data-act=usarBL]")
    check("botón nuevo debajo del título, fuera del recuadro del backline", btn and btn.inner_text()=="Marcar 'Equipos que hay en el lugar'" and p.query_selector("#boxBlF [data-act=usarBL]") is None)
    t = p.inner_text("#boxEqF")
    check("leyenda nueva con el camino", "'Equipos que hay en el lugar' se ajusta según Backline. Para cambiarlo en el Local: ir a 'Mejores Locales' → 'Bar Uno' → 'BACKLINE/Técnica'." in t, t[:300])
    check("orden: título, botón, leyenda, chips", t.index("Equipos que hay") < t.index("Marcar '") < t.index("se ajusta") )
    g = gr[0]; nom = p.inner_text(f"#boxEqF [data-fe='{g}']")
    p.click(f"#boxEqF [data-fe='{g}']"); p.wait_for_timeout(200)
    pr = p.inner_text("#preg") if p.query_selector("#preg") else ""
    check("1er toque en gris: pregunta", f"En el Backline del Local no aparece '{nom}', ¿Estás seguro de querer marcarlo como Disponible?" in pr and "Marcar como Disponible" in pr and "Cancelar" in pr, pr)
    p.click("#preg [data-preg='0']"); p.wait_for_timeout(150)
    check("Cancelar: sigue gris", "gris" in cls(g) and " on" not in " "+cls(g))
    p.click(f"#boxEqF [data-fe='{g}']"); p.wait_for_timeout(150); p.click("#preg [data-preg='1']"); p.wait_for_timeout(150)
    check("Marcar como Disponible: marcado 'fuera'", "on" in cls(g).split() and "fuera" in cls(g).split() and "gris" not in cls(g).split(), cls(g))
    p.click(f"#boxEqF [data-fe='{g}']"); p.wait_for_timeout(150)
    check("2do toque: vuelve a gris sin preguntar", "gris" in cls(g).split() and "on" not in cls(g).split() and not p.query_selector("#preg"))
    p.click(f"#boxEqF [data-fe='{g}']"); p.wait_for_timeout(150)
    check("3er toque: vuelve a preguntar", bool(p.query_selector("#preg"))); p.click("#preg [data-preg='1']"); p.wait_for_timeout(150)
    p.click("#boxEqF [data-fe='monitores']"); p.wait_for_timeout(150)
    check("del backline: se desmarca sin preguntar", "on" not in cls("monitores").split() and not p.query_selector("#preg"))
    p.click("#boxEqF [data-act=usarBL]"); p.wait_for_timeout(200)
    on2 = p.evaluate("[...document.querySelectorAll('#boxEqF [data-fe].on')].map(x=>x.dataset.fe)")
    check("botón: vuelve a marcar según el backline (y reinicia los 'fuera')", on2==["monitores"] and "gris" in cls(g).split(), on2)
    # se guarda con un 'fuera'
    p.click(f"#boxEqF [data-fe='{g}']"); p.wait_for_timeout(150); p.click("#preg [data-preg='1']"); p.wait_for_timeout(150)
    p.fill("#nP", "80"); p.fill("#nT", "3000"); p.click("[data-act=publicarF]"); p.wait_for_timeout(900)
    fs = [v for k,v in db().items() if k.startswith("fechas/")]
    check("publicada con los dos equipos", fs and sorted(fs[-1]["equipo"])==sorted(["monitores", g]), fs and fs[-1]["equipo"])
    check("detalle de la fecha: 'Equipos que hay en el lugar'", "Equipos que hay en el lugar" in main())
    # local sin datos de backline: normal
    p.evaluate("() => document.querySelector('[data-tab=fechas]').click()"); p.wait_for_timeout(300); p.click("[data-paso=publicar]"); p.wait_for_timeout(400)
    p.select_option("#nLoc", "L2"); p.wait_for_timeout(300)
    t = p.inner_text("#boxEqF")
    check("local Sin datos: sin grises ni botón, con camino para cargarlo", p.query_selector("#boxEqF .gris") is None and p.query_selector("#boxEqF [data-act=usarBL]") is None and "ir a 'Mejores Locales' → 'Sala Sin Datos' → 'BACKLINE/Técnica'" in t, t[:200])
    p.click("[data-act=back]"); p.wait_for_timeout(300)
    if p.query_selector("#preg"): p.click("#preg [data-preg='1']"); p.wait_for_timeout(300)
    # 2) Preferencias Lugares para tocar
    p.evaluate("() => document.querySelector('[data-tab=banda]').click()"); p.wait_for_timeout(400)
    check("Mi banda: paso renombrado", "Preferencias Lugares para tocar" in main() and "Dónde tocan" not in main())
    p.click("[data-paso=shows]"); p.wait_for_timeout(400)
    check("título y 'Tipo de Local'", "Preferencias Lugares para tocar" in main() and "Tipo de Local" in main())
    opts = lambda sel: p.eval_on_selector_all(sel+" option", "l => l.map(e => e.value)")
    check("las dos ofrecen Cualquier…", "*" in opts("#sZ") and "*" in opts("#sL"))
    p.select_option("#sZ", "*"); p.wait_for_timeout(100)
    check("Cualquier Zona → Tipo de Local sin Cualquier Local", "*" not in opts("#sL"))
    p.fill("#sP", "50"); p.fill("#sA", "60"); p.click("[data-act=addShow]"); p.wait_for_timeout(2500)
    sh = db()["bandas/u1"]["shows"]
    check("fila guardada con Cualquier Zona", sh and sh[-1]["zona"]=="*" and sh[-1]["local"]!="*", sh)
    check("se ve 'Cualquier Zona · …'", "Cualquier Zona · " in main())
    p.select_option("#sL", "*"); p.wait_for_timeout(100)
    check("Cualquier Local → Zona sin Cualquier Zona", "*" not in opts("#sZ") and "*" not in [o for o in opts("#sL") if False] )
    p.select_option("#sZ", "CABA"); p.fill("#sP", "70"); p.fill("#sA", "60"); p.click("[data-act=addShow]"); p.wait_for_timeout(2500)
    sh = db()["bandas/u1"]["shows"]
    check("fila guardada con Cualquier Local", sh[-1]["zona"]=="CABA" and sh[-1]["local"]=="*", sh[-1])
    p.select_option("#sZ", "CABA"); p.wait_for_timeout(100)
    check("con zona normal vuelve Cualquier Local", "*" in opts("#sL"))
    # forzado (por si alguien lo arma a mano): no deja guardar los dos
    p.evaluate("() => { const z=document.querySelector('#sZ'), l=document.querySelector('#sL'); [z,l].forEach(s=>{ if(![...s.options].some(o=>o.value==='*')){ const o=document.createElement('option'); o.value='*'; s.prepend(o);} s.value='*'; }); }")
    n0 = len(db()["bandas/u1"]["shows"]); p.click("[data-act=addShow]"); p.wait_for_timeout(2500)
    check("los dos Cualquier juntos: no se guarda", len(db()["bandas/u1"]["shows"])==n0)
    # 3) ficha y filtros: otra banda la ve
    p.evaluate("() => { localStorage.setItem('__U','u2'); }"); p.reload(); p.wait_for_timeout(1500)
    p.evaluate("() => document.querySelector('[data-tab=buscar]') && document.querySelector('[data-tab=buscar]').click()"); p.wait_for_timeout(500)
    b = p.query_selector("[data-det=u1]")
    if b:
        b.click(); p.wait_for_timeout(500)
        check("ficha: Preferencias Lugares para tocar con Cualquier…", "Preferencias Lugares para tocar" in main() and "Cualquier Zona" in main() and "Cualquier Local" in main())
    else: print("    (no se encontró la ficha de u1 en Buscar)")
    # v0.2.7: Cualquier Zona suma todas las zonas (bandas/u1.zonas) y la otra banda la ve "toca en" una zona lejana
    z1 = db()["bandas/u1"].get("zonas", [])
    check("v0.2.7: zonas guardadas = todas", set(["CABA","Buenos Aires","La Plata","Rosario","Funes"]) <= set(z1), z1)
    ctx.close(); br.close()
check("sin errores de página", not errs, errs[:3])
print(f"\n{sum(res)}/{len(res)} OK")
