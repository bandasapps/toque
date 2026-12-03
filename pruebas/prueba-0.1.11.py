# Prueba de la v0.1.11 (Etapa A) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.1.11.py  (index.html se lee de /home/claude/toque)
# Cubre: "Busco en: N Zonas" siempre con la leyenda; "Viendo" (misma Zona de Búsqueda ↔ TODO) con [zona corta] al lado de la
# banda; Publicar una fecha solo con zonas y locales de "Busco en"; Nombre corto en Configuraciones → Zonas; géneros
# [Tributo] / [Homenaje] y [Covers] con su detalle (se guarda y se ve en la ficha).
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, z="CABA", g=None): return {"nombre":n, "generos":g or ["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"",
    "links":[{"url":"https://open.spotify.com/track/abc", "titulo":"Tema"}], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
zonas = [{"z":z,"d":""} for z in ZS]; zonas[1]["c"] = "BsAs"
DB = {"bandas/u1":banda("Admin Uno"), "admins/u1":{}, "bandas/u2":banda("Los de Rosario", "Rosario"), "bandas/u3":banda("Porteños", "CABA"),
      "bandas/u4":banda("Bonaerenses", "Buenos Aires"),
      "locales/l1":{"nombre":"Bar Centro","zona":"CABA","tipo":"bar","creador":"u1","por":"u1","ver":1,"creado":{"__ts":1},"actualizada":{"__ts":1}},
      "locales/l2":{"nombre":"Bar Rosarino","zona":"Rosario","tipo":"bar","creador":"u1","por":"u1","ver":1,"creado":{"__ts":1},"actualizada":{"__ts":1}},
      "config/general":{"ticket":{"paso":100,"min":0,"max":90000,"avMin":"a","avMax":"b"},"equipos":[{"k":"ampGuitarra","t":"Amplificador de guitarra"}],"eqNota":"x","zonas":zonas,"por":"u1","cuando":{"__ts":1}}}
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
def tab(p, t): p.evaluate(f"() => document.querySelector('[data-tab={t}]').click()"); p.wait_for_timeout(500)
def nombres(p): return p.eval_on_selector_all("#main .item .t", "l => l.map(e => e.textContent)")
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":360,"height":760})
    ctx.route("**/*", route)
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script("window.__UID='u1'; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_busco_u1', '[\"CABA\",\"Buenos Aires\"]');")
    p.goto("https://toque.test/")
    p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); localStorage.removeItem('toque_viendo'); }", DB)
    p.reload(); p.wait_for_timeout(1500)
    # 1) Cabecera
    hd = p.inner_text("#hd")
    check("Busco en: 2 Zonas", "Busco en:" in hd and "2 Zonas" in hd, hd.replace("\n"," | "))
    check("Viendo: misma Zona de Búsqueda", "Viendo:" in hd and "misma Zona de Búsqueda" in hd)
    sw = p.evaluate("() => [document.querySelector('#hd').scrollWidth, document.querySelector('#hd').clientWidth]")
    check("la cabecera no desborda (360 px)", sw[0] <= sw[1], sw)
    p.screenshot(path="/tmp/pt/0111-1-cabecera.png")
    # 2) Buscar: misma zona vs TODO
    tab(p, "buscar"); n1 = nombres(p)
    check("misma zona: sin la de Rosario", not any("Rosario" in x for x in n1) and any("Porteños" in x for x in n1), n1)
    check("misma zona: sin [zona]", not any("[" in x for x in n1))
    p.click("[data-act=viendo]"); p.wait_for_timeout(400); n2 = nombres(p)
    check("TODO: aparece la de Rosario", any("Los de Rosario" in x for x in n2), n2)
    check("TODO: [zona] y nombre corto", any(x.endswith("[Rosario]") for x in n2) and any(x.endswith("[BsAs]") for x in n2) and any(x.endswith("[CABA]") for x in n2), n2)
    check("cabecera dice TODO", "TODO" in p.inner_text("#hd .viendo"))
    p.screenshot(path="/tmp/pt/0111-2-todo.png", full_page=True)
    # 3) Publicar con TODO: solo zonas y locales de Busco en
    tab(p, "fechas")
    p.evaluate("() => { const b = document.querySelector('[data-paso=publicar]'); b && b.click(); }"); p.wait_for_timeout(800)
    zs = p.eval_on_selector_all("#nZ option", "l => l.map(e => e.value)")
    check("Publicar: zonas solo de Busco en", zs == ["CABA","Buenos Aires"], zs)
    ls = p.eval_on_selector_all("#nLoc option", "l => l.map(e => e.textContent)")
    check("Publicar: locales solo de Busco en", any("Bar Centro" in x for x in ls) and not any("Rosarino" in x for x in ls), ls)
    p.evaluate("() => document.querySelector('[data-act=back]') && document.querySelector('[data-act=back]').click()"); p.wait_for_timeout(500)
    # vuelve a misma zona
    p.click("[data-act=viendo]"); p.wait_for_timeout(300)
    check("vuelve a misma Zona de Búsqueda", "misma Zona" in p.inner_text("#hd .viendo"))
    check("se recuerda en el dispositivo", p.evaluate("localStorage.getItem('toque_viendo')") == "busco")
    # 4) Nombre corto en Configuraciones
    p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
    p.click("[data-act=hojaCfgZ]"); p.wait_for_timeout(300)
    c0 = "#cfgZL [data-cz='0'][data-k='c']"
    check("hay Nombre corto 2do campo", p.query_selector(c0) is not None and p.input_value("#cfgZL [data-cz='1'][data-k='c']") == "BsAs")
    p.fill(c0, "CABA Ciudad"); p.click("[data-act=guardarCfgZ]"); p.wait_for_timeout(600)
    z = json.loads(p.evaluate("localStorage.__DB"))["config/general"]["zonas"]
    check("guarda c y conserva el resto", z[0].get("c")=="CABA Ciudad" and z[1].get("c")=="BsAs" and "c" not in z[2], z[:3])
    p.click("[data-act=hojaCfgZ]"); p.wait_for_timeout(300); p.fill("#cfgZL [data-cz='0'][data-k='z']", ""); p.click("[data-act=guardarCfgZ]"); p.wait_for_timeout(400)
    check("Nombre de la zona sigue obligatorio", "sin nombre" in p.inner_text("body"))
    p.evaluate("() => { const b = document.querySelector('[data-act=cerrar]'); b && b.click(); }"); p.wait_for_timeout(300)
    # 5) Géneros Tributo / Covers
    p.evaluate("() => { const b = document.querySelector('[data-act=back]'); b && b.click(); }"); p.wait_for_timeout(400)
    tab(p, "banda")
    p.evaluate("() => { const b = document.querySelector('[data-paso=basico]'); b && b.click(); }"); p.wait_for_timeout(600)
    p.click("[data-bg='[Tributo] / [Homenaje]']"); p.wait_for_timeout(300)
    check("aparece Tributo / Homenaje a…", p.query_selector("#bGD_genTrib") is not None and p.query_selector("#bGD_genCov") is None)
    p.fill("#bGD_genTrib", "Soda Stereo"); p.dispatch_event("#bGD_genTrib", "change")
    p.click("[data-bg='[Covers]']"); p.wait_for_timeout(300)
    check("conserva lo escrito al sumar Covers", p.input_value("#bGD_genTrib")=="Soda Stereo" and p.query_selector("#bGD_genCov") is not None)
    p.fill("#bGD_genCov", "Rock nacional"); p.dispatch_event("#bGD_genCov", "change"); p.wait_for_timeout(1500)
    b = json.loads(p.evaluate("localStorage.__DB"))["bandas/u1"]
    check("guarda géneros y detalle", "[Covers]" in b["generos"] and b.get("genTrib")=="Soda Stereo" and b.get("genCov")=="Rock nacional", {k:b.get(k) for k in ["generos","genTrib","genCov"]})
    p.screenshot(path="/tmp/pt/0111-3-generos.png", full_page=True)
    p.click("[data-bg='[Covers]']"); p.wait_for_timeout(1500)
    b = json.loads(p.evaluate("localStorage.__DB"))["bandas/u1"]
    check("al quitar Covers se borra su detalle", "genCov" not in b and b.get("genTrib")=="Soda Stereo", {k:b.get(k) for k in ["genTrib","genCov"]})
    # ficha
    p.evaluate("() => { const b = document.querySelector('[data-act=back]'); b && b.click(); }"); p.wait_for_timeout(400)
    p.evaluate("() => { const b = document.querySelector('[data-act=asiNos]'); b && b.click(); }"); p.wait_for_timeout(600)
    body = p.inner_text("#main")
    check("la ficha muestra Tributo / Homenaje a…", "Tributo / Homenaje a…" in body and "Soda Stereo" in body)
    check("sin errores", not errs, errs)
    br.close()
print(f"{sum(res)}/{len(res)} OK")
