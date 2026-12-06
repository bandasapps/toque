# Prueba de v0.5.1: Radar con pestañas renombradas (En "tus Barrios", En "Tu Localidad"), leyenda nueva en las dos, 3ra pestaña
# Por Bandas (todas las zonas, buscador por nombre de banda) y Excluir bandas (Personalizar Radar + casilla del Radar).
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.5.1.py  (index.html se lee de /home/claude/toque)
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

ZS = ["CABA","Buenos Aires"]
DB = {"bandas/u1":banda("Uno", subz=["Palermo"]), "bandas/u2":banda("Dos"), "bandas/u3":banda("Los Tres"), "admins/u1":{"nombre":"Uno"},
      "equipos/u1":{"musicos":[], "equipoZonas":[], "actualizada":{"__ts":1}, "subz":["Palermo"], "subzOc":False},
      "locales/l1":local("Bar Palermo", "CABA", barrio="Palermo"),
      "locales/l2":local("Club Moreno", "Buenos Aires", barrio="Moreno", loca="Moreno"),
      "locales/l3":local("Sala Berisso", "La Plata", loca="Berisso"),
      "fechas/fA": fecha("u2", D(0), "l1"), "fechas/fB": fecha("u3", D(1), "l2", "Buenos Aires"),
      "fechas/fC": fecha("u3", D(0), "l3", "La Plata"),
      "fechas/fD": fecha("u1", D(2), "l1", grilla=[{"id":"u1"},{"id":"u3"}]),
      "fechas/fE": fecha("u2", D(3), "l1", grilla=[{"id":"u2"},{"id":"u3"}])}
errs, res = [], []
def route(r):
    u = r.request.url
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
    total = lambda: sum(p.eval_on_selector_all("#rdT [data-rdt] b", "l => l.map(x => +x.textContent)"))
    nTab = lambda k: p.eval_on_selector(f"[data-rdp={k}] .n", "x => x.textContent")
    def todas():   # ids de todas las pestañas de tiempo
        out = []
        for k in ["hoy","man","sem","sig","prox"]:
            p.click(f"[data-rdt={k}]"); p.wait_for_timeout(150); out += p.eval_on_selector_all("#rdC [data-fecha]", "l => l.map(x => x.dataset.fecha)")
        return sorted(out)
    LEY = "Para mejorar la precisión se recomienda 'Personalizar Radar' en Ajustes."
    # 1) Nombres de las pestañas y leyenda
    nombres = p.eval_on_selector_all("#main .seg.rdp button", "l => l.map(x => { const c = x.cloneNode(true); c.querySelector('.n').remove(); return c.textContent; })")
    check("pestañas: En \"tus Barrios\" · En \"Tu Localidad\" · Por Bandas", nombres == ['En "tus Barrios"', 'En "Tu Localidad"', 'Por Bandas'], nombres)
    check("En \"tus Barrios\": leyenda literal", p.get_attribute("[data-rdp=b]", "class") == "on" and LEY in p.inner_text("#main"))
    check("leyenda vieja ya no está", "Para mejorar la precisión," not in p.inner_text("#main") and "💡" not in p.inner_text("#main"))
    p.click("[data-rdp=l]"); p.wait_for_timeout(300)
    check("En \"Tu Localidad\": leyenda literal", LEY in p.inner_text("#main"))
    check("En \"Tu Localidad\": fA, fB, fD, fE (sin La Plata)", todas() == ["fA","fB","fD","fE"])
    check("casilla Excluir bandas marcada por defecto, sin bandas elegidas → Elegir bandas", p.get_attribute("[data-rdxe]", "aria-checked") == "true" and "Elegir bandas" in p.inner_text(".rdxw"))
    # 2) Por Bandas: todas las zonas + buscador
    p.click("[data-rdp=bn]"); p.wait_for_timeout(300)
    check("Por Bandas: todas las zonas (también La Plata)", todas() == ["fA","fB","fC","fD","fE"])
    check("Por Bandas: sin leyenda y con 'Fechas de todas las zonas.'", LEY not in p.inner_text("#main") and "Fechas de todas las zonas." in p.inner_text("#main"))
    p.click("#rdQ"); p.keyboard.type("tres", delay=40); p.wait_for_timeout(300)
    check("buscador 'tres': fB, fC, fD, fE (Los Tres en la grilla)", nTab("bn") == "4" and total() == 4, (nTab("bn"), total()))
    check("el buscador no pierde el foco al escribir", p.evaluate("document.activeElement && document.activeElement.id") == "rdQ")
    p.fill("#rdQ", "TRÉS"); p.wait_for_timeout(300)
    check("buscador sin mayúsculas ni tildes", total() == 4, total())
    p.fill("#rdQ", "xyz"); p.wait_for_timeout(300)
    check("buscador sin resultados: aviso", total() == 0 and "Ninguna con una banda que tenga “xyz”" in p.inner_text("#rdC"), p.inner_text("#rdC"))
    p.fill("#rdQ", "dos"); p.wait_for_timeout(300)
    check("buscador 'dos': fA y fE", nTab("bn") == "2", nTab("bn"))
    p.screenshot(path="/tmp/pt/v051-porbandas.png", full_page=True)
    p.fill("#rdQ", ""); p.wait_for_timeout(300)
    # 3) Personalizar Radar → Excluir bandas
    p.click("[data-act=radarP]"); p.wait_for_timeout(700)
    chips = p.eval_on_selector_all("#rdSx [data-rdxb]", "l => l.map(x => x.dataset.rdxb)")
    check("Personalizar: sección Excluir bandas sin la propia", "Excluir bandas" in p.inner_text("#shin") and sorted(chips) == ["u2","u3"], chips)
    p.fill("#rdFx", "tres"); p.wait_for_timeout(200)
    check("buscar banda en Excluir", p.eval_on_selector_all("#rdSx [data-rdxb]", "l => l.map(x => x.dataset.rdxb)") == ["u3"])
    p.click("#rdSx [data-rdxb=u3]"); p.wait_for_timeout(200)
    check("contador · 1 excluida", "1 excluida" in p.inner_text("#rdNx"))
    p.click("#shin [data-act=rdGuardar]"); p.wait_for_timeout(600)
    r = dbq()["usuarios/u1"]["radar"]
    check("Guardar → radar.x = [u3], xe = true (barrios y localidades sin personalizar)", r.get("x") == ["u3"] and r.get("xe") is True and r["p"] is False, r)
    check("Radar: casilla con (1)", "(1)" in p.inner_text(".rdxw") and p.get_attribute("[data-rdxe]", "aria-checked") == "true")
    p.click("[data-rdp=bn]"); p.wait_for_timeout(300)
    check("Por Bandas con exclusión: fA y fD (la propia queda; fE tiene a Los Tres)", todas() == ["fA","fD"])
    p.click("[data-rdp=l]"); p.wait_for_timeout(300)
    check("En \"Tu Localidad\" con exclusión: fA y fD", todas() == ["fA","fD"])
    p.click("[data-rdp=b]"); p.wait_for_timeout(300)
    check("En \"tus Barrios\" con exclusión: fA y fD", todas() == ["fA","fD"])
    # 4) Desmarcar la casilla
    p.click("[data-rdxe]"); p.wait_for_timeout(500)
    r = dbq()["usuarios/u1"]["radar"]
    check("desmarcar → xe = false guardado (x se conserva)", r.get("xe") is False and r.get("x") == ["u3"], r)
    check("sin exclusión: vuelven fE", todas() == ["fA","fD","fE"])
    recargar(); p.click("[data-rdp=bn]"); p.wait_for_timeout(300)
    check("al reabrir: casilla desmarcada y todas en Por Bandas", p.get_attribute("[data-rdxe]", "aria-checked") == "false" and todas() == ["fA","fB","fC","fD","fE"])
    p.click("[data-rdxe]"); p.wait_for_timeout(400)
    # 5) Ajustes y Volver a lo de mi banda
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(400); p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(400)
    check("Ajustes: '1 banda excluida'", "1 banda excluida" in p.inner_text("#shin"), p.inner_text("#shin")[:300])
    p.click("#shin [data-act=radarP]"); p.wait_for_timeout(500); p.click("#shin [data-act=rdDefecto]"); p.wait_for_timeout(500)
    check("Volver a lo de mi banda conserva las excluidas", dbq()["usuarios/u1"]["radar"].get("x") == ["u3"])
    # 6) 360 px
    p.set_viewport_size({"width":360,"height":740}); p.click("#tabbar [data-tab=radar]"); p.wait_for_timeout(400)
    ov = p.evaluate("document.documentElement.scrollWidth > innerWidth")
    check("360 px: sin desborde", not ov)
    p.screenshot(path="/tmp/pt/v051-360.png", full_page=True)
    p.set_viewport_size({"width":412,"height":800})
    # 7) Invitad@
    p.evaluate("localStorage.setItem('__ANON','1'); localStorage.setItem('__U','anon1')"); recargar()
    p.click("[data-rdp=bn]"); p.wait_for_timeout(300)
    check("Invitad@: Por Bandas con todas", todas() == ["fA","fB","fC","fD","fE"])
    p.click("[data-act=radarP]"); p.wait_for_timeout(700)
    p.click("#rdSx [data-rdxb=u2]"); p.wait_for_timeout(200); p.click("#shin [data-act=rdGuardar]"); p.wait_for_timeout(500)
    loc = json.loads(p.evaluate("localStorage.getItem('toque_radar_inv')"))
    check("Invitad@: excluidas en el dispositivo", loc.get("x") == ["u2"] and loc.get("xe") is True, loc)
    p.click("[data-rdp=bn]"); p.wait_for_timeout(300)
    check("Invitad@: sin las de Dos", todas() == ["fB","fC","fD"])
    neg = p.evaluate("window.__ANON_NEG||[]")
    check("Invitad@: no lee ni escribe lo que no debe", not neg, neg)
    p.evaluate("localStorage.removeItem('__ANON'); localStorage.setItem('__U','u1')")
    # 8) Demo
    p.evaluate(f"localStorage.clear(); localStorage.setItem('toque_modo','demo'); localStorage.setItem('toque_busco_demo', '{json.dumps(ZS)}')"); recargar()
    t = p.inner_text("#main")
    check("demo: Radar con las 3 pestañas", "Por Bandas" in t and 'En "tus Barrios"' in t, t[:200])
    br.close()
check("sin errores de JavaScript", not errs, errs)
print(f"{sum(res)}/{len(res)} comprobaciones")
