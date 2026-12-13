# Prueba de v0.6.4 (variables de los 5 links de música en todas las plantillas) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.6.4.py
# Cubre: {musica_1..5}, {tema_1..5} y {musica} en Promocionar Banda (WA / IG) y en Compartir / texto del posteo (banda organizadora);
# [[ ]] quita el bloque si el link no existe; el diccionario de variables las muestra; el texto de fábrica no cambia.
import json
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, links): return {"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"", "ig":"", "mail":"", "links":links, "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "bio":"", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
L2 = [{"url":"https://youtu.be/aaa","titulo":"Ruido *blanco*"},{"url":"https://open.spotify.com/track/bbb","titulo":""}]
DB = {"bandas/u1":banda("Los Uno", L2), "bandas/u2":banda("Sin Links", []), "admins/u1":{"nombre":"Lucho"}}
HTML = HTML.replace("const band = id => S.bandas.find(b=>b.id===id);", "const band = id => S.bandas.find(b=>b.id===id); window.__T = () => ({S, band, varsPR, varsCF, varsIG, tplArmar, TPL, TPL0, TPL_V});", 1)
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"): return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(n, c, x=""): res.append(bool(c)); print(("OK  " if c else "MAL ") + n + (" · " + str(x)[:300] if x else ""))
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860}); ctx.route("**/*", route)
    p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID='u1'; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_busco_u1', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(2500)
    T = "(()=>{ const T=__T(); const t='[[A {musica_1} {tema_1}]]|[[B {musica_2} {tema_2}]]|[[C {musica_3}]]|{musica}';"
    r = p.evaluate(T + "return [T.tplArmar(t, T.varsPR(T.band('u1'))), T.tplArmar(t, T.varsPR(T.band('u2')))]; })()")
    check("Promocionar: links y títulos", r[0].startswith("A https://youtu.be/aaa Ruido blanco|B https://open.spotify.com/track/bbb Tema 2||"), r[0])
    check("Promocionar: {musica} uno por renglón", r[0].endswith("▶️ Ruido blanco (YouTube)\nhttps://youtu.be/aaa\n▶️ Tema 2 (Spotify)\nhttps://open.spotify.com/track/bbb"), r[0])
    check("Sin links: bloques quitados", r[1]=="|||", r[1])
    f = p.evaluate(T + "const f={id:'f1', org:'u1', fecha:'2026-12-20', hora:'21:00', grilla:[{id:'u1'}], tipo:'cerrada', zona:'CABA', ticket:0, post:[]}; return [T.tplArmar(t, T.varsCF(f,'')), T.tplArmar(t, T.varsIG(f))]; })()")
    check("Compartir: música de la organizadora", f[0].startswith("A https://youtu.be/aaa"), f[0])
    check("Texto del posteo: música de la organizadora", f[1].startswith("A https://youtu.be/aaa"), f[1])
    d = p.evaluate("(()=>{ const T=__T(); return ['cf','ig','pw','pi'].map(k=>['musica','musica_5','tema_5'].every(v=>T.TPL_V[k][v])); })()")
    check("Diccionario en las 4 plantillas", all(d), d)
    check("Fábrica sin cambios", p.evaluate("(()=>{ const T=__T(); return !/\{musica|\{tema_/.test(Object.values(T.TPL0).join()); })()"))
    check("Sin errores de página", not errs, errs)
    br.close()
print("TOTAL:", sum(res), "de", len(res))
