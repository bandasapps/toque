# Prueba de v0.1.4 ("Así nos ven") con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-asi.py  (index.html se lee de /home/claude/toque)
# Cubre: botón en Mi banda; ficha sin % de afinidad ni botones activos; sub-zonas ocultas fuera de la ficha y en "Lo que
# no se ve"; equipo no aportado fuera; "Ver como una banda de [zona]" (se ve / no se ve); Editar lleva al paso; Volver;
# que la vista previa coincide con lo que ve otra cuenta; demo.
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, **o):
    d = {"nombre":n, "generos":["Rock","Funk"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"losuno", "mail":"", "links":[{"url":"https://youtu.be/x","titulo":"Tema uno"}], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(o); return d
DB = {"bandas/u1":banda("Los Uno", equipoZonas=["CABA"]), "bandas/u2":banda("Dos"),
      "equipos/u1":{"musicos":[{"rol":"ampGuitarra","eq":"Fender Twin","ap":True},{"rol":"bateria","eq":"Ludwig","ap":False}], "equipoZonas":["CABA"], "subz":["Palermo","Boedo"], "subzOc":True},
      "aportes/u1":{"musicos":[{"rol":"ampGuitarra","eq":"Fender Twin","pot":"","ap":True}], "equipoZonas":["CABA"]}}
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
    p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}'); localStorage.setItem('toque_busco_demo', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    main = lambda: p.inner_text("#main")
    p.click("[data-tab=banda]"); p.wait_for_timeout(400)
    check("Mi banda tiene Así nos ven", p.query_selector("[data-act=asiNos]") is not None)
    p.click("[data-act=asiNos]"); p.wait_for_timeout(500); t = main()
    check("título y ficha de la banda", "Así nos ven" in t and "Los Uno" in t and "Tema uno" in t and "@losuno" in t, t[:200].replace("\n"," | "))
    check("sin % de afinidad (nota en su lugar)", "Afinidad con cada banda" in t and not p.query_selector("#main .ring"))
    check("botones desactivados", all(b.is_disabled() for b in p.query_selector_all("#main .asi .acts button")) and not p.is_visible("#actbar"))
    check("sub-zonas ocultas no salen en la ficha", "Barrios:" not in p.inner_text("#main .asi"))
    check("equipo aportado sí, el no aportado no", "Fender Twin" in t and "Ludwig" not in t)
    check("Lo que no se ve: barrios ocultos y batería", "Lo que no se ve" in t and "Palermo, Boedo" in t and "no marcaste" in t, t[-500:].replace("\n"," | "))
    check("se ve en CABA", "lo ve." in t)
    p.click("[data-asiz=Rosario]"); p.wait_for_timeout(300); t = main()
    check("como banda de Rosario: equipo con candado", "no lo ve" in t and "Fender Twin" not in t and "🔒" in t)
    p.click("#main [data-paso=basico]"); p.wait_for_timeout(400)
    check("Editar lleva a Lo básico", p.query_selector("#bSZ0") is not None)
    p.click("[data-act=szOc][data-v='0']"); p.wait_for_timeout(1300)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(300); p.click("[data-act=asiNos]"); p.wait_for_timeout(400); t = main()
    check("visibles: ahora salen los barrios", "Barrios: Palermo · Boedo" in t, t[:250].replace("\n"," | "))
    p.click("#hd [data-act=back]"); p.wait_for_timeout(300)
    check("Volver regresa a Mi banda", p.query_selector("[data-act=asiNos]") is not None)
    # otra cuenta ve lo mismo
    p.evaluate("localStorage.setItem('__U','u2')"); p.reload(); p.wait_for_timeout(1500)
    p.click("[data-tab=buscar]"); p.wait_for_timeout(500); p.evaluate("document.querySelector('[data-det=u1]').click()"); p.wait_for_timeout(500); t = main()
    check("otra cuenta ve barrios y equipo aportado, no la batería", "Barrios: Palermo · Boedo" in t and "Fender Twin" in t and "Ludwig" not in t, t[:250].replace("\n"," | "))
    # demo
    p.evaluate("localStorage.setItem('toque_modo','demo')"); p.reload(); p.wait_for_timeout(1200)
    p.click("[data-tab=banda]"); p.wait_for_timeout(300); p.click("[data-act=asiNos]"); p.wait_for_timeout(400)
    check("demo: Así nos ven anda", "Así nos ven" in main() and "Lo que no se ve" in main())
    br.close()
print("Errores JS:", errs or "ninguno")
print(f"{sum(res)}/{len(res)} OK")
