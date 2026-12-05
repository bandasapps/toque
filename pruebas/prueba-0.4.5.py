# Prueba de v0.4.5: Nota de la fecha con saltos de renglón y contador; cada banda de la grilla omite sus propios géneros
# en la fecha (genOmB; quien organiza sigue con genOm, ahora también desde la fecha misma).
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.4.5.py  (index.html se lee de /home/claude/toque)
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
DB = {"bandas/u1":banda("Uno"), "bandas/u2":banda("ALMAREAS", ("Rock","Blues","Punk")), "bandas/u3":banda("WANG", ("Indie","Pop","Funk")),
      "fechas/fK": fecha("u2", D(3), ["u2","u3"], 0, "cerrada", nota="Viejo renglón")}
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
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u3'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    dbq = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    def como(u):
        d = dbq(); p.evaluate("u => localStorage.setItem('__U', u)", u); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", d); p.reload(); p.wait_for_timeout(1500)
    def tab(t):
        for _ in range(4):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(600)
    def abrir(fid="fK"):
        tab("fechas"); p.click("[data-segfl=fechas]"); p.wait_for_timeout(300)
        if p.query_selector("[data-segf=todas]"): p.click("[data-segf=todas]"); p.wait_for_timeout(300)
        p.click(f"#main [data-fecha={fid}].item"); p.wait_for_timeout(500)
    gob = lambda: p.eval_on_selector_all("[data-gob]", "l => l.map(x => [x.dataset.gob, x.classList.contains('on')])")
    grilla = lambda: p.inner_text("#main .sec:has(h2:text('Grilla'))")
    # 1) Banda de la grilla (no organiza): omite sus géneros en la fecha
    abrir()
    check("u3 (grilla): sección con sus géneros, todos marcados", gob() == [["Indie",True],["Pop",True],["Funk",True]], gob())
    p.click("[data-gob='Pop']"); p.wait_for_timeout(500)
    d = dbq()["fechas/fK"]
    check("omite Pop → genOmB = {u3: [Pop]}", d.get("genOmB") == {"u3":["Pop"]}, d.get("genOmB"))
    check("perfil igual", dbq()["bandas/u3"]["generos"] == ["Indie","Pop","Funk"])
    check("grilla: WANG Indie · Funk", "WANG\nIndie · Funk" in grilla(), grilla())
    p.click("[data-gob='Indie']"); p.wait_for_timeout(500)
    p.click("[data-gob='Funk']"); p.wait_for_timeout(500)
    check("no deja omitir todos", dbq()["fechas/fK"].get("genOmB") == {"u3":["Pop","Indie"]}, dbq()["fechas/fK"].get("genOmB"))
    p.screenshot(path="/tmp/pt/v045-banda.png", full_page=True)
    p.click("[data-gob='Pop']"); p.wait_for_timeout(400); p.click("[data-gob='Indie']"); p.wait_for_timeout(500)
    check("vuelven todos → se borra su entrada", dbq()["fechas/fK"].get("genOmB") == {}, dbq()["fechas/fK"].get("genOmB"))
    p.click("[data-gob='Funk']"); p.wait_for_timeout(500)
    # Reglas (simuladas): u3 no puede tocar la entrada de otra banda ni otros campos
    r = p.evaluate("""async () => { const F = await import('https://mock.test/firebase-firestore.js'); const o = [];
      for(const d of [{'genOmB.u2':['Rock']}, {nota:'x'}, {'genOmB.u3':[]}]){ try{ await F.updateDoc(F.doc({}, 'fechas', 'fK'), d); o.push('ok'); }catch(e){ o.push(e.code||String(e)); } } return o; }""")
    check("reglas simuladas: ajena / otro campo / vacía → rechazo", r == ["permission-denied"]*3, r)
    # 2) Quien no está en la grilla no ve la sección
    como("u1"); abrir()
    check("u1 (fuera de la grilla): sin sección", not gob(), gob())
    # 3) Quien organiza: desde la fecha (genOm) y la Nota con saltos y contador al editar
    como("u2"); abrir()
    check("u2 (organiza): sus géneros", gob() == [["Rock",True],["Blues",True],["Punk",True]], gob())
    p.click("[data-gob='Punk']"); p.wait_for_timeout(500)
    d = dbq()["fechas/fK"]
    check("organiza → genOm = [Punk], genOmB de u3 intacto", d.get("genOm") == ["Punk"] and d.get("genOmB") == {"u3":["Funk"]}, (d.get("genOm"), d.get("genOmB")))
    g = grilla()
    check("grilla: ALMAREAS Rock · Blues y WANG Indie · Pop", "ALMAREAS\nRock · Blues" in g and "WANG\nIndie · Pop" in g, g)
    p.click("#actin [data-act=editarF]"); p.wait_for_timeout(600)
    ch = p.eval_on_selector_all("[data-fgp]", "l => l.map(x => [x.dataset.fgp, x.classList.contains('on')])")
    check("Editar: Punk desmarcado también en el formulario", ch == [["Rock",True],["Blues",True],["Punk",False]], ch)
    check("contador inicial", p.inner_text("#nNoN").startswith("13 de 200"), p.inner_text("#nNoN"))
    p.click("#nNo"); p.keyboard.press("End"); p.keyboard.press("Enter"); p.keyboard.type("Segundo renglón"); p.wait_for_timeout(200)
    v = p.input_value("#nNo")
    check("Enter hace salto de renglón", v == "Viejo renglón\nSegundo renglón", repr(v))
    check("contador al escribir", p.inner_text("#nNoN").startswith(str(len(v)) + " de 200"), p.inner_text("#nNoN"))
    h1 = p.eval_on_selector("#nNo", "x => x.offsetHeight")
    p.keyboard.press("Enter"); p.keyboard.press("Enter"); p.keyboard.press("Enter"); p.keyboard.type("Tercero  "); p.wait_for_timeout(200)
    check("el campo crece", p.eval_on_selector("#nNo", "x => x.offsetHeight") > h1)
    p.screenshot(path="/tmp/pt/v045-nota-form.png", full_page=True)
    p.click("[data-act=publicarF]"); p.wait_for_timeout(1000)
    d = dbq()["fechas/fK"]
    check("guarda la Nota con saltos (3 o más → 2; sin espacios al final)", d["nota"] == "Viejo renglón\nSegundo renglón\n\nTercero", repr(d["nota"]))
    check("Editar no toca genOmB", d.get("genOmB") == {"u3":["Funk"]} and d.get("genOm") == ["Punk"], (d.get("genOm"), d.get("genOmB")))
    nt = p.inner_text("#main .sec:has(h2:text('Nota')) p")
    check("detalle: la Nota se ve en renglones", nt == "Viejo renglón\nSegundo renglón\n\nTercero", repr(nt))
    p.screenshot(path="/tmp/pt/v045-nota-detalle.png", full_page=True)
    check("sin errores de página", not errs, errs)
    br.close()
print(f"\n{sum(res)}/{len(res)} OK")
