# Prueba de la v0.3.3 (tanda 2 del pedido del 2026-12-04 noche) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.3.3.py  (index.html se lee de /home/claude/toque)
# Cubre: Fotos con botones Visible / Ver debajo de los de antes; Visible pregunta antes de Ocultar (Cancelar no cambia);
# Oculta vuelve directo a Visible; fotoOc en bandas/u1 (y se borra el campo si no queda ninguna); Ver a todo el ancho,
# se cierra tocando y con Atrás; Tu cuenta: tocar la foto la agranda con "Ir a Fotos en [Mi Banda]" debajo (fuera de la
# foto); la ficha de otra banda muestra al pie las demás fotos Visibles (no la Principal ni las Ocultas) y se agrandan;
# Principal Oculta → no va arriba; banda sin otras fotos → sin "Más fotos"; borrar una Oculta la saca de fotoOc;
# reglas simuladas rechazan un fotoOc inválido; demo.
import io, json, random
from PIL import Image
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, z="CABA", **kw):
    d = {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p2", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(kw); return d
def foto(c):
    im = Image.new("RGB", (600, 400), c); b = io.BytesIO(); im.save(b, "JPEG", quality=80)
    import base64; return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
F1, F2, F3, F9 = foto((200,90,40)), foto((40,120,200)), foto((60,180,90)), foto((180,180,40))
fd = lambda d: {"d":d, "w":600, "h":400, "subida":{"__ts":1}}
DB = {"bandas/u1":banda("Los Uno", fotoP="f1"), "bandas/u1/fotos/f1":fd(F1), "bandas/u1/fotos/f2":fd(F2), "bandas/u1/fotos/f3":fd(F3),
      "bandas/u2":banda("Los Otros"), "bandas/u3":banda("Solo Principal", fotoP="f1"), "bandas/u3/fotos/f1":fd(F9)}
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
    ctx = br.new_context(viewport={"width":400,"height":860}); ctx.route("**/*", route)
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}'); localStorage.setItem('toque_busco_demo', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1600)
    db = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    dlg = lambda: p.evaluate("!!document.querySelector('dialog.vfoto[open]')")
    def tab(t):
        for _ in range(4):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(500)
    def como(u):
        p.evaluate(f"localStorage.setItem('__U','{u}')"); p.reload(); p.wait_for_timeout(1700)
    def ficha(bid):
        tab("buscar"); p.wait_for_timeout(500)
        p.click(f"main [data-det={bid}]"); p.wait_for_timeout(1200)
    # --- 1) Fotos: botones nuevos
    tab("banda"); p.click("[data-paso=fotos]"); p.wait_for_timeout(900)
    g = p.evaluate("""() => { const f = document.querySelector('[data-foto=f2]'); if(!f) return null; const fs = f.querySelectorAll('.facts');
      const r = x => x.getBoundingClientRect(); return {n: fs.length, b1: fs[0].innerText, b2: fs[1] ? fs[1].innerText : '', abajo: fs[1] ? r(fs[1]).top >= r(fs[0]).bottom - 1 : false}; }""")
    check("cada foto tiene Visible y Ver debajo de los botones de antes", g and g["n"]==2 and "Borrar" in g["b1"] and "Visible" in g["b2"] and "Ver" in g["b2"] and g["abajo"], g)
    check("la Principal también tiene Visible y Ver", "Visible" in p.inner_text("[data-foto=f1]") and "Ver" in p.inner_text("[data-foto=f1]"))
    # --- 2) Visible → pregunta
    p.click("[data-foto=f2] [data-act=fotoVis]"); p.wait_for_timeout(300)
    check("Visible pregunta si la quiere Ocultar", p.is_visible("#preg") and "¿Ocultar esta foto?" in p.inner_text("#preg"), p.inner_text("#preg") if p.is_visible("#preg") else "")
    p.click("#preg [data-preg='0']"); p.wait_for_timeout(300)
    check("Cancelar: sigue Visible", "Visible" in p.inner_text("[data-foto=f2] [data-act=fotoVis]") and not p.query_selector("#preg"))
    p.click("[data-foto=f2] [data-act=fotoVis]"); p.wait_for_timeout(300); p.click("#preg [data-preg='1']"); p.wait_for_timeout(1600)
    check("Ocultar: el botón pasa a Oculta y la foto se marca", p.inner_text("[data-foto=f2] [data-act=fotoVis]").strip()=="Oculta" and "oc" in p.get_attribute("[data-foto=f2]", "class"))
    check("se guarda fotoOc ['f2'] en bandas/u1", db()["bandas/u1"].get("fotoOc")==["f2"], db()["bandas/u1"].get("fotoOc"))
    # --- 3) Oculta → Visible directo
    p.click("[data-foto=f2] [data-act=fotoVis]"); p.wait_for_timeout(1600)
    check("Oculta pasa directo a Visible (sin preguntar)", not p.query_selector("#preg") and p.inner_text("[data-foto=f2] [data-act=fotoVis]").strip()=="Visible")
    check("sin Ocultas, el campo fotoOc se borra", "fotoOc" not in db()["bandas/u1"], db()["bandas/u1"].get("fotoOc"))
    # dejamos f3 Oculta para la ficha
    p.click("[data-foto=f3] [data-act=fotoVis]"); p.wait_for_timeout(300); p.click("#preg [data-preg='1']"); p.wait_for_timeout(1600)
    check("se reinicia la secuencia: f3 Oculta", db()["bandas/u1"].get("fotoOc")==["f3"], db()["bandas/u1"].get("fotoOc"))
    # --- 4) Ver
    p.click("[data-foto=f1] [data-act=fotoVer]"); p.wait_for_timeout(500)
    v = p.evaluate("""() => { const i = document.querySelector('dialog.vfoto[open] img'); return i ? {w: i.getBoundingClientRect().width, vw: innerWidth, src: i.src.slice(0,40)} : null; }""")
    check("Ver: la foto a todo el ancho de la pantalla", v and abs(v["w"] - v["vw"]) <= 1, v)
    p.screenshot(path="/tmp/pt/033-ver.png")
    p.mouse.click(200, 120); p.wait_for_timeout(400)
    check("tocar cualquier parte la cierra y vuelve a Fotos", not dlg() and p.is_visible("[data-foto=f1]"))
    p.click("[data-foto=f2] [data-act=fotoVer]"); p.wait_for_timeout(400)
    p.evaluate("history.back()"); p.wait_for_timeout(500)
    check("Atrás también la cierra (sigue en Fotos)", not dlg() and p.is_visible("[data-foto=f1]"))
    p.screenshot(path="/tmp/pt/033-fotos.png", full_page=True)
    # --- 5) Tu cuenta
    p.click("#main [data-act=back]"); p.wait_for_timeout(400)
    p.click("[data-act=quien]"); p.wait_for_timeout(700)
    check("Tu cuenta con la miniatura", p.is_visible("#shin .cuFoto img"))
    p.click("#shin .cuFoto"); p.wait_for_timeout(500)
    v = p.evaluate("""() => { const d = document.querySelector('dialog.vfoto[open]'); if(!d) return null; const i = d.querySelector('img'), a = d.querySelector('.vf-ir'), r = x => x.getBoundingClientRect();
      return {w: r(i).width, vw: innerWidth, a: a ? a.innerText : '', fuera: a ? r(a).top >= r(i).bottom : false}; }""")
    check("tocar la foto la agranda", v and abs(v["w"] - v["vw"]) <= 1, v)
    check("debajo, fuera de la foto: Ir a Fotos en [Mi Banda]", v and v["a"]=="Ir a Fotos en [Mi Banda]" and v["fuera"], v)
    p.screenshot(path="/tmp/pt/033-cuenta.png")
    p.mouse.click(200, 60); p.wait_for_timeout(400)
    check("tocar fuera del vínculo la cierra (queda Tu cuenta)", not dlg() and p.is_visible("#shin .cuFoto"))
    p.click("#shin .cuFoto"); p.wait_for_timeout(400); p.click("dialog.vfoto .vf-ir"); p.wait_for_timeout(900)
    check("el vínculo lleva a Mi banda → Fotos", not dlg() and p.is_visible("[data-foto=f1]") and not p.evaluate("document.querySelector('#sheet').classList.contains('on')"))
    p.evaluate("history.back()"); p.wait_for_timeout(500)
    check("Atrás desde ahí vuelve a Mi banda", p.is_visible("[data-paso=fotos]"))
    # --- 6) Ficha de otra banda
    como("u2"); ficha("u1"); p.wait_for_timeout(800)
    f = p.evaluate("""() => { const s = document.querySelector('.fpSec'); const ims = s ? [...s.querySelectorAll('img')].map(i=>i.src) : [];
      const top = document.querySelector('.fotoH img'); const secs = [...document.querySelectorAll('#main .sec')];
      return {h: s ? s.querySelector('h2').innerText : '', ims, top: top ? top.src : '', ult: secs.length ? secs[secs.length-1].classList.contains('fpSec') : false}; }""")
    check("arriba sigue la Principal", f["top"]==F1)
    check("al pie: 'Más fotos' solo con la Visible que no es Principal (f2; no f3 Oculta)", f["h"]=="Más fotos" and f["ims"]==[F2], [f["h"], len(f["ims"])])
    check("'Más fotos' va al pie de la ficha", f["ult"])
    p.screenshot(path="/tmp/pt/033-ficha.png", full_page=True)
    p.click(".fpSec .fpie"); p.wait_for_timeout(400)
    check("tocar una foto del pie la agranda", dlg() and p.evaluate("document.querySelector('dialog.vfoto img').src")==F2)
    p.mouse.click(200, 120); p.wait_for_timeout(300)
    lec = [k for k in p.evaluate("Object.keys(FOTO1||{})") ] if p.evaluate("typeof FOTO1!=='undefined'") else []
    # --- 7) banda con solo la Principal: sin Más fotos
    tab("buscar"); ficha("u3"); p.wait_for_timeout(900)
    check("banda sin otras fotos: sin 'Más fotos'", p.is_visible(".fotoH img") and not p.query_selector(".fpSec"))
    # --- 8) Principal Oculta
    como("u1"); tab("banda"); p.click("[data-paso=fotos]"); p.wait_for_timeout(800)
    p.click("[data-foto=f1] [data-act=fotoVis]"); p.wait_for_timeout(300)
    check("al ocultar la Principal avisa que se sigue usando en las publicaciones", "publicaciones" in p.inner_text("#preg"))
    p.click("#preg [data-preg='1']"); p.wait_for_timeout(1600)
    check("fotoOc con f1 y f3", sorted(db()["bandas/u1"].get("fotoOc", []))==["f1","f3"], db()["bandas/u1"].get("fotoOc"))
    # borrar una Oculta (f3) → sale de fotoOc
    p.click("[data-foto=f3] [data-act=fotoBorrar]"); p.wait_for_timeout(200); p.click("[data-foto=f3] [data-act=fotoBorrar]"); p.wait_for_timeout(1700)
    check("borrar una Oculta la saca de fotoOc", db()["bandas/u1"].get("fotoOc")==["f1"] and "bandas/u1/fotos/f3" not in db(), db()["bandas/u1"].get("fotoOc"))
    como("u2"); ficha("u1"); p.wait_for_timeout(900)
    f = p.evaluate("""() => ({top: !!document.querySelector('.fotoH'), ims: [...document.querySelectorAll('.fpSec img')].map(i=>i.src)})""")
    check("Principal Oculta: no va arriba de la ficha; al pie sigue f2", not f["top"] and f["ims"]==[F2], [f["top"], len(f["ims"])])
    # --- 9) regla simulada
    bad = p.evaluate("""async()=>{ const F = await import('https://mock.test/firebase-firestore.js'); try{ await F.setDoc(F.doc({}, 'bandas','u2'), {fotoOc:['f9']}, {merge:true}); return 'pasó'; }catch(e){ return e.code; } }""")
    check("regla: fotoOc con un id inválido se rechaza", bad=="permission-denied", bad)
    # --- 10) demo
    p.evaluate("localStorage.setItem('toque_modo','demo')"); p.reload(); p.wait_for_timeout(1200)
    tab("banda"); p.click("[data-paso=fotos]"); p.wait_for_timeout(500)
    p.set_input_files("#fotoIn", [{"name":"a.jpg","mimeType":"image/jpeg","buffer":io.BytesIO(__import__('base64').b64decode(F1.split(',')[1])).getvalue()}]); p.wait_for_timeout(2000)
    p.click("[data-act=fotoVis]"); p.wait_for_timeout(300); p.click("#preg [data-preg='1']"); p.wait_for_timeout(600)
    p.reload(); p.wait_for_timeout(1000); tab("banda"); p.click("[data-paso=fotos]"); p.wait_for_timeout(500)
    check("demo: Oculta queda después de recargar", p.inner_text("[data-act=fotoVis]").strip()=="Oculta")
    check("sin errores de página", not errs, errs[:3])
    br.close()
print(f"\n{sum(res)} de {len(res)} controles bien")
