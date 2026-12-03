# Prueba de la v0.2.3 con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.2.3.py  (index.html se lee de /home/claude/toque)
# Cubre: en Buscar, Género / Zona / Más filtros filtran de verdad (antes solo cambiaban el % y el orden), con Viendo en
# "misma Zona de Búsqueda" y en TODO (TODO solo abre la zona); la pastilla Zona ofrece todas las zonas con TODO y se limpia al
# volver a la misma zona; la cabecera con Busco en y Viendo centrados entre la versión y el círculo de cuenta.
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario"]
def banda(n, z="CABA", g=None, shows=None): return {"nombre":n, "generos":g or ["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"",
    "links":[{"url":"https://open.spotify.com/track/abc", "titulo":"Tema"}], "shows":shows or [], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Yo Rock"), "bandas/u2":banda("Rock Porteño", "CABA", ["Rock"]), "bandas/u3":banda("Cumbia Porteña", "CABA", ["Cumbia"]),
      "bandas/u4":banda("Cumbia Rosarina", "Rosario", ["Cumbia"]), "bandas/u5":banda("Rock Rosarino", "Rosario", ["Rock"]),
      "bandas/u6":banda("Jazz Bar", "CABA", ["Jazz"], [{"zona":"CABA","local":"bar","pub":150,"pmin":0,"pmax":0,"arr":50}]),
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
def tab(p, t): p.evaluate(f"() => document.querySelector('[data-tab={t}]').click()"); p.wait_for_timeout(500)
def nombres(p): return [x.split("[")[0] for x in p.eval_on_selector_all("#main .item .t", "l => l.map(e => e.textContent)")]
def act(p, sel): p.evaluate(f"() => document.querySelector('{sel}').click()"); p.wait_for_timeout(350)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for ancho in (360, 420):
        ctx = br.new_context(viewport={"width":ancho,"height":760})
        ctx.route("**/*", route)
        p = ctx.new_page()
        p.on("pageerror", lambda e: errs.append(str(e)))
        p.add_init_script("window.__UID='u1'; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_busco_u1', '[\"CABA\"]');")
        p.goto("https://toque.test/")
        p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); localStorage.removeItem('toque_viendo'); }", DB)
        p.reload(); p.wait_for_timeout(1500)
        # Cabecera: Busco en y Viendo dentro de .bv, centrados entre la versión y el círculo
        g = p.evaluate("""() => { const r = s => document.querySelector(s).getBoundingClientRect();
            const v = r('#verBtn'), a = r('#hd .av'), b1 = r('#hd .busco:not(.viendo)'), b2 = r('#hd .busco.viendo'), hd = document.querySelector('#hd');
            return {izq: b1.left - v.right, medio: b2.left - b1.right, der: a.left - b2.right, sw: hd.scrollWidth, cw: hd.clientWidth}; }""")
        check(f"[{ancho}] cabecera sin desborde", g["sw"] <= g["cw"], g)
        check(f"[{ancho}] centrados (izq ≈ der)", abs(g["izq"] - g["der"]) <= 2, g)
        check(f"[{ancho}] espacio del medio menor que los de los costados", 0 < g["medio"] < g["izq"] and g["medio"] < g["der"], g)
        p.screenshot(path=f"/tmp/pt/023-cabecera-{ancho}.png")
        if ancho != 360: ctx.close(); continue
        tab(p, "buscar")
        n0 = nombres(p)
        check("misma zona, sin filtros: solo CABA (todos los géneros)", sorted(n0) == ["Cumbia Porteña","Jazz Bar","Rock Porteño"], n0)
        # Género = Cumbia con misma zona
        act(p, "[data-sheet=genero]"); act(p, '[data-qg="Cumbia"]'); act(p, "[data-act=cerrar]")
        n1 = nombres(p); check("misma zona + Cumbia: solo Cumbia Porteña", n1 == ["Cumbia Porteña"], n1)
        # Viendo TODO: el género sigue filtrando, la zona se abre
        act(p, "[data-act=viendo]")
        n2 = nombres(p); check("TODO + Cumbia: las dos de cumbia (CABA y Rosario), ninguna de rock", sorted(n2) == ["Cumbia Porteña","Cumbia Rosarina"], n2)
        # Zona con TODO: ofrece todas las zonas y filtra
        act(p, "[data-sheet=zona]")
        zs = p.eval_on_selector_all("#shin [data-q=zona]", "l => l.map(e => e.dataset.v)")
        check("TODO: la pastilla Zona ofrece todas las zonas", zs == [""] + ZS, zs)
        act(p, '#shin [data-v="Rosario"]')
        n3 = nombres(p); check("TODO + Cumbia + Zona Rosario: solo Cumbia Rosarina", n3 == ["Cumbia Rosarina"], n3)
        # Volver a misma zona: la Zona Rosario (fuera de Busco en) se limpia
        act(p, "[data-act=viendo]")
        n4 = nombres(p); check("misma zona otra vez: se limpia Rosario y queda Cumbia Porteña", n4 == ["Cumbia Porteña"], n4)
        act(p, "[data-sheet=zona]")
        zs2 = p.eval_on_selector_all("#shin [data-q=zona]", "l => l.map(e => e.dataset.v)")
        check("misma zona: la pastilla Zona ofrece solo Busco en", zs2 == ["", "CABA"], zs2)
        act(p, '#shin [data-v=""]')
        # Más filtros: Tipo de local = bar filtra (antes se desmarca Cumbia)
        act(p, "[data-sheet=genero]"); act(p, '[data-qg="Cumbia"]'); act(p, "[data-act=cerrar]")
        act(p, "[data-sheet=mas]"); p.select_option("#fL", "bar"); act(p, "[data-act=okMas]")
        n5 = nombres(p); check("Tipo de local Bar: solo la banda que toca en bares", n5 == ["Jazz Bar"], n5)
        p.screenshot(path="/tmp/pt/023-filtros.png", full_page=True)
        ctx.close()
    br.close()
check("sin errores de página", not errs, errs[:3])
print(f"\n{sum(res)}/{len(res)} OK")
