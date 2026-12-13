# Prueba de v0.6.3 (Promocionar Banda arriba en Mi banda) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.6.3.py
# Cubre: al entrar a Mi banda, el botón naranja Promocionar Banda está arriba (antes de los pasos), abre la hoja de
# Promocionar con la propia banda; sigue también en Así nos ven.
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n): return {"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "bio":"", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Los Uno"), "bandas/u3":banda("Los Tres")}
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra)[:200] if extra else ""))
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860}); ctx.route("**/*", route)
    p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID='u3'; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_busco_u3', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(2000)
    p.click("[data-tab=banda]"); p.wait_for_timeout(800)
    btn = p.query_selector("#main [data-act=prAbrir]")
    check("Mi banda: Promocionar Banda visible al entrar", btn and btn.is_visible())
    orden = p.evaluate("(()=>{ const m = document.querySelector('#main'), b = m.querySelector('[data-act=prAbrir]'), s = m.querySelector('[data-paso]'); return b && s && (b.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING) ? 1 : 0; })()")
    check("está arriba, antes de los pasos", orden == 1)
    y = p.evaluate("document.querySelector('#main [data-act=prAbrir]').getBoundingClientRect().top")
    check("se ve sin desplazarse", y < 400, y)
    p.screenshot(path="/tmp/pt/v063-mibanda.png")
    p.click("#main [data-act=prAbrir]"); p.wait_for_timeout(1200)
    check("abre la hoja de Promocionar con la propia banda", p.query_selector("#prHoja") and "Los Tres" in p.inner_text("#prHoja"))
    p.keyboard.press("Escape"); p.evaluate("document.querySelector('[data-act=cerrar]') && document.querySelector('[data-act=cerrar]').click()"); p.wait_for_timeout(400)
    check("sin errores de JavaScript", not errs, errs)
    br.close()
print(f"{sum(res)}/{len(res)} OK")
