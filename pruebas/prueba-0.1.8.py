# Prueba de la v0.1.8 con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.1.8.py  (index.html se lee de /home/claude/toque)
# Cubre: nombre de la zona hasta 60 caracteres (Configuraciones → Zonas) y "Reemplazar link" en Tu música en la 2da línea,
# alineado a la derecha y sin desbordar con un link largo (pantalla angosta).
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
LARGO = "https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PLx0sYbCqOb8TBPRdmBHs5Iftvv9TPboYG&index=12&t=95s"
def banda(n, z="CABA"): return {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"",
    "links":[{"url":LARGO, "titulo":"Tema largo"}, {"url":"https://open.spotify.com/track/abc", "titulo":"Corto"}], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Admin Uno"), "admins/u1":{},
      "config/general":{"ticket":{"paso":100,"min":0,"max":90000,"avMin":"a","avMax":"b"},"equipos":[{"k":"ampGuitarra","t":"Amplificador de guitarra"}],"eqNota":"x","zonas":[{"z":z,"d":""} for z in ZS],"por":"u1","cuando":{"__ts":1}}}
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
    ctx = br.new_context(viewport={"width":340,"height":760})
    ctx.route("**/*", route)
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID='u1'; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_busco_u1', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/")
    p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); }", DB)
    p.reload(); p.wait_for_timeout(1500)
    # 1) Zonas: nombre hasta 60
    p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
    p.click("[data-act=hojaCfgZ]"); p.wait_for_timeout(300)
    inp = "#cfgZL [data-cz='4'][data-k='z']"
    check("el nombre de la zona admite 60", p.get_attribute(inp, "maxlength")=="60")
    nom = "Funes, Roldán, Pérez y alrededores del Gran Rosario Oeste"   # 57
    p.fill(inp, nom + "XXXXXXXX")
    check("corta en 60 al escribir", len(p.input_value(inp))==60)
    p.fill(inp, nom); p.click("[data-act=guardarCfgZ]"); p.wait_for_timeout(600)
    z = json.loads(p.evaluate("localStorage.__DB"))["config/general"]["zonas"]
    check("guarda el nombre largo completo y el anterior", z[4]["z"]==nom and z[4].get("an")==["Funes"], z[4])
    p.screenshot(path="/tmp/pt/018-1-zonas.png", full_page=True)
    # 2) Tu música
    p.evaluate("() => { const t = document.querySelector('[data-tab=banda]'); t && t.click(); }")
    p.wait_for_timeout(400)
    p.evaluate("() => { const b = document.querySelector('[data-paso=links]'); b && b.click(); }"); p.wait_for_timeout(600)
    a = p.query_selector_all(".lkurl a"); b = p.query_selector_all(".lkurl .lk2")
    check("hay links y botones", len(a)==2 and len(b)==2, (len(a), len(b)))
    if len(a)==2 and len(b)==2:
        ok = True
        for ai, bi in zip(a, b):
            ra, rb = ai.bounding_box(), bi.bounding_box()
            par = bi.evaluate("e => e.parentElement.getBoundingClientRect().right")
            ok = ok and rb["y"] >= ra["y"] + ra["height"] - 1 and abs(rb["x"] + rb["width"] - par) < 1.5
        check("Reemplazar link debajo del link y a la derecha", ok)
    sw = p.evaluate("() => [document.documentElement.scrollWidth, innerWidth]")
    check("sin desborde horizontal", sw[0] <= sw[1], sw)
    p.screenshot(path="/tmp/pt/018-2-musica.png", full_page=True)
    check("sin errores", not errs, errs)
    br.close()
print(f"{sum(res)}/{len(res)} OK")
