# Prueba de v0.1.1 (Etapa 5.1a: Fotos de la banda) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-fotos.py  (index.html se lee de /home/claude/toque)
# Cubre: ítem Fotos en Mi banda; subir una foto grande (se achica a 1080 px y queda liviana) en bandas/u1/fotos/f1; la primera
# queda Principal (fotoP); tope de 4 (de 5 elegidas se suben 3); archivo que no es imagen; marcar otra Principal; borrar la
# Principal (pasa a la primera); la ficha de la banda muestra la Principal a otra cuenta; reglas viejas (aviso); demo (queda
# en el navegador después de recargar y Restablecer la borra).
import io, json, random
from PIL import Image
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Los Uno"), "bandas/u2":banda("Los Otros")}
def img(w, h, ruido=True, fmt="JPEG"):
    random.seed(w*h)
    im = Image.effect_noise((w, h), 90).convert("RGB") if ruido else Image.new("RGB", (w, h), (200, 90, 40))
    b = io.BytesIO(); im.save(b, fmt, quality=95); return b.getvalue()
GRANDE = {"name":"grande.jpg", "mimeType":"image/jpeg", "buffer":img(3000, 2000)}
CHICAS = [{"name":f"c{i}.png", "mimeType":"image/png", "buffer":img(400+i*10, 600, False, "PNG")} for i in range(5)]
TXT = {"name":"nota.txt", "mimeType":"text/plain", "buffer":b"hola"}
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
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=localStorage.getItem('__RV')==='1'; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}'); localStorage.setItem('toque_busco_demo', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    db = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    def tab(t):
        for _ in range(4):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(500)
    def subir(files, espera=2500):
        p.set_input_files("#fotoIn", files); p.wait_for_timeout(espera)
    fotos = lambda: sorted(k.split("/")[-1] for k in db() if k.startswith("bandas/u1/fotos/"))
    # --- Mi banda → Fotos
    tab("banda")
    check("Mi banda tiene el ítem Fotos (opcional, sin Principal)", "Para tu ficha y las publicaciones" in p.inner_text("[data-paso=fotos]"))
    check("el progreso sigue siendo de 5 pasos", "de 5 pasos" in p.inner_text("main .lead") or "completo" in p.inner_text("main .lead"))
    p.click("[data-paso=fotos]"); p.wait_for_timeout(600)
    check("Fotos vacío con Subir fotos", "Todavía no subiste fotos" in p.inner_text("#main") and p.is_visible("[data-act=fotoElegir]"))
    subir([GRANDE], 3500)
    d = db().get("bandas/u1/fotos/f1", {})
    check("la foto grande se sube achicada (1080×720) y liviana", d.get("w")==1080 and d.get("h")==720 and 0 < len(d.get("d","")) <= 900000 and d["d"].startswith("data:image/jpeg"), [d.get("w"), d.get("h"), len(d.get("d",""))])
    check("tiene hora de subida", bool(d.get("subida")))
    p.wait_for_timeout(1000)
    check("la primera queda como Principal (fotoP f1)", db()["bandas/u1"].get("fotoP")=="f1", db()["bandas/u1"].get("fotoP"))
    check("se ve con la marca ★ Principal", "★ Principal" in p.inner_text("[data-foto=f1]"))
    # --- tope de 4
    subir(CHICAS, 4000)
    check("de 5 elegidas se suben 3 (tope 4)", fotos()==["f1","f2","f3","f4"], [fotos(), toast()])
    check("aviso del tope", "tope" in toast(), toast())
    check("sin botón Subir y con aviso de tope", not p.query_selector("[data-act=fotoElegir]") and "Llegaste al tope" in p.inner_text("#main"))
    # --- otra Principal
    p.click("[data-foto=f3] [data-act=fotoPri]"); p.wait_for_timeout(1300)
    check("marcar otra Principal guarda fotoP f3", db()["bandas/u1"].get("fotoP")=="f3" and "★ Principal" in p.inner_text("[data-foto=f3]"), db()["bandas/u1"].get("fotoP"))
    # --- borrar la Principal (dos toques)
    p.click("[data-foto=f3] [data-act=fotoBorrar]"); p.wait_for_timeout(200)
    check("borrar pide confirmación", "¿Seguro?" in p.inner_text("[data-foto=f3]") and "f3" in fotos())
    p.click("[data-foto=f3] [data-act=fotoBorrar]"); p.wait_for_timeout(1400)
    check("borrada: sale de la base y la Principal pasa a la primera (f1)", fotos()==["f1","f2","f4"] and db()["bandas/u1"].get("fotoP")=="f1", [fotos(), db()["bandas/u1"].get("fotoP")])
    # --- no imagen
    subir([TXT], 1500)
    check("un archivo que no es imagen avisa y no se sube", "No se pudo leer" in toast() and fotos()==["f1","f2","f4"], toast())
    # --- después de recargar: siguen
    p.reload(); p.wait_for_timeout(1500); tab("banda")
    check("Mi banda: Con foto Principal", "Con foto Principal" in p.inner_text("[data-paso=fotos]"))
    p.click("[data-paso=fotos]"); p.wait_for_timeout(800)
    check("al volver se cargan las 3 fotos", len(p.query_selector_all("[data-foto]"))==3)
    p.click("#main [data-act=back]"); p.wait_for_timeout(400)
    check("Listo vuelve a Mi banda", p.is_visible("[data-paso=fotos]"))
    # --- otra cuenta ve la Principal en la ficha
    p.evaluate("localStorage.setItem('__U','u2')"); p.reload(); p.wait_for_timeout(1600)
    tab("buscar"); p.wait_for_timeout(600)
    if p.query_selector("main [data-det=u1]"): p.click("main [data-det=u1]")
    p.wait_for_timeout(900)
    src = p.evaluate("(document.querySelector('.fotoH img')||{}).src||''")
    check("la ficha de Los Uno muestra su Principal a u2", src.startswith("data:image/jpeg") and src==db()["bandas/u1/fotos/f1"]["d"], len(src))
    check("u2 no puede subir fotos a u1 (mock de reglas)", p.evaluate("""async()=>{ const F = await import('https://mock.test/firebase-firestore.js'); try{ await F.setDoc(F.doc({}, 'bandas','u1','fotos','f2'), {d:'data:image/jpeg;base64,AA', w:1, h:1, subida:F.serverTimestamp()}); return false; }catch(e){ return e.code==='permission-denied'; } }"""))
    # --- reglas viejas
    p.evaluate("localStorage.setItem('__U','u1'); localStorage.setItem('__RV','1')"); p.reload(); p.wait_for_timeout(1600)
    tab("banda"); p.click("[data-paso=fotos]"); p.wait_for_timeout(800)
    t = p.inner_text("#main")
    check("con reglas viejas: aviso de reglas y reintentar", "Reglas de Firebase desactualizadas" in t and p.is_visible("[data-act=fotosRe]"), t[:200].replace("\n"," | "))
    p.evaluate("localStorage.removeItem('__RV')")
    # --- demo
    p.evaluate("localStorage.setItem('toque_modo','demo')"); p.reload(); p.wait_for_timeout(1200)
    tab("banda"); p.click("[data-paso=fotos]"); p.wait_for_timeout(500)
    subir([CHICAS[0]], 2000)
    check("demo: la foto se guarda en el navegador", p.evaluate("Object.values(JSON.parse(localStorage.getItem('toque_fotos_demo')||'{}')).flat().length")==1, toast())
    p.reload(); p.wait_for_timeout(1000); tab("banda")
    check("demo: después de recargar sigue con Principal", "Con foto Principal" in p.inner_text("[data-paso=fotos]"))
    p.click("[data-paso=fotos]"); p.wait_for_timeout(400)
    check("demo: se ve la foto", len(p.query_selector_all("[data-foto]"))==1)
    tab("buscar"); p.click("main [data-act=reset]"); p.click("main [data-act=reset]"); p.wait_for_timeout(500)
    check("demo: Restablecer borra las fotos", p.evaluate("localStorage.getItem('toque_fotos_demo')") is None)
    check("sin errores de página", not errs, errs[:3])
    br.close()
print(f"\n{sum(res)} de {len(res)} controles bien")
