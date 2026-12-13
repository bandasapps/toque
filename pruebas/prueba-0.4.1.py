# Prueba de v0.4.1: Plantillas de texto (Compartir y posteo de Instagram) editables por la administración, y género
# "Experimental (Experiencia)" → #experimental y #experiencia.
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && git show HEAD~1:index.html > /tmp/old.html && python3 -I pruebas/prueba-0.4.1.py
#   (/tmp/old.html = index.html de la v0.4.0, para comparar que los valores de fábrica arman el mismo texto que antes)
import json, datetime, os
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright
NUEVO = open("/home/claude/toque/index.html", encoding="utf-8").read()
VIEJO = open("/tmp/old.html", encoding="utf-8").read() if os.path.exists("/tmp/old.html") else None
# gancho de prueba: el código está dentro de un bloque { }, así que se exponen las funciones que se comparan
GANCHO = lambda h: h.replace("<script>\n{", "<script>\n{ setTimeout(()=>{ window.__T = {cf: (id)=>{ const f = S.fechas.find(x=>x.id===id); return f ? textoCF(f, '') : null; }, ig: (id)=>{ const f = S.fechas.find(x=>x.id===id); return f ? pubTexto(f) : null; }, ev: (c)=>eval(c)}; }, 0);", 1)
NUEVO = GANCHO(NUEVO); VIEJO = VIEJO and GANCHO(VIEJO)
HTML = {"v": NUEVO}
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
HOY = datetime.datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
D = lambda n: (HOY + datetime.timedelta(days=n)).isoformat()
def banda(n, **o): return dict({"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}, **o)
LOCAL = lambda n, **o: dict({"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}, **o)
def fecha(org, dia, grilla, **o):
    d = {"org":org, "tipo":"cerrada", "fecha":dia, "hora":"21:00", "zona":"CABA", "local":"bar", "lugar":"", "loc":"",
         "menores":{"t":"ne", "h":22}, "grilla":[{"id":g} for g in grilla], "libres":0, "generos":["Rock","Experimental (Experiencia)"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
DB = {"bandas/u1":banda("Uno", ig="uno.banda"), "bandas/u2":banda("ALMAREAS", ig="almareas"), "bandas/u3":banda("WANG"), "admins/u1":{"nombre":"Lucho"},
      "locales/LV":LOCAL("Bar Villa", barrio="Villa Crespo", dir="Corrientes 5000", ig="barvilla", gm="https://maps.app.goo.gl/abc"),
      "locales/LT":LOCAL("La Trinchera", zona="Buenos Aires", barrio="Moreno", dir="Mitre 3251"),
      "locales/LS":LOCAL("Sala Sin Datos"),
      "fechas/fA":fecha("u1", D(3), ["u1","u2","u3"], loc="LV", menores={"t":"hasta","h":23}),
      "fechas/fB":fecha("u1", D(5), ["u1"], loc="LT", zona="Buenos Aires", tipo="incompleta", libres=2, ticket=0, generos=["Punk"]),
      "fechas/fC":fecha("u1", D(7), ["u1","u2"], loc="LS", hora="20:30"),
      "fechas/fD":fecha("u2", D(9), ["u2","u1"], lugar="Plaza", generos=["Experimental (Experiencia)","Rock","Pop","Indie"])}
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML["v"], content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    if u.startswith("https://nominatim.openstreetmap.org/"): return r.fulfill(body="[]", content_type="application/json", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
IDS = ["fA","fB","fC","fD"]
JS_TXT = "ids => ids.map(id => [__T.cf(id), __T.ig(id)])"
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    def abrir(html, uid="u1"):
        HTML["v"] = html
        ctx = br.new_context(viewport={"width":412,"height":760}, timezone_id="America/Argentina/Buenos_Aires", permissions=["clipboard-read","clipboard-write"]); ctx.route("**/*", route)
        p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
        p.add_init_script(f"localStorage.setItem('__U','{uid}'); window.__UID='{uid}'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}');")
        p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
        p.click("[data-tab=fechas]"); p.wait_for_timeout(1200)
        return ctx, p
    # 1) Valores de fábrica = mismo texto que la v0.4.0 (salvo #experiencia, que es nuevo)
    if VIEJO:
        c0, p0 = abrir(VIEJO); viejo = p0.evaluate(JS_TXT, IDS); c0.close()
        c1, p1 = abrir(NUEVO); nuevo = p1.evaluate(JS_TXT, IDS); c1.close()
        for i, id in enumerate(IDS):
            check(f"{id}: Compartir igual que la v0.4.0", viejo[i][0] == nuevo[i][0], "" if viejo[i][0] == nuevo[i][0] else (repr(viejo[i][0]), repr(nuevo[i][0])))
            esp = viejo[i][1].replace("#experimental", "#experimental #experiencia") if "Experimental (Experiencia)" in DB["fechas/"+id]["generos"][:4] else viejo[i][1]
            check(f"{id}: posteo igual que la v0.4.0 (+ #experiencia)", esp == nuevo[i][1], "" if esp == nuevo[i][1] else (repr(esp), repr(nuevo[i][1])))
    ctx, p = abrir(NUEVO)
    dbq = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    t = p.evaluate("id => __T.ig(id)", "fA")
    check("Experimental → #experimental y #experiencia", "#experimental" in t and "#experiencia" in t and "#rock" in t, t.splitlines()[-2])
    # 2) Administración → Configuraciones: filas de plantillas
    p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
    m = p.inner_text("#main")
    check("Configuraciones: 2 plantillas De fábrica", "Plantilla: texto para Compartir (WhatsApp)" in m and "Plantilla: texto del posteo (Instagram)" in m and m.count("De fábrica") >= 2)   # desde la v0.6.2 son 4 (más las de Promocionar Banda)
    p.click("[data-act=hojaTpl][data-k=cf]"); p.wait_for_timeout(400)
    p.screenshot(path="/tmp/pt/v041-editor.png", full_page=False); pv = p.inner_text("#tplPv")
    check("editor: vista previa con una fecha real", "Próximo" in pv and "BAR VILLA" in pv, pv[:80])
    check("editor: variables como botones", p.locator("[data-act=tplIns]").count() >= 15)
    # editar: cambiar el encabezado, insertar una variable y una inexistente
    ta = p.locator("#tplTa"); v = ta.input_value()
    ta.fill(v.replace("📢 Próximo *toque*", "📢 ¡Tocamos! {nada}"))
    p.evaluate("()=>{ const t=document.querySelector('#tplTa'); t.setSelectionRange(t.value.length, t.value.length); }")
    p.click("[data-act=tplIns][data-v=entradas]"); p.wait_for_timeout(200)
    check("insertar variable al final", p.locator("#tplTa").input_value().endswith("·{entradas}"))
    check("aviso de variable que no existe", "{nada}" in p.inner_text("#tplAv"))
    check("vista previa se actualiza", "¡Tocamos!" in p.inner_text("#tplPv") and "Entradas a $5.000" in p.inner_text("#tplPv"))
    ta.fill(p.locator("#tplTa").input_value().replace(" {nada}", "").replace("·{entradas}", "·\n[[🎟️ {entradas}]]") + "[[")
    p.click("[data-act=guardarTpl]"); p.wait_for_timeout(500)
    check("[[ sin par: no guarda", "tpl" not in dbq().get("config/general", {}))
    ta.fill(p.locator("#tplTa").input_value()[:-2]); p.click("[data-act=guardarTpl]"); p.wait_for_timeout(900)
    cg = dbq().get("config/general", {})
    check("guardado en config/general.tpl.cf (sin ig)", "¡Tocamos!" in cg.get("tpl", {}).get("cf", "") and "ig" not in cg.get("tpl", {}), cg.get("tpl"))
    check("se guarda el resto de Configuraciones", "ticket" in cg and "equipos" in cg)
    check("fila: Personalizada", "Personalizada" in p.inner_text("#main"))
    # 3) Compartir usa la plantilla + link de Admin en la hoja
    p.evaluate("()=>__T.ev(\"hojaCompartirF(S.fechas.find(x=>x.id==='fA'))\")"); p.wait_for_timeout(500)
    cf = p.inner_text("#cfBox")
    check("Compartir con la plantilla nueva", "¡Tocamos!" in cf and "🎟️ Entradas a $5.000" in cf, cf[:60])
    check("Compartir: link Plantilla (Admin)", p.is_visible("[data-act=tplCF]"))
    p.click("[data-act=tplCF]"); p.wait_for_timeout(400)
    check("abre el editor desde Compartir con esa fecha", p.is_visible("#tplTa") and "Volver" in p.inner_text("[data-act=tplVolver]"))
    p.click("[data-act=tplFab]"); p.wait_for_timeout(200); p.click("[data-act=guardarTpl]"); p.wait_for_timeout(900)
    cg = dbq().get("config/general", {})
    check("Valores de fábrica guardados: sin tpl", "tpl" not in cg, cg.get("tpl"))
    rs = [v for k, v in dbq().items() if k.startswith("respaldos/")]
    check("respaldo de lo que había (con la plantilla)", any("¡Tocamos!" in str(r.get("datos", {}).get("tpl", "")) and "Plantillas de texto" in r.get("nota", "") for r in rs), [r.get("nota") for r in rs])
    check("vuelve a Compartir con el texto de fábrica", p.is_visible("#cfBox") and "Próximo toque" in p.inner_text("#cfBox"))
    p.click("#shin [data-act=cerrar]"); p.wait_for_timeout(300)
    # 4) Crear publicación (admin): link a la plantilla del posteo
    p.evaluate("()=>__T.ev(\"abrirPub('fA')\")"); p.wait_for_timeout(700)
    check("Crear publicación: link Plantilla (Admin)", p.is_visible("[data-act=tplIG]"))
    p.click("[data-act=tplIG]"); p.wait_for_timeout(400)
    ta = p.locator("#tplTa"); ta.fill(ta.input_value().replace("🎸 Próximo toque", "🎸 TOCAMOS"))
    check("vista previa del posteo", "🎸 TOCAMOS" in p.inner_text("#tplPv") and "#experiencia" in p.inner_text("#tplPv"))
    p.click("[data-act=guardarTpl]"); p.wait_for_timeout(900)
    check("posteo: texto sin tocar se actualiza", p.locator("#pubTxt").input_value().startswith("🎸 TOCAMOS"))
    check("guardado tpl.ig", dbq().get("config/general", {}).get("tpl", {}).get("ig", "").startswith("🎸 TOCAMOS"))
    p.screenshot(path="/tmp/pt/v041-pub.png")
    tplG = dbq()["config/general"]
    ctx.close()
    # 5) Otra banda (no administradora): toma la plantilla guardada y no ve los links de Admin
    DB["config/general"] = tplG
    c2, q = abrir(NUEVO, "u2")
    check("otra banda: posteo con la plantilla guardada", q.evaluate("id => __T.ig(id)", "fA").startswith("🎸 TOCAMOS"))
    q.evaluate("()=>__T.ev(\"hojaCompartirF(S.fechas.find(x=>x.id==='fA'))\")"); q.wait_for_timeout(400)
    check("otra banda: sin link de plantilla en Compartir", q.is_visible("#cfBox") and not q.is_visible("[data-act=tplCF]"))
    c2.close(); br.close()
print(f"\n{sum(res)}/{len(res)} OK" + (" · ERRORES JS: " + " | ".join(errs) if errs else ""))
