# Prueba de v0.5.0: Radar (pantalla de inicio con las fechas cercanas) + R2 (Localidad / Municipio del local, catálogo de
# Localidades / Municipios desde Georef y "Completar Localidad de los locales" en Planillas).
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.5.0.py  (index.html se lee de /home/claude/toque)
# 1) Abre con el Radar; Tu Barrio (sub-zonas de la banda) y Tu Localidad (Busco en + aviso); pestañas de tiempo con los grupos
#    esperados (lunes a domingo), flechas, deslizar, canceladas y fechas de más de 2 meses. 2) Accesos: 6ta pestaña y 3er botón
#    de Fechas. 3) Ajustes: abrir con el Radar Sí / No (usuarios/{uid}.radar) y Personalizar Radar. 4) Local: Localidad /
#    Municipio que completa el mapa (copia de la edición sin loca). 5) Catálogo (admin): a mano y desde Georef (simulado).
# 6) Planillas: Completar Localidad (mapa simulado) → Revisar → Aplicar. 7) Invitad@: Radar y Ajustes (solo Radar). 8) Demo.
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
    if u.startswith("https://toque.test/datos/localidades-pba.json"):   # v0.5.2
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
    cuenta = lambda: p.eval_on_selector_all("#rdT [data-rdt]", "l => Object.fromEntries(l.map(x => [x.dataset.rdt, +x.querySelector('b').textContent]))")
    act = lambda: p.eval_on_selector("#rdT .on", "x => x.dataset.rdt")
    ids = lambda: p.eval_on_selector_all("#rdC [data-fecha]", "l => l.map(x => x.dataset.fecha)")
    nz = lambda d: {k:v for k,v in d.items() if v}
    # 1) Abre con el Radar
    check("abre con el Radar (h1 y pestaña de abajo)", p.inner_text("#main h1") == "Radar" and p.get_attribute("#tabbar [data-tab=radar]", "class") == "on")
    check("6 pestañas abajo", len(p.query_selector_all("#tabbar [data-tab]")) == 6)
    check("Tu Barrio elegida (la banda tiene sub-zona)", p.get_attribute("[data-rdp=b]", "class") == "on")
    check("criterio: Barrios de Mi banda: Palermo", "Barrios de Mi banda: Palermo" in p.inner_text(".rdcr"), p.inner_text(".rdcr"))
    c = cuenta(); check("Tu Barrio: cantidades por pestaña", nz(c) == EXP_B, (c, EXP_B))
    primera = next(k for k in ["hoy","man","sem","sig","prox"] if EXP_B.get(k))
    check("abre en la 1ra pestaña con fechas", act() == primera, act())
    check("Hoy: fecha de hoy con tarjeta completa", "fA" in ids() and p.query_selector("#rdC .item.post") is not None, ids())
    check("fecha a más de 2 meses no aparece", not any("fG" in x for x in [ids()]))
    p.screenshot(path="/tmp/pt/v050-radar.png", full_page=True)
    # flechas (PC) y deslizar
    p.click(".rdf.b"); p.wait_for_timeout(300); check("flecha › → Mañana", act() == "man", act())
    p.click(".rdf.a"); p.wait_for_timeout(300); check("flecha ‹ → Hoy", act() == "hoy", act())
    sw = lambda x0, x1: p.evaluate("""([x0, x1]) => { const w = document.querySelector('#rdW'), T = (x) => new Touch({identifier:1, target:w, clientX:x, clientY:400});
      w.dispatchEvent(new TouchEvent('touchstart', {touches:[T(x0)], changedTouches:[T(x0)], bubbles:true}));
      w.dispatchEvent(new TouchEvent('touchend', {touches:[], changedTouches:[T(x1)], bubbles:true})); }""", [x0, x1])
    sw(300, 120); p.wait_for_timeout(300); check("deslizar a la izquierda → Mañana", act() == "man", act())
    sw(120, 300); p.wait_for_timeout(300); check("deslizar a la derecha → Hoy", act() == "hoy", act())
    sw(8, 300); p.wait_for_timeout(300); check("desde el borde no pasa (gesto Atrás)", act() == "hoy", act())
    # canceladas en las 4 primeras, no en Próximas semanas
    g_f = grupo(D(2)); p.click(f"[data-rdt={g_f}]"); p.wait_for_timeout(300)
    check("cancelada marcada en " + g_f, "fF" in ids() and "Cancelada" in p.inner_text("#rdC"), ids())
    p.click("[data-rdt=prox]"); p.wait_for_timeout(300)
    check("Próximas semanas: compactas y sin la cancelada", "fH" not in ids() and ("fE" in ids()) == (grupo(D(20)) == "prox") and (not ids() or p.query_selector("#rdC .rdk") is not None), ids())
    # Tu Localidad (Busco en) con aviso
    p.click("[data-rdp=l]"); p.wait_for_timeout(300)
    c = cuenta(); check("Tu Localidad: cantidades (Busco en)", nz(c) == EXP_L, (c, EXP_L))
    check("aviso Personalizar Radar", "Para mejorar la precisión" in p.inner_text("#main"))
    p.click(f"[data-rdt={grupo(D(0))}]"); p.wait_for_timeout(300)
    check("📍 Tu barrio en las de Palermo", "📍 Tu barrio" in p.inner_text("#rdC"))
    # 2) Accesos: Fechas → 3er botón
    p.click("#tabbar [data-tab=fechas]"); p.wait_for_timeout(500)
    segs = p.eval_on_selector_all("#main .seg.s4 button", "l => l.map(x => x.innerText.replace(/\\n/g,' '))")
    check("Fechas: botonera Fechas · Calendario · Radar · Mejores locales", segs == ["Fechas","Calendario","Radar","Mejores locales"], segs)
    p.click("#main .seg.s4 [data-tab=radar]"); p.wait_for_timeout(400)
    check("3er botón → Radar (y la pestaña de abajo)", p.inner_text("#main h1") == "Radar" and p.get_attribute("#tabbar [data-tab=radar]", "class") == "on")
    p.click("#main .seg.s4 [data-segfl=cal]"); p.wait_for_timeout(400)
    check("desde el Radar, Calendario → pestaña Fechas", p.get_attribute("#tabbar [data-tab=fechas]", "class") == "on" and p.query_selector(".cal") is not None)
    p.evaluate("history.back()"); p.wait_for_timeout(400)
    check("Atrás vuelve al Radar", p.inner_text("#main h1") == "Radar", p.inner_text("#main h1"))
    # abrir una fecha desde el Radar y volver
    p.click("[data-rdp=b]"); p.wait_for_timeout(300); p.click("[data-rdt=hoy]"); p.wait_for_timeout(300)
    p.click("#rdC [data-fecha=fA]"); p.wait_for_timeout(500); p.click("#hd [data-act=back]"); p.wait_for_timeout(400)
    check("Volver desde la fecha → Radar", p.inner_text("#main h1") == "Radar")
    p.click("[data-act=rdSeguir]"); p.wait_for_timeout(400)
    check("Seguir a Mi banda ›", p.get_attribute("#tabbar [data-tab=banda]", "class") == "on")
    # 3) Ajustes
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(400); p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(400)
    check("Ajustes: sección Radar", "Abrir TOQUE con el Radar" in p.inner_text("#shin"))
    p.click("#shin [data-rdon='0']"); p.wait_for_timeout(500)
    r = dbq().get("usuarios/u1", {}).get("radar")
    check("Radar apagado → usuarios/u1.radar.on = false", r and r["on"] is False and r["p"] is False, r)
    recargar(); check("al reabrir: Mi banda (no el Radar)", p.get_attribute("#tabbar [data-tab=banda]", "class") == "on", p.inner_text("#main h1")[:40])
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(400); p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(400)
    p.click("#shin [data-rdon='1']"); p.wait_for_timeout(400)
    p.click("#shin [data-act=radarP]"); p.wait_for_timeout(600)
    ch = lambda c: p.eval_on_selector_all(f"#rdS{c} .chip.on", "l => l.map(x => x.dataset['rd' + '" + c + "'])")
    check("Personalizar: Palermo marcado y Busco en en Tu Localidad", ch("b") == ["Palermo"] and set(ch("l")) == set(ZS), (ch("b"), ch("l")))
    p.fill("#rdFb", "more"); p.wait_for_timeout(200); p.click("#rdSb [data-rdb=Moreno]"); p.wait_for_timeout(200)
    for z in ZS: p.click(f"#rdSl [data-rdl='{z}']"); p.wait_for_timeout(80)
    p.fill("#rdFl", "beri"); p.wait_for_timeout(200); p.click("#rdSl [data-rdl=Berisso]"); p.wait_for_timeout(200)
    p.click("#shin [data-act=rdGuardar]"); p.wait_for_timeout(500)
    r = dbq()["usuarios/u1"]["radar"]
    check("Guardar → radar {on, p, b, l} (v0.5.1: + x, xe)", r == {"on":True, "p":True, "b":["Palermo","Moreno"], "l":["Berisso"], "x":[], "xe":True}, r)
    p.click("#tabbar [data-tab=radar]"); p.wait_for_timeout(500)
    p.click("[data-rdp=l]"); p.wait_for_timeout(300)
    c = cuenta(); check("Tu Localidad = solo Berisso (fD)", sum(c.values()) == 1 and "Tus localidades: Berisso" in p.inner_text(".rdcr"), c)
    p.click("[data-rdp=b]"); p.wait_for_timeout(300)
    c = cuenta(); check("Tu Barrio = Palermo + Moreno", sum(c.values()) == sum(EXP_B.values()) + 1, (c, EXP_B))
    # 4) Local: Localidad / Municipio que completa el mapa
    p.evaluate("() => { document.querySelector('#tabbar [data-tab=fechas]').click(); }"); p.wait_for_timeout(400)
    p.click("#main [data-segfl=locales]"); p.wait_for_timeout(600)
    p.click("#main [data-loc=l1]"); p.wait_for_timeout(500)
    check("local: hero sin localidad todavía", "Bar Palermo" in p.inner_text("#main h1"))
    p.click("[data-act=editLocal]"); p.wait_for_timeout(500)
    # v0.5.2: en CABA ya no hay Localidad: el Barrio se elige de la lista (lo completa el mapa si está vacío)
    check("hoja del local (CABA): buscador de Barrio, sin Localidad", p.query_selector("#eBc.cbq") is not None and p.query_selector("#eLo") is None)
    p.click("#eBc"); p.fill("#eBc", ""); p.click("#eN"); p.wait_for_timeout(200)
    p.click("#eDiV [data-act=verDir]"); p.wait_for_timeout(800)
    check("verificar → completa el Barrio Palermo", p.eval_on_selector("#eBc", "e => e.dataset.v") == "Palermo" and "Completado por el mapa" in p.inner_text("#eDiV"), p.inner_text("#eDiV"))
    p.click("#shin [data-act=guardarLocal]"); p.wait_for_timeout(700)
    d = dbq(); l1 = d["locales/l1"]; vs = [v for k, v in d.items() if k.startswith("locales/l1/versiones/")]
    check("local guardado (barrio Palermo, sin loca)", l1.get("barrio") == "Palermo" and not l1.get("loca"), l1)
    check("la copia de la edición no lleva loca (14 campos; sin cambios no hay copia)", not vs or "loca" not in vs[-1]["antes"] and len(vs[-1]["antes"]) == 14, vs and list(vs[-1]["antes"].keys()))
    # 5) Catálogo (admin)
    p.click("#hd [data-act=back]"); p.wait_for_timeout(400)
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(400); p.click("#shin [data-act=irAdmin]"); p.wait_for_timeout(900)
    check("Administración: Localidades / Partidos", "Localidades / Partidos" in p.inner_text("#main"))
    p.click("[data-act=hojaCfgLoca]"); p.wait_for_timeout(500)
    p.fill("#cloA", "Lomas de Zamora, Buenos Aires\nQuilmes, Buenos Aires"); p.click("[data-act=cloAgregar]"); p.wait_for_timeout(200)
    p.click("[data-act=cloGeoref]"); p.wait_for_timeout(1200)
    check("Georef (simulado): suma municipios", "nuevo" in p.inner_text("#cloE"), p.inner_text("#cloE"))
    p.click("[data-act=cloGuardar]"); p.wait_for_timeout(600)
    cl = dbq().get("config/localidades", {}).get("l", [])
    check("config/localidades guardado (a mano + Georef + CABA)", {"Lomas de Zamora","Quilmes","La Matanza","Morón","Moreno","Ciudad Autónoma de Buenos Aires"} <= {x["n"] for x in cl}, [x["n"] for x in cl])
    # 6) Planillas: Completar Localidad
    p.click("[data-act=irPlanillas]"); p.wait_for_timeout(800)
    check("Planillas: sección Completar Partido y Localidad", "Completar Partido y Localidad" in p.inner_text("#main"))
    p.click("[data-act=vtIniciar]"); p.wait_for_timeout(2500)
    rv = p.inner_text("#plRes") if p.query_selector("#plRes") else ""
    check("mapa → La Matanza / San Justo para Galpón Matanza (revisión)", "Partido → La Matanza" in rv and "Localidad → San Justo" in rv, rv[:300])
    p.click("[data-act=plAplicar]"); p.wait_for_timeout(400)
    if p.query_selector("[data-preg='1']"): p.click("[data-preg='1']")
    else: p.click("[data-act=advSi]") if p.query_selector("[data-act=advSi]") else None
    p.wait_for_timeout(1200)
    check("aplicado: locales/l4 part La Matanza, loca San Justo", (dbq()["locales/l4"].get("part"), dbq()["locales/l4"].get("loca")) == ("La Matanza", "San Justo"), dbq()["locales/l4"])
    # 7) Invitad@
    p.evaluate("localStorage.setItem('__ANON','1'); localStorage.setItem('__U','anon1')"); recargar()
    check("Invitad@: abre con el Radar, Tu Localidad", p.inner_text("#main h1") == "Radar" and p.get_attribute("[data-rdp=l]", "class") == "on")
    check("Invitad@: pestañas Radar, Fechas y Buscar", p.eval_on_selector_all("#tabbar [data-tab]:not([hidden])", "l => l.map(x => x.dataset.tab)") == ["radar","fechas","buscar"])
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(400); p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(400)
    t = p.inner_text("#shin")
    check("Invitad@: Ajustes solo con el Radar", "Abrir TOQUE con el Radar" in t and "ícono" not in t, t[:200])
    p.click("#shin [data-rdon='0']"); p.wait_for_timeout(300)
    check("Invitad@: se guarda en el dispositivo", json.loads(p.evaluate("localStorage.getItem('toque_radar_inv')"))["on"] is False)
    neg = p.evaluate("window.__ANON_NEG||[]")
    check("Invitad@: no lee ni escribe lo que no debe", not neg, neg)
    p.evaluate("localStorage.removeItem('__ANON'); localStorage.setItem('__U','u1')")
    # 8) Demo
    p.evaluate("z => { localStorage.setItem('toque_modo','demo'); localStorage.setItem('toque_busco_demo', JSON.stringify(z)); }", ZS); recargar()
    check("demo: abre con el Radar", p.inner_text("#main h1") == "Radar", p.inner_text("#main h1"))
    p.screenshot(path="/tmp/pt/v050-demo.png", full_page=True)
    p.set_viewport_size({"width":360, "height":700}); p.wait_for_timeout(300)
    tb = p.eval_on_selector_all("#tabbar [data-tab]", "l => l.map(x => x.scrollWidth <= x.clientWidth + 1)")
    check("360 px: las 6 pestañas entran", all(tb), tb)
    p.screenshot(path="/tmp/pt/v050-360.png")
    check("sin errores de página", not errs, errs[:3])
    br.close()
print(f"{sum(res)}/{len(res)} comprobaciones")
