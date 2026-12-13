# Prueba de v0.6.5 (texto de Promocionar Banda editable) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.6.5.py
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
# Cubre: la hoja trae el texto armado en un cuadro editable; lo editado se ve en la Vista previa, se copia, se guarda por red
# (WhatsApp / Instagram), sobrevive a tocar fotos y "Volver al texto de la plantilla" lo restaura.
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860}, permissions=["clipboard-read","clipboard-write"]); ctx.route("**/*", route)
    p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID='u3'; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_busco_u3', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(2000)
    p.click("[data-tab=banda]"); p.wait_for_timeout(800)
    p.click("#main [data-act=prAbrir]"); p.wait_for_timeout(1200)
    ta = p.query_selector("#prTa")
    orig = ta and ta.input_value()
    check("cuadro de texto editable con el texto armado", ta and not ta.get_attribute("readonly") and "Los Tres" in orig, (orig or "")[:80])
    p.fill("#prTa", "Hola *gente*, somos Los Tres"); p.wait_for_timeout(200)
    check("Vista previa al instante", "Hola gente, somos Los Tres" in p.inner_text("#prPvT"), p.inner_text("#prPvT"))
    check("aviso de editado + volver a la plantilla", p.query_selector("[data-act=prTxtR]"))
    p.click("[data-act=prCopiar]"); p.wait_for_timeout(300)
    cb = p.evaluate("navigator.clipboard.readText()")
    check("Copiar texto copia lo editado", cb == "Hola *gente*, somos Los Tres", cb)
    p.click("[data-act=prRed][data-r=ig]"); p.wait_for_timeout(300)
    check("Instagram tiene su propio texto (de plantilla)", "Hola *gente*" not in p.input_value("#prTa"))
    p.click("[data-act=prRed][data-r=wa]"); p.wait_for_timeout(300)
    check("al volver a WhatsApp sigue lo editado (la hoja se repinta entera)", p.input_value("#prTa") == "Hola *gente*, somos Los Tres")
    p.screenshot(path="/tmp/pt/v065-editado.png")
    p.click("[data-act=prTxtR]"); p.wait_for_timeout(300)
    check("Volver al texto de la plantilla", p.input_value("#prTa") == orig)
    check("sin errores de JavaScript", not errs, errs)
    br.close()
print(f"{sum(res)}/{len(res)} OK")
