# Prueba de v0.6.6 (Cambiar link de un tema, con el link actual editable y la "x" para borrarlo) con Firebase simulado. Uso:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.6.6.py
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
L1 = "https://www.youtube.com/watch?v=aaaaaaaaaaa"
def banda(n, links): return {"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":links, "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "bio":"", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
DB = {"bandas/u3":banda("Los Tres", [{"url":L1, "titulo":"Tema uno"}])}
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
    p.click("[data-paso=links]"); p.wait_for_timeout(600)
    b = p.query_selector("[data-lkrep='0']")
    check("botón dice Cambiar link", b and b.inner_text().strip() == "Cambiar link", b and b.inner_text())
    b.click(); p.wait_for_timeout(400)
    check("el campo trae el link actual", p.input_value("#lU") == L1, p.input_value("#lU"))
    check("botón Cambiar", p.query_selector("[data-act=lkRep]").inner_text().strip() == "Cambiar")
    p.screenshot(path="/tmp/pt/v066-editar.png")
    p.click("[data-act=lkCancel]"); p.wait_for_timeout(300); p.click("[data-lkrep='0']"); p.wait_for_timeout(300)
    p.click("[data-act=lkRep]"); p.wait_for_timeout(300)
    check("sin cambios conserva el título", p.input_value("[data-lktit='0']") == "Tema uno")
    p.click("[data-lkrep='0']"); p.wait_for_timeout(300)
    p.click("[data-act=lkClr]"); p.wait_for_timeout(200)
    check("la x borra el campo y deja el foco", p.input_value("#lU") == "" and p.evaluate("document.activeElement.id") == "lU")
    p.fill("#lU", "https://open.spotify.com/track/bbbb"); p.click("[data-act=lkRep]"); p.wait_for_timeout(500)
    check("cambia el link", "open.spotify.com/track/bbbb" in p.inner_text(".lkurl"), p.inner_text(".lkurl"))
    check("sin errores de JavaScript", not errs, errs)
    br.close()
print(f"{sum(res)}/{len(res)} OK")
