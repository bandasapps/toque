# Prueba de v0.4.3: Tags de {hashtags} definibles en la plantilla del posteo de Instagram (config/general.tpl.igT) y
# Diccionario de variables con ejemplo en el editor de plantillas.
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && git show 447a33f:index.html > /tmp/old.html && python3 -I pruebas/prueba-0.4.3.py
#   (/tmp/old.html = index.html de la v0.4.2, para comparar que los tags de fábrica dan el mismo texto que antes)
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
    # 1) Tags de fábrica = mismo texto que la v0.4.2 (Compartir y posteo)
    if VIEJO:
        c0, p0 = abrir(VIEJO); viejo = p0.evaluate(JS_TXT, IDS); c0.close()
        c1, p1 = abrir(NUEVO); nuevo = p1.evaluate(JS_TXT, IDS); c1.close()
        for i, id in enumerate(IDS):
            check(f"{id}: Compartir igual que la v0.4.2", viejo[i][0] == nuevo[i][0])
            check(f"{id}: posteo igual que la v0.4.2", viejo[i][1] == nuevo[i][1], "" if viejo[i][1] == nuevo[i][1] else (repr(viejo[i][1]), repr(nuevo[i][1])))
    ctx, p = abrir(NUEVO)
    dbq = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    # 2) Configuraciones: la fila del posteo dice tags de fábrica
    p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
    check("Configuraciones: tags de fábrica", "tags de fábrica" in p.inner_text("#main"))
    # 3) Editor de Compartir: diccionario con ejemplos (de la fecha) y sin campo de tags
    p.click("[data-act=hojaTpl][data-k=cf]"); p.wait_for_timeout(400)
    dic = p.inner_text("#tplDic")
    check("CF: diccionario con todas las variables", p.locator("#tplDic .tpld").count() >= 19, p.locator("#tplDic .tpld").count())
    check("CF: ejemplo real (BAR VILLA) y fijo si falta", "BAR VILLA" in dic and "Ej.:" in dic, dic[:120])
    check("CF: sin campo de tags", p.locator("#tplTg").count() == 0)
    p.evaluate("()=>{ const t=document.querySelector('#tplTa'); t.setSelectionRange(0,0); }")
    p.click("#tplDic [data-v=lugar]"); p.wait_for_timeout(200)
    check("CF: tocar una fila del diccionario la suma", p.locator("#tplTa").input_value().startswith("{lugar}"))
    p.click("[data-act=tplVolver]"); p.wait_for_timeout(300)
    # 4) Editor del posteo: tags
    p.click("[data-act=hojaTpl][data-k=ig]"); p.wait_for_timeout(400)
    tg = p.locator("#tplTg")
    check("IG: campo de tags con los de fábrica", tg.input_value() == "{generos} {zona} #musicaenvivo #toque #toqueok {barrio}", tg.input_value())
    check("IG: Quedan = tags de la fecha", p.inner_text("#tplTgR") == "#rock #experimental #experiencia #caba #musicaenvivo #toque #toqueok #VillaCrespo", p.inner_text("#tplTgR"))
    check("IG: diccionario con ejemplo de hashtags", "#VillaCrespo" in p.inner_text("#tplDic"))
    tg.fill("{generos} #vivo {nada} Buenos Aires")
    p.wait_for_timeout(200)
    check("IG: aviso de variable de tags que no existe", "{nada}" in p.inner_text("#tplTgAv"))
    check("IG: palabras sueltas con #", p.inner_text("#tplTgR") == "#rock #experimental #experiencia #vivo #Buenos #Aires", p.inner_text("#tplTgR"))
    tg.fill("{generos} #vivo")
    p.evaluate("()=>{ const t=document.querySelector('#tplTg'); t.setSelectionRange(t.value.length, t.value.length); }")
    p.click("summary:has-text('Variables de tags')"); p.wait_for_timeout(200)
    check("IG: diccionario de tags con ejemplo real", "#VillaCrespo" in p.inner_text("#tplDicT") and "#BarVilla" in p.inner_text("#tplDicT"), p.inner_text("#tplDicT")[:200])
    p.click("#tplDicT [data-v=bandas]"); p.wait_for_timeout(200)
    check("IG: tocar variable de tags la suma con espacio", tg.input_value() == "{generos} #vivo {bandas}", tg.input_value())
    pv = p.inner_text("#tplPv")
    check("IG: vista previa con los tags nuevos", "#rock #experimental #experiencia #vivo #Uno #ALMAREAS #WANG" in pv, pv.splitlines()[-2:])
    tg.fill("   ")
    p.click("[data-act=guardarTpl]"); p.wait_for_timeout(500)
    check("IG: tags vacíos no se guardan", "tpl" not in dbq().get("config/general", {}))
    tg.fill("{generos}   #vivo {bandas}")
    p.click("[data-act=guardarTpl]"); p.wait_for_timeout(900)
    cg = dbq().get("config/general", {})
    check("IG: guardado tpl.igT (sin ig ni cf)", cg.get("tpl") == {"igT": "{generos} #vivo {bandas}"}, cg.get("tpl"))
    check("Configuraciones: tags personalizados", "tags personalizados" in p.inner_text("#main"))
    t = p.evaluate("id => __T.ig(id)", "fA")
    check("posteo con los tags nuevos", "#rock #experimental #experiencia #vivo #Uno #ALMAREAS #WANG" in t, t.splitlines()[-2])
    tplG = dbq()["config/general"]
    # 5) Valores de fábrica: vuelve todo y tpl sale
    p.click("[data-act=hojaTpl][data-k=ig]"); p.wait_for_timeout(400)
    p.click("[data-act=tplFab]"); p.wait_for_timeout(200)
    check("Valores de fábrica también en los tags", p.locator("#tplTg").input_value() == "{generos} {zona} #musicaenvivo #toque #toqueok {barrio}")
    p.click("[data-act=guardarTpl]"); p.wait_for_timeout(900)
    check("Valores de fábrica guardados: sin tpl", "tpl" not in dbq().get("config/general", {}))
    rs = [v for k, v in dbq().items() if k.startswith("respaldos/")]
    check("respaldo con los tags de antes", any(r.get("datos", {}).get("tpl", {}).get("igT") == "{generos} #vivo {bandas}" and "Plantillas de texto" in r.get("nota", "") for r in rs), [r.get("nota") for r in rs])
    ctx.close()
    # 6) Otra banda toma los tags guardados
    DB["config/general"] = tplG
    c2, q = abrir(NUEVO, "u2")
    check("otra banda: posteo con los tags guardados", "#vivo #Uno #ALMAREAS #WANG" in q.evaluate("id => __T.ig(id)", "fA"))
    c2.close(); br.close()
print(f"\n{sum(res)}/{len(res)} OK" + (" · ERRORES JS: " + " | ".join(errs) if errs else ""))
