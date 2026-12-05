# Prueba de v0.3.8: géneros propios omitidos en una fecha (genOm), zona de la fecha desde su local ("Barrio (Zona)" en las
# tarjetas) y nombres de las bandas en naranja en las tarjetas.
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.3.8.py  (index.html se lee de /home/claude/toque)
import json, datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
HOY = datetime.datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
D = lambda n: (HOY + datetime.timedelta(days=n)).isoformat()
def banda(n, gen=("Rock",)): return {"nombre":n, "generos":list(gen), "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
def fecha(org, dia, grilla, libres, tipo="busca", hora="21:00", **o):
    d = {"org":org, "tipo":tipo, "fecha":dia, "hora":hora, "zona":"CABA", "local":"bar", "lugar":"Bar " + org, "loc":"",
         "menores":{"t":"ne", "h":22}, "grilla":[{"id":g} for g in grilla], "libres":libres, "generos":["Rock"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
LOCAL = lambda n, **o: dict({"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}, **o)
# fK: guardada con zona "CABA" pero su local ahora es de "Buenos Aires" (barrio Moreno) → la tarjeta tiene que seguir al local.
F = {"fK": fecha("u2", D(3), ["u2","u3"], 0, "cerrada", zona="CABA", loc="LT"),
     "fP": fecha("u3", D(4), ["u3"], 2, zona="CABA", loc="LP"),
     "fS": fecha("u3", D(5), ["u3"], 1, "incompleta", zona="CABA", loc="LS")}
DB = {"bandas/u1":banda("Uno"), "bandas/u2":banda("ALMAREAS", ("Rock","Blues","Punk")), "bandas/u3":banda("WANG", ("Indie",)),
      "locales/LT":LOCAL("La Trinchera Cultural", zona="Buenos Aires", barrio="Moreno"),
      "locales/LP":LOCAL("Bar Palermo", zona="CABA", barrio="Palermo"),
      "locales/LS":LOCAL("Sala Sin Barrio", zona="La Plata")}
DB.update({"fechas/" + k: v for k, v in F.items()})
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
    ctx = br.new_context(viewport={"width":412,"height":760}, timezone_id="America/Argentina/Buenos_Aires"); ctx.route("**/*", route)
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    dbq = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    def como(u):
        d = dbq(); p.evaluate("u => localStorage.setItem('__U', u)", u); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", d); p.reload(); p.wait_for_timeout(1500)
    def tab(t):
        for _ in range(4):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(600)
    def lista():
        tab("fechas"); p.click("[data-segfl=fechas]"); p.wait_for_timeout(300)
        if p.query_selector("[data-segf=todas]"): p.click("[data-segf=todas]"); p.wait_for_timeout(300)
    tit = lambda fid: p.inner_text(f"#main [data-fecha={fid}].item .t")
    # 1) Tarjetas: "Barrio (Zona)" desde el local; sin barrio, solo la Zona del local
    lista()
    check("fK: zona del local (no la guardada) con barrio", tit("fK") == "La Trinchera Cultural · Moreno (Buenos Aires)", tit("fK"))
    check("fP: Palermo (CABA)", tit("fP") == "Bar Palermo · Palermo (CABA)", tit("fP"))
    check("fS: sin barrio → zona del local", tit("fS") == "Sala Sin Barrio · La Plata", tit("fS"))
    # 3) Nombres de las bandas en naranja
    nb = p.eval_on_selector_all("#main [data-fecha=fK].item .bnF", "l => l.map(x => x.textContent)")
    check("fK: bandas de la grilla en naranja", nb == ["ALMAREAS", "WANG"], nb)
    col = p.eval_on_selector("#main [data-fecha=fP].item .bnF", "x => [x.textContent, getComputedStyle(x).color, getComputedStyle(x).fontWeight]")
    acc = p.evaluate("(() => { const s = document.createElement('span'); s.style.color = 'var(--acc)'; document.body.append(s); const c = getComputedStyle(s).color; s.remove(); return c; })()")
    check("fP: 'Organiza WANG' con WANG naranja (--acc) y semi-negrita", col[0] == "WANG" and col[1] == acc and col[2] == "600", (col, acc))
    p.screenshot(path="/tmp/pt/v038-tarjetas.png", full_page=True)
    # el detalle también lleva "Barrio (Zona)"
    p.click("#main [data-fecha=fK].item"); p.wait_for_timeout(500)
    check("detalle: Moreno (Buenos Aires)", "Moreno (Buenos Aires)" in p.inner_text(".hero .s"), p.inner_text(".hero .s"))
    # 2) Si corrigen la zona del local, la fecha la sigue (también en el filtro de Busco en)
    d = dbq(); d["locales/LS"]["zona"] = "Rosario"; d["locales/LS"]["barrio"] = "Centro"; p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", d); p.reload(); p.wait_for_timeout(1500)
    lista(); check("fS: local corregido → Centro (Rosario)", tit("fS") == "Sala Sin Barrio · Centro (Rosario)", tit("fS"))
    # 4) Quien organiza omite un género propio en la fecha (el perfil no cambia)
    como("u2"); lista(); p.click("#main [data-fecha=fK].item"); p.wait_for_timeout(500)
    p.click("#actin [data-act=editarF]"); p.wait_for_timeout(600)
    ch = p.eval_on_selector_all("[data-fgp]", "l => l.map(x => [x.dataset.fgp, x.classList.contains('on')])")
    check("form: géneros de la banda, todos marcados", ch == [["Rock",True],["Blues",True],["Punk",True]], ch)
    for g in ["Rock","Blues","Punk"]: p.click(f"[data-fgp='{g}']")
    p.click("[data-act=publicarF]"); p.wait_for_timeout(600)
    check("sin ninguno: no guarda", "genOm" not in dbq()["fechas/fK"] and p.query_selector("[data-fgp]") is not None)
    for g in ["Rock","Blues"]: p.click(f"[data-fgp='{g}']")
    p.screenshot(path="/tmp/pt/v038-form.png", full_page=True)
    p.click("[data-act=publicarF]"); p.wait_for_timeout(1000)
    d = dbq()
    check("fecha guarda genOm = ['Punk']", d["fechas/fK"].get("genOm") == ["Punk"], d["fechas/fK"].get("genOm"))
    check("el perfil no cambia", d["bandas/u2"]["generos"] == ["Rock","Blues","Punk"], d["bandas/u2"]["generos"])
    check("zona guardada al día con el local", d["fechas/fK"]["zona"] == "Buenos Aires", d["fechas/fK"]["zona"])
    g1 = p.inner_text("#main .sec:has(h2:text('Grilla'))")
    check("grilla (quien organiza): Rock · Blues", "Rock · Blues" in g1 and "Punk" not in g1, g1)
    p.click("#actin [data-act=editarF]"); p.wait_for_timeout(600)
    ch = p.eval_on_selector_all("[data-fgp]", "l => l.map(x => [x.dataset.fgp, x.classList.contains('on')])")
    check("al volver a editar, Punk sigue desmarcado", ch == [["Rock",True],["Blues",True],["Punk",False]], ch)
    p.click("[data-act=back]"); p.wait_for_timeout(400)
    # Otra banda ve los géneros de la fecha
    como("u3"); lista(); p.click("#main [data-fecha=fK].item"); p.wait_for_timeout(500)
    g2 = p.inner_text("#main .sec:has(h2:text('Grilla'))")
    check("grilla (otra banda): ALMAREAS Rock · Blues", "ALMAREAS\nRock · Blues" in g2 and "Punk" not in g2, g2)
    p.screenshot(path="/tmp/pt/v038-grilla.png", full_page=True)
    check("sin errores de página", not errs, errs)
    br.close()
print(f"\n{sum(res)}/{len(res)} OK")
