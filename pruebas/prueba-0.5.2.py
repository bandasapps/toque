# Prueba de v0.5.2: Partido y Localidad normalizados (Prov. de Buenos Aires, nómina de Georef en datos/localidades-pba.json),
# Barrios de CABA de la lista oficial y "Municipio" → "Partido".
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.5.2.py  (index.html se lee de /home/claude/toque)
# 1) Local viejo (loca = partido) → Partido; Localidad con las del Partido primero; elegir una de otro partido corrige el
#    Partido; cambiar el Partido vacía la Localidad ajena; Enter, texto que no está, texto exacto; Zona Rosario / CABA / BA;
#    guardado (copia sin part ni loca). 2) CABA: barrio no oficial se conserva sin tocar; buscar y elegir; texto libre no.
# 3) Verificar en el mapa completa Partido y Localidad. 4) Planillas: Completar Partido y Localidad. 5) Mi banda: barrios de
# CABA con buscador; Zona Buenos Aires con Partido y Localidad. 6) Personalizar Radar con la nómina. Sin "Municipio".
import json, datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
HOY = datetime.datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
D = lambda n: (HOY + datetime.timedelta(days=n)).isoformat()
def banda(n, gen=("Rock",), **o):
    d = {"nombre":n, "generos":list(gen), "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p2", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(o); return d
def local(n, zona, **o):
    d = {"nombre":n, "zona":zona, "tipo":"bar", "ig":"", "carta":"", "comida":"nc", "acceso":"nc", "bano":"nc", "creador":"u2", "por":"u2", "ver":"", "creado":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(o); return d
def fecha(org, dia, loc, zona="CABA", tipo="cerrada", hora="23:30", **o):
    d = {"org":org, "tipo":tipo, "fecha":dia, "hora":hora, "zona":zona, "local":"bar", "lugar":"", "loc":loc,
         "menores":{"t":"ne", "h":22}, "grilla":[{"id":org}], "libres":0 if tipo=="cerrada" else 1, "generos":["Rock"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
# Grupos esperados (lunes a domingo)
dw = HOY.weekday(); FS = D(6 - dw); LS = D(7 - dw); DS = D(13 - dw)
TOPE = (lambda d: d.replace(year=d.year + (d.month + 2 - 1) // 12, month=(d.month + 2 - 1) % 12 + 1))(HOY).isoformat()
def grupo(k):
    if k == D(0): return "hoy"
    if k == D(1): return "man"
    if k <= FS: return "sem"
    if LS <= k <= DS: return "sig"
    return "prox"
DB = {"bandas/u1":banda("Uno", subz=["Palermo"]), "bandas/u2":banda("Dos"), "admins/u1":{"nombre":"Uno"},
      "equipos/u1":{"musicos":[], "equipoZonas":[], "actualizada":{"__ts":1}, "subz":["Palermo"], "subzOc":False},
      "locales/l1":local("Bar Palermo", "CABA", barrio="Palermo", dir="Thames 1234"),
      "locales/l2":local("Club Moreno", "Buenos Aires", barrio="Moreno", loca="Moreno"),
      "locales/l3":local("Sala Berisso", "La Plata", loca="Berisso"),
      "locales/l4":local("Galpón Matanza", "Buenos Aires", dir="Mitre 500"),
      "locales/l5":local("Otro Galpón", "Buenos Aires", dir="Mitre 500", barrio="Centro"),
      "locales/l6":local("Bar Soho", "CABA", barrio="Palermo Soho"),
      "fechas/fA": fecha("u2", D(0), "l1"), "fechas/fB": fecha("u2", D(1), "l2", "Buenos Aires"),
      "fechas/fC": fecha("u2", D(3), "l1"), "fechas/fD": fecha("u2", D(8), "l3", "La Plata"),
      "fechas/fE": fecha("u2", D(20), "l1", tipo="busca"), "fechas/fF": fecha("u2", D(2), "l1", cancelada={"__ts":2}),
      "fechas/fG": fecha("u2", D(75), "l1"), "fechas/fH": fecha("u2", D(30), "l1", cancelada={"__ts":2})}
EXP_B = {}; EXP_L = {}
for k, f in DB.items():
    if not k.startswith("fechas/") or f["fecha"] > TOPE: continue
    g = grupo(f["fecha"])
    if f.get("cancelada") and g == "prox": continue
    if f["loc"] == "l1": EXP_B[g] = EXP_B.get(g, 0) + 1
    if f["zona"] in ZS: EXP_L[g] = EXP_L.get(g, 0) + 1
GEO = {"thames": {"road":"Thames","house_number":"1234","suburb":"Palermo","state":"Ciudad Autónoma de Buenos Aires","country":"Argentina"},
       "mitre": {"road":"Mitre","house_number":"500","city":"San Justo","county":"Partido de La Matanza","state":"Buenos Aires","country":"Argentina"}}
GEOREF = {"municipios":[{"nombre":"La Matanza","provincia":{"nombre":"Buenos Aires"}},{"nombre":"Morón","provincia":{"nombre":"Buenos Aires"}},{"nombre":"Moreno","provincia":{"nombre":"Buenos Aires"}}]}
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/datos/localidades-pba.json"):
        return r.fulfill(body=open("/home/claude/toque/datos/localidades-pba.json", encoding="utf-8").read(), content_type="application/json")
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    if u.startswith("https://nominatim.openstreetmap.org/"):
        q = u.lower(); a = GEO["thames"] if "thames" in q else GEO["mitre"] if "mitre" in q else None
        return r.fulfill(body=json.dumps([{"address":a}] if a else []), content_type="application/json", headers={"Access-Control-Allow-Origin":"*"})
    if u.startswith("https://apis.datos.gob.ar/georef/api/v2.0/municipios"):
        return r.fulfill(body=json.dumps(GEOREF), content_type="application/json", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":412,"height":800}, timezone_id="America/Argentina/Buenos_Aires"); ctx.route("**/*", route)
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.__ANON=localStorage.getItem('__ANON')==='1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}'); localStorage.setItem('toque_busco_inv', '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1800)
    dbq = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    def recargar(): p.reload(); p.wait_for_timeout(1800)

    sel = lambda s, v: p.evaluate("([s, v]) => { const e = document.querySelector(s); e.value = v; e.dispatchEvent(new Event('change', {bubbles:true})); }", [s, v])
    dv = lambda s: p.eval_on_selector(s, "e => e.dataset.v")
    ops = lambda s: p.eval_on_selector_all(s + "L .cbo", "l => l.map(x => [x.dataset.n, x.dataset.p])")
    def escribir(s, t):
        p.click(s); p.fill(s, t); p.wait_for_timeout(250)
    def elegir(s, n):
        p.click(f"{s}L .cbo[data-n='{n}']"); p.wait_for_timeout(250)
    # 0) arranca sin errores y la nómina se lee
    p.evaluate("() => { document.querySelector('#tabbar [data-tab=fechas]').click(); }"); p.wait_for_timeout(400)
    p.click("#main [data-segfl=locales]"); p.wait_for_timeout(700)
    # 1) local viejo de la provincia: loca = partido (v0.5.0) → Partido
    p.click("#main [data-loc=l2]"); p.wait_for_timeout(500)
    check("hero: el partido viejo igual al barrio no se repite", p.inner_text("#main .hero").count("Moreno") == 2, p.inner_text("#main .hero"))
    p.click("[data-act=editLocal]"); p.wait_for_timeout(600)
    check("Editar: Partido = Moreno, Localidad vacía, Barrio libre", dv("#ePa") == "Moreno" and dv("#eLo") == "" and p.input_value("#eBa") == "Moreno", (dv("#ePa"), dv("#eLo")))
    p.click("#eLo"); p.wait_for_timeout(300)
    o = ops("#eLo"); check("Localidad con Partido elegido: primero las de Moreno", o and all(x[1] == "Moreno" for x in o[:6]) and o[6][1] != "Moreno" and "En Moreno" in p.inner_text("#eLoL"), o[:8])
    escribir("#eLo", "haed"); o = ops("#eLo"); p.eval_on_selector("#eLo", "e => e.scrollIntoView({block:'start'})"); p.wait_for_timeout(150); p.screenshot(path="/tmp/pt/v052-lista.png")
    check("buscar 'haed' → Haedo (Morón) en 'De otros partidos'", ["Haedo", "Morón"] in o and "De otros partidos" in p.inner_text("#eLoL"), o)
    elegir("#eLo", "Haedo")
    check("elegir Haedo → Partido se corrige a Morón", dv("#eLo") == "Haedo" and dv("#ePa") == "Morón" and p.input_value("#ePa") == "Morón" and "Partido corregido" in p.inner_text("#eLoN"), (dv("#ePa"), p.inner_text("#eLoN")))
    escribir("#ePa", "moren"); elegir("#ePa", "Moreno")
    check("Partido Moreno → la Localidad de Morón se vacía con aviso", dv("#eLo") == "" and "elegí la Localidad de nuevo" in p.inner_text("#eLoN"), p.inner_text("#eLoN"))
    escribir("#eLo", "ramos mej"); p.keyboard.press("Enter"); p.wait_for_timeout(250)
    check("Enter elige la primera: Ramos Mejía → La Matanza", dv("#eLo") == "Ramos Mejía" and dv("#ePa") == "La Matanza", (dv("#eLo"), dv("#ePa")))
    escribir("#eLo", "Pueblo Inventado"); p.click("#eN"); p.wait_for_timeout(250)
    check("texto que no está: vuelve a lo elegido y avisa", dv("#eLo") == "Ramos Mejía" and p.input_value("#eLo") == "Ramos Mejía" and "no está en la lista" in p.inner_text("#eLoN"), p.inner_text("#eLoN"))
    escribir("#eLo", "castelar"); p.click("#eN"); p.wait_for_timeout(250)
    check("texto exacto (sin tildes) al salir: Castelar → Morón", dv("#eLo") == "Castelar" and dv("#ePa") == "Morón", (dv("#eLo"), dv("#ePa")))
    sel("#eZ", "Rosario"); p.wait_for_timeout(200)
    check("Zona Rosario: Localidad libre, sin Partido", p.query_selector("#eLx") is not None and p.query_selector("#ePa") is None)
    sel("#eZ", "CABA"); p.wait_for_timeout(200)
    check("Zona CABA: buscador de barrios, sin Partido", p.query_selector("#eBc.cbq") is not None and p.query_selector("#ePa") is None and p.query_selector("#eBa") is None)
    sel("#eZ", "Buenos Aires"); p.wait_for_timeout(200)
    check("vuelta a Buenos Aires: Partido y Localidad", p.query_selector("#ePa") is not None and p.query_selector("#eLo") is not None)
    escribir("#eLo", "castelar"); elegir("#eLo", "Castelar")
    p.click("#shin [data-act=guardarLocal]"); p.wait_for_timeout(800)
    d = dbq(); l2 = d["locales/l2"]; vs = [v for k, v in d.items() if k.startswith("locales/l2/versiones/")]
    check("guardado: part Morón, loca Castelar, barrio Moreno", (l2.get("part"), l2.get("loca"), l2.get("barrio")) == ("Morón", "Castelar", "Moreno"), (l2.get("part"), l2.get("loca"), l2.get("barrio")))
    check("la copia de la edición no lleva part ni loca (14 campos)", vs and "part" not in vs[-1]["antes"] and "loca" not in vs[-1]["antes"] and len(vs[-1]["antes"]) == 14)
    check("hero: Castelar (Morón)", "Castelar (Morón)" in p.inner_text("#main .hero"), p.inner_text("#main .hero"))
    # 2) local de CABA: barrio de la lista
    p.click("#hd [data-act=back]"); p.wait_for_timeout(400)
    p.click("#main [data-loc=l6]"); p.wait_for_timeout(500); p.click("[data-act=editLocal]"); p.wait_for_timeout(600)
    check("CABA con barrio no oficial: vacío y aviso", dv("#eBc") == "" and "Palermo Soho" in p.inner_text("#eBcN"), p.inner_text("#eBcN"))
    p.click("#shin [data-act=cerrar]"); p.wait_for_timeout(300)
    if p.query_selector("[data-act=advSi]"): p.click("[data-act=advSi]"); p.wait_for_timeout(300)
    check("sin tocar el barrio, no se pierde (no hubo cambios)", dbq()["locales/l6"].get("barrio") == "Palermo Soho")
    p.click("[data-act=editLocal]"); p.wait_for_timeout(600)
    escribir("#eBc", "villa cre"); o = ops("#eBc"); p.screenshot(path="/tmp/pt/v052-caba.png")
    check("buscar 'villa cre' → Villa Crespo", o and o[0][0] == "Villa Crespo", o)
    escribir("#eBc", "Palermo Hollywood"); p.click("#eN"); p.wait_for_timeout(250)
    check("CABA: texto libre no se acepta", dv("#eBc") == "" and "no está en la lista" in p.inner_text("#eBcN"))
    escribir("#eBc", "palermo"); p.click("#eN"); p.wait_for_timeout(250)
    check("CABA: 'palermo' → Palermo", dv("#eBc") == "Palermo" and p.input_value("#eBc") == "Palermo")
    p.click("#shin [data-act=guardarLocal]"); p.wait_for_timeout(800)
    check("CABA guardado: barrio Palermo, sin partido", dbq()["locales/l6"].get("barrio") == "Palermo" and not dbq()["locales/l6"].get("part"), dbq()["locales/l6"])
    # 3) mapa: Mitre 500 → San Justo (La Matanza)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(400)
    p.click("#main [data-loc=l4]"); p.wait_for_timeout(500); p.click("[data-act=editLocal]"); p.wait_for_timeout(600)
    p.click("#eDiV [data-act=verDir]"); p.wait_for_timeout(900)
    check("verificar → Partido La Matanza y Localidad San Justo", dv("#ePa") == "La Matanza" and dv("#eLo") == "San Justo" and "Completado por el mapa" in p.inner_text("#eDiV"), (dv("#ePa"), dv("#eLo"), p.inner_text("#eDiV")))
    p.click("#shin [data-act=guardarLocal]"); p.wait_for_timeout(800)
    check("guardado l4: La Matanza / San Justo", (dbq()["locales/l4"].get("part"), dbq()["locales/l4"].get("loca")) == ("La Matanza", "San Justo"))
    # 4) Planillas: Completar Partido y Localidad (l5)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(400)
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(400); p.click("#shin [data-act=irAdmin]"); p.wait_for_timeout(900)
    t = p.inner_text("#main"); check("Administración: Localidades / Partidos (sin 'Municipio')", "Localidades / Partidos" in t and "unicipio" not in t)
    p.click("[data-act=irPlanillas]"); p.wait_for_timeout(800)
    t = p.inner_text("#main"); check("Planillas: Completar Partido y Localidad (sin 'Municipio')", "Completar Partido y Localidad" in t and "unicipio" not in t)
    p.click("[data-act=vtIniciar]"); p.wait_for_timeout(2600)
    rv = p.inner_text("#plRes") if p.query_selector("#plRes") else ""
    check("revisión: l5 → Partido La Matanza, Localidad San Justo", "Partido → La Matanza" in rv and "Localidad → San Justo" in rv, rv[:400])
    p.click("[data-act=plAplicar]"); p.wait_for_timeout(400)
    if p.query_selector("[data-preg='1']"): p.click("[data-preg='1']")
    elif p.query_selector("[data-act=advSi]"): p.click("[data-act=advSi]")
    p.wait_for_timeout(1200)
    l5 = dbq()["locales/l5"]; check("aplicado l5 (barrio Centro se conserva)", (l5.get("part"), l5.get("loca"), l5.get("barrio")) == ("La Matanza", "San Justo", "Centro"), l5)
    # 5) Mi banda → Lo básico
    p.evaluate("() => { document.querySelector('#tabbar [data-tab=banda]').click(); }"); p.wait_for_timeout(500)
    p.click("#main [data-paso=basico]") if p.query_selector("#main [data-paso=basico]") else None; p.wait_for_timeout(500)
    check("banda CABA: sub-zonas con buscador (Palermo)", p.query_selector("#bSZ0.cbq") is not None and dv("#bSZ0") == "Palermo" and p.query_selector("#bPa") is None)
    escribir("#bSZ1", "boed"); elegir("#bSZ1", "Boedo"); p.wait_for_timeout(1200)
    check("banda: barrio Boedo guardado", dbq()["bandas/u1"].get("subz") == ["Palermo", "Boedo"], dbq()["bandas/u1"].get("subz"))
    sel("#bZ", "Buenos Aires"); p.wait_for_timeout(300)
    check("banda Buenos Aires: Partido y Localidad; sub-zonas libres", p.query_selector("#bPa") is not None and p.query_selector("#bSZ0.cbq") is None)
    escribir("#bLo", "haedo"); elegir("#bLo", "Haedo"); p.wait_for_timeout(1400)
    b = dbq()["bandas/u1"]; check("banda guardada: part Morón, loca Haedo", (b.get("zona"), b.get("part"), b.get("loca")) == ("Buenos Aires", "Morón", "Haedo"), (b.get("zona"), b.get("part"), b.get("loca")))
    # 6) Personalizar Radar: buscar una localidad de la nómina
    p.evaluate("() => { document.querySelector('#tabbar [data-tab=fechas]').click(); }"); p.wait_for_timeout(500)
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(400); p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(400)
    p.click("#shin [data-act=radarP]"); p.wait_for_timeout(700)
    p.fill("#rdFl", "trujui"); p.wait_for_timeout(300)
    check("Personalizar Radar: busca Trujui (Moreno)", "Trujui" in p.inner_text("#rdSl"), p.inner_text("#rdSl")[:200])
    check("Personalizar Radar sin 'municipio'", "unicipio" not in p.inner_text("#shin"))
    p.screenshot(path="/tmp/pt/v052-fin.png")
    # 7) Demo
    p.evaluate("localStorage.clear()"); p.goto("https://toque.test/"); p.wait_for_timeout(1500)
    br.close()
print("\nErrores de página:", errs)
print(f"{sum(res)} de {len(res)} OK")
