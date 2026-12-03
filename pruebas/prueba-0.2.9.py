# Prueba de la v0.2.9 ("Equipos que hay en el lugar:" en dos subsecciones, gris oscuro y naranja lleno) con Firebase
# simulado (reemplaza a prueba-0.2.8.py). Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.2.9.py  (index.html se lee de /home/claude/toque)
# Cubre: colores (naranja lleno, borde naranja, gris oscuro con letra blanca apagada, amarillo, leyenda); "Hay en el lugar (N)"
# arriba y "No hay en el lugar (N)" abajo, cada una en el orden del catálogo; tocar mueve el chip de subsección y lo resalta;
# gris = confirmar como antes; botón Marcar; local Sin datos; nada se guarda hasta Publicar. Toques: ver también prueba-0.2.6.py.
# v0.2.10: naranja #d46c3c, títulos 16 px en negrita, cada bloque en su recuadro (Hay sólido naranja, No hay punteado gris),
# referencias una por línea y separadas del último bloque. v0.2.11: letra de los naranjas en 600; Nota crece hacia abajo al escribir.
import json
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
    est = lambda sel: p.eval_on_selector(sel, "e => { const c = getComputedStyle(e); return [c.backgroundColor, c.color]; }")
    sec = lambda: p.evaluate("""() => { const r = {}; let h = null; document.querySelectorAll('#boxEqF .eqsh, #boxEqF [data-fe]').forEach(e => {
        if(e.classList.contains('eqsh')){ h = e.classList.contains('hay') ? 'hay' : 'no'; r[h] = {t:e.textContent, k:[]}; } else r[h].k.push(e.dataset.fe); }); return r; }""")
    enOrden = lambda l: l == [k for k in orden if k in l]
    p.evaluate("() => document.querySelector('[data-tab=fechas]').click()"); p.wait_for_timeout(400); p.click("[data-paso=publicar]"); p.wait_for_timeout(500)
    db0 = json.dumps(db(), sort_keys=True)
    p.select_option("#nLoc", "L2"); p.wait_for_timeout(300)
    orden = sec()["no"]["k"]   # local Sin datos, nada marcado: la lista completa en el orden del catálogo
    p.select_option("#nLoc", "L1"); p.wait_for_timeout(300)
    s1 = sec()
    check("subsecciones: Hay (1) arriba con Monitores, No hay abajo", s1["hay"]["t"]=="Hay en el lugar (1)" and s1["hay"]["k"]==["monitores"] and s1["no"]["t"]==f"No hay en el lugar ({len(s1['no']['k'])})", s1)
    check("No hay en el orden del catálogo", enOrden(s1["no"]["k"]), s1["no"]["k"])
    g = s1["no"]["k"][0]
    check("gris: #3a332d con letra #d6cdc2", est(f"#boxEqF [data-fe='{g}']")==["rgb(58, 51, 45)", "rgb(214, 205, 194)"], est(f"#boxEqF [data-fe='{g}']"))
    fw = p.eval_on_selector("#boxEqF [data-fe=monitores]", "e => getComputedStyle(e).fontWeight")
    check("v0.2.11: letra de los naranjas en semi-negrita (600)", fw=="600", fw)
    fw2 = p.eval_on_selector(f"#boxEqF [data-fe='{g}']", "e => getComputedStyle(e).fontWeight")
    check("v0.2.11: los grises siguen normales (400)", fw2=="400", fw2)
    check("Hay: naranja lleno con letra oscura", est("#boxEqF [data-fe=monitores]")==["rgb(212, 108, 60)", "rgb(26, 16, 10)"], est("#boxEqF [data-fe=monitores]"))
    p.click("#boxEqF [data-fe=monitores]"); p.wait_for_timeout(300)
    s2 = sec()
    check("desmarcar del Backline: baja a No hay, sin preguntar", s2["hay"]["k"]==[] and "monitores" in s2["no"]["k"] and not p.query_selector("#preg") and enOrden(s2["no"]["k"]), s2)
    check("se resalta el chip movido", "eqmov" in cls("monitores").split())
    check("Hay vacío: aviso para tocar abajo", "Tocá abajo los equipos que hay en el lugar." in p.inner_text("#boxEqF"))
    check("del Backline sin marcar: borde naranja, sin relleno", "eqbx" in cls("monitores").split() and est("#boxEqF [data-fe=monitores]")==["rgba(0, 0, 0, 0)", "rgb(255, 159, 110)"])
    p.click("#boxEqF [data-fe=monitores]"); p.wait_for_timeout(300)
    check("volver a marcar: sube a Hay", sec()["hay"]["k"]==["monitores"])
    p.click(f"#boxEqF [data-fe='{g}']"); p.wait_for_timeout(200)
    check("gris: sigue preguntando", bool(p.query_selector("#preg")))
    p.click("#preg [data-preg='0']"); p.wait_for_timeout(200)
    check("Cancelar: queda en No hay, gris", g in sec()["no"]["k"] and "gris" in cls(g).split())
    p.click(f"#boxEqF [data-fe='{g}']"); p.wait_for_timeout(200); p.click("#preg [data-preg='1']"); p.wait_for_timeout(300)
    s3 = sec(); p.wait_for_timeout(900); p.locator("#boxEqF").screenshot(path="/tmp/pt/v0.2.9-hay.png")
    check("Marcar como Disponible: sube a Hay en orden, amarillo", g in s3["hay"]["k"] and enOrden(s3["hay"]["k"]) and "fuera" in cls(g).split() and est(f"#boxEqF [data-fe='{g}']")[0]=="rgb(58, 44, 21)", s3["hay"])
    p.click(f"#boxEqF [data-fe='{g}']"); p.wait_for_timeout(300)
    check("otro toque: baja a No hay, gris, sin preguntar", g in sec()["no"]["k"] and "gris" in cls(g).split() and not p.query_selector("#preg"))
    bk = p.evaluate("""() => [...document.querySelectorAll('#boxEqF .eqbk')].map(e => { const c = getComputedStyle(e); return [e.className, c.borderTopStyle, c.borderTopWidth]; })""")
    check("v0.2.10: dos recuadros (Hay sólido, No hay punteado)", bk==[["eqbk hay","solid","1px"],["eqbk no","dashed","1px"]], bk)
    ti = p.eval_on_selector("#boxEqF .eqsh", "e => [getComputedStyle(e).fontSize, getComputedStyle(e).fontWeight]")
    check("v0.2.10: títulos 16 px en negrita", ti==["16px","600"], ti)
    ly = p.evaluate("""() => { const l = document.querySelector('#boxEqF .eqley'), b = [...document.querySelectorAll('#boxEqF .eqbk')].pop();
        return [l.children.length, new Set([...l.children].map(x => Math.round(x.getBoundingClientRect().top))).size, Math.round(l.getBoundingClientRect().top - b.getBoundingClientRect().bottom)]; }""")
    check("v0.2.10: 4 referencias, una por línea, separadas del bloque", ly[0]==4 and ly[1]==4 and ly[2]>=16, ly)
    lg = est("#boxEqF .eqley .chip.gris")
    check("leyenda con los 4 estilos", lg==["rgb(58, 51, 45)", "rgb(214, 205, 194)"] and p.query_selector("#boxEqF .eqley .chip.eqbx") is not None, lg)
    check("nada se guarda mientras se marca", json.dumps(db(), sort_keys=True)==db0)
    p.click(f"#boxEqF [data-fe='{s3['no']['k'][-1]}']"); p.wait_for_timeout(200); p.click("#preg [data-preg='1']"); p.wait_for_timeout(200)
    p.click("#boxEqF [data-act=usarBL]"); p.wait_for_timeout(300)
    check("botón Marcar: vuelve al Backline", sec()["hay"]["k"]==["monitores"])
    p.click("#boxEqF [data-fe=monitores]"); p.wait_for_timeout(300)
    p.locator("#boxEqF").screenshot(path="/tmp/pt/v0.2.9.png")
    p.click("#boxEqF [data-fe=monitores]"); p.wait_for_timeout(200)
    nn = lambda: p.eval_on_selector("#nNo", "e => [e.tagName, Math.round(e.getBoundingClientRect().height), Math.round(e.getBoundingClientRect().width), e.scrollWidth <= e.clientWidth, e.value]")
    n0 = nn(); p.click("#nNo"); p.keyboard.type("Traer cables de repuesto y llegar temprano para la prueba de sonido con todas las bandas de la grilla")
    n1 = nn()
    check("v0.2.11: Nota es un campo que crece hacia abajo sin pasarse del ancho", n0[0]=="TEXTAREA" and n1[1] > n0[1] + 15 and n1[2]==n0[2] and n1[3], (n0[:4], n1[:4]))
    p.keyboard.press("Enter"); p.keyboard.type(" fin")
    check("v0.2.11: Enter no corta la línea", "\n" not in nn()[4] and nn()[4].endswith(" fin"), nn()[4][-20:])
    p.select_option("#nLoc", "L2"); p.wait_for_timeout(300)
    s4 = sec()
    check("Sin datos: conserva lo marcado (como antes), sin grises ni bordes naranjas", s4["hay"]["k"]==["monitores"] and p.query_selector("#boxEqF .gris, #boxEqF .eqbx") is None and len(s4["no"]["k"])==len(orden)-1, s4)
    p.click(f"#boxEqF [data-fe='{orden[1]}']"); p.wait_for_timeout(300)
    check("Sin datos: tocar sube a Hay sin preguntar, en orden", set(sec()["hay"]["k"])=={orden[1],"monitores"} and enOrden(sec()["hay"]["k"]) and not p.query_selector("#preg"))
    ctx.close(); br.close()
check("sin errores de página", not errs, errs[:3])
print(f"\n{sum(res)}/{len(res)} OK")
