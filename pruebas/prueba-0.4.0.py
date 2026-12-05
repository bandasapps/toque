# Prueba de v0.4.0: validación de la dirección guardada en el local (dirV, leyenda y Verificar de nuevo), tags #toque #toqueok
# #Barrio, género Experimental, Reportes, Planillas (exportar / importar zonas, sub-zonas, equipos, tipos y locales) y Respaldos.
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.4.0.py  (index.html se lee de /home/claude/toque)
# Nominatim (OpenStreetMap) se simula: "Mitre 3251" → Moreno, Provincia de Buenos Aires; "Corrientes" → CABA (Almagro).
import json, datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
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
DB = {"bandas/u1":banda("Uno", ig="uno.banda", subz=["Palermo"], links=["https://youtu.be/x"]), "bandas/u2":banda("ALMAREAS", subz=["Palermo Viejo", "Villa Crespo"]),
      "bandas/u3":banda("WANG", subz=["Almagro"]), "admins/u1":{"nombre":"Lucho"},
      "config/subzonas":{"l":[{"n":"Palermo"}], "x":["Almagro"], "por":"u1", "cuando":{"__ts":1}},
      "locales/LT":LOCAL("La Trinchera Cultural", zona="Buenos Aires", barrio="Moreno", dir="Av. Bartolomé Mitre 3251"),
      "locales/LV":LOCAL("Bar Villa", barrio="Villa Crespo", dir="Corrientes 5000"),
      "locales/LS":LOCAL("Sala Sin Datos"),
      "fechas/fK":fecha("u1", D(3), ["u1","u2"], loc="LV")}
GEO = {"mitre": {"road":"Avenida Bartolomé Mitre","house_number":"3251","town":"Moreno","county":"Partido de Moreno","state":"Buenos Aires","postcode":"B1744","country":"Argentina"},
       "corrientes": {"road":"Avenida Corrientes","house_number":"5000","suburb":"Villa Crespo","city":"Buenos Aires","state":"Ciudad Autónoma de Buenos Aires","postcode":"C1414","country":"Argentina"}}
GEOQ = []
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    if u.startswith("https://nominatim.openstreetmap.org/"):
        GEOQ.append(u); q = u.lower()
        a = GEO["mitre"] if "mitre" in q else GEO["corrientes"] if "corrientes" in q else None
        return r.fulfill(body=json.dumps([{"address":a}] if a else []), content_type="application/json", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":412,"height":760}, timezone_id="America/Argentina/Buenos_Aires", permissions=["clipboard-read","clipboard-write"], accept_downloads=True); ctx.route("**/*", route)
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    dbq = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    def tab(t):
        for _ in range(5):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(600)
    def admin():
        tab("fechas"); p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(900)
    def plan():
        if not p.query_selector("#plE"): admin(); p.click("[data-act=irPlanillas]"); p.wait_for_timeout(1000)
    def local(lid):
        tab("fechas"); p.click("[data-segfl=locales]"); p.wait_for_timeout(600); p.click(f"[data-loc={lid}]"); p.wait_for_timeout(500)

    # 1) Validación de la dirección: queda registrada aunque no cambie nada más
    local("LT"); p.click("[data-act=editLocal]"); p.wait_for_timeout(400)
    check("hoja: sin validación todavía", "Verificar la dirección en el mapa" in p.inner_text("#eDiV"))
    p.click("[data-act=verDir]"); p.wait_for_timeout(700)
    check("favorable: avisa que queda registrada", "queda registrada" in p.inner_text("#eDiV"), p.inner_text("#eDiV"))
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(800)
    dv = dbq()["locales/LT"].get("dirV")
    check("dirV guardado sin cambiar los datos", dv and dv["t"] == HOY.isoformat() and "Mitre 3251" in dv["n"] and "Prov. de Buenos Aires" in dv["n"], dv)
    check("con copia en Historial (ver)", dbq()["locales/LT"]["ver"] != "")
    check("ficha del local: leyenda", "Dirección validada en el mapa (OpenStreetMap) el " + HOY.strftime("%d/%m/%Y") in p.inner_text("#main"))
    n0 = len(GEOQ); p.click("[data-act=editLocal]"); p.wait_for_timeout(400)
    check("hoja: leyenda guardada + Verificar de nuevo", "validada" in p.inner_text("#eDiV") and "Verificar de nuevo" in p.inner_text("#eDiV"), p.inner_text("#eDiV"))
    p.click("[data-act=verDir]"); p.wait_for_timeout(700); p.click("[data-act=verDir]"); p.wait_for_timeout(700)
    check("Verificar de nuevo consulta el mapa siempre (2 veces)", len(GEOQ) - n0 == 2, len(GEOQ) - n0)
    p.click("[data-act=guardarLocal]"); p.wait_for_timeout(500)   # misma validación: "No hubo cambios"
    # cambia la dirección a una que no se encuentra → la validación vieja se borra
    p.click("[data-act=editLocal]"); p.wait_for_timeout(400); p.fill("#eDi", "Calle Inventada 10"); p.click("[data-act=guardarLocal]"); p.wait_for_timeout(1000)
    check("otra dirección: dirV borrado", "dirV" not in dbq()["locales/LT"], dbq()["locales/LT"].get("dirV"))
    check("ficha sin leyenda", "Dirección validada" not in p.inner_text("#main"))

    # 2) Género Experimental en Mi banda
    tab("banda"); p.click("[data-paso=basico]"); p.wait_for_timeout(500)
    check("género Experimental (Experiencia) en Lo básico", p.query_selector("[data-bg='Experimental (Experiencia)']") is not None)

    # 3) Tags del texto del posteo: #toque #toqueok #VillaCrespo (sin repetir) y #experimental
    tab("fechas"); p.click("[data-segfl=fechas]"); p.wait_for_timeout(300)
    if p.query_selector("[data-segf=todas]"): p.click("[data-segf=todas]"); p.wait_for_timeout(300)
    p.click("#main [data-fecha=fK].item"); p.wait_for_timeout(600); p.click("[data-pubf=fK]"); p.wait_for_timeout(1500)
    txt = p.input_value("#pubTxt")
    tags = txt.strip().split("\n")[-2] if txt else ""
    check("tags: #toque #toqueok #VillaCrespo", all(t in tags.split() for t in ["#toque", "#toqueok", "#VillaCrespo", "#experimental", "#rock", "#caba"]), tags)
    check("tags: sin repetir", len(tags.split()) == len(set(x.lower() for x in tags.split())), tags)

    # 4) Reportes
    admin()
    check("Administración: Reportes y planillas", "Reportes y planillas" in p.inner_text("#main"))
    p.click("[data-act=irReportes]"); p.wait_for_timeout(1200)
    def rep(k):
        p.select_option("#repSel", k); p.wait_for_timeout(300)
        return p.eval_on_selector_all("#repT tr", "l => l.map(r => [...r.children].map(c => c.textContent))")
    t = rep("subzMano")
    check("reporte: sub-zonas a mano (Palermo Viejo, Villa Crespo sin revisar; Almagro descartada)", sorted(r[2] for r in t[1:]) == ["Almagro","Palermo Viejo","Villa Crespo"] and any(r[2]=="Almagro" and r[3]=="Descartada" for r in t), t)
    t = rep("localesDir")
    check("reporte: locales con dirección y validación", any(r[0]=="Bar Villa" and r[6]=="No" for r in t) and any(r[0]=="Sala Sin Datos" and r[6]=="Sin dirección" for r in t), t[:4])
    t = rep("bandasIg")
    check("reporte: bandas con / sin Instagram", any(r[0]=="Uno" and r[3]=="Sí" for r in t) and any(r[0]=="WANG" and r[3]=="No" for r in t), t)
    t = rep("bandasFalta")
    check("reporte: datos para completar con texto sugerido", any(r[0]=="WANG" and "Instagram" in r[4] and "¡Hola!" in r[6] for r in t), t[:3])
    p.fill("#repQ", "wang"); p.wait_for_timeout(300)
    check("filtro de filas", len(p.query_selector_all("#repT tbody tr")) == 1)
    with p.expect_download() as dl: p.click("[data-act=repCSV]")
    csv = open(dl.value.path(), encoding="utf-8-sig", newline="").read()
    check("CSV con ';' y la fila filtrada", csv.startswith("Banda;Zona;") and "WANG" in csv and "Uno;" not in csv, csv[:120])
    p.fill("#repQ", ""); rep("zonas"); p.click("[data-act=repCopiar]"); p.wait_for_timeout(300)
    clip = p.evaluate("navigator.clipboard.readText()")
    check("Copiar: tabla con tabulaciones", clip.startswith("Zona\tBandas") and "CABA\t" in clip, clip[:80])
    p.screenshot(path="/tmp/pt/v040-reportes.png", full_page=True)

    # 5) Planillas: exportar zonas (modelo) e importar con cambios → editor → Guardar (con respaldo)
    p.click("[data-act=back]"); p.wait_for_timeout(500); p.click("[data-act=irPlanillas]"); p.wait_for_timeout(1000)
    with p.expect_download() as dl: p.click("[data-act=plExp][data-e=zonas]")
    zcsv = open(dl.value.path(), encoding="utf-8-sig", newline="").read()
    check("exportar zonas", zcsv.startswith("Zona;Nombre corto;Detalle;Alcance") and "\r\nCABA;" in zcsv, zcsv[:80])
    p.select_option("#plE", "zonas")
    p.fill("#plT", "Zona;Nombre corto;Detalle;Alcance\nCABA;;Capital;-\nMar del Plata;MdP;;Batán, Miramar\n;;sin nombre;\n")
    p.click("[data-act=plRevisar]"); p.wait_for_timeout(400)
    tx = p.inner_text("#plRes")
    check("revisión zonas: 1 nueva, 1 con cambios, 1 error", "1 nuevo" in tx and "1 con cambios" in tx and "1 fila con error" in tx, tx[:200])
    p.click("[data-act=plEditor]"); p.wait_for_timeout(500)
    check("editor con aviso de la planilla", "Todavía no se guardó nada" in p.inner_text("#shin"))
    vals = p.eval_on_selector_all("#cfgZL [data-k=z]", "l => l.map(x => x.value)")
    check("editor con Mar del Plata al final", vals[-1] == "Mar del Plata" and vals[0] == "CABA", vals)
    check("nada guardado todavía", "config/general" not in dbq())
    p.click("[data-act=guardarCfgZ]"); p.wait_for_timeout(800)
    g = dbq().get("config/general", {})
    check("zonas guardadas", [z["z"] for z in g.get("zonas", [])][-1] == "Mar del Plata" and g["zonas"][0].get("d") == "Capital", g.get("zonas"))
    # 2do cambio (desde el editor de siempre): ahora sí hay algo para respaldar
    admin(); p.click("[data-act=hojaCfgTL]"); p.wait_for_timeout(400); p.fill("#cfgTLL [data-ctl='0'][data-k=d]", "hasta 120"); p.click("[data-act=guardarCfgTL]"); p.wait_for_timeout(800)
    rs = {k:v for k,v in dbq().items() if k.startswith("respaldos/")}
    check("respaldo de config/general antes de guardar Tipos", len(rs) == 1 and list(rs.values())[0]["tipo"] == "general" and "Tipos de local" in list(rs.values())[0]["nota"], [v["nota"] for v in rs.values()])

    # 6) Sub-zonas: planilla → editor → Guardar (con respaldo del catálogo anterior)
    plan(); p.select_option("#plE", "subzonas")
    p.fill("#plT", "Sub-zona;Variantes;Descartada\nPalermo;Palermo Viejo | Palermo Soho;\nVilla Crespo;;No\nAlmagro;;\n")
    p.click("[data-act=plRevisar]"); p.wait_for_timeout(400); p.click("[data-act=plEditor]"); p.wait_for_timeout(500); p.click("[data-act=guardarCfgSZ]"); p.wait_for_timeout(800)
    sz = dbq()["config/subzonas"]
    check("sub-zonas: variantes sumadas, Villa Crespo y Almagro al catálogo", {e["n"] for e in sz["l"]} == {"Palermo","Villa Crespo","Almagro"} and "Palermo Viejo" in next(e for e in sz["l"] if e["n"]=="Palermo")["v"] and "Almagro" not in sz["x"], sz)
    rs = [v for k,v in dbq().items() if k.startswith("respaldos/") and v["tipo"]=="subzonas"]
    check("respaldo de sub-zonas con la nota de la planilla", len(rs) == 1 and "planilla" in rs[0]["nota"] and rs[0]["datos"]["x"] == ["Almagro"], rs)

    # 7) Equipos y tipos: nuevos y cambios por planilla
    plan(); p.select_option("#plE", "equipos")
    p.fill("#plT", "Clave;Grupo;Nombre;Aclaración;Banda;Local;Cantidad;Unidad singular;Unidad plural;Oculto\nproyector;;Proyector y pantalla;;;;;;;\n;;Máquina de humo;;No;Sí;;;;\n;;Teclado;;tal vez;;;;;\n")
    p.click("[data-act=plRevisar]"); p.wait_for_timeout(400)
    check("equipos: error en Banda inválida", "poné Sí o No" in p.inner_text("#plRes"))
    p.click("[data-act=plEditor]"); p.wait_for_timeout(500); p.click("[data-act=guardarCfgE]"); p.wait_for_timeout(800)
    cat = dbq()["config/general"]["cat"]
    check("catálogo: proyector renombrado y humo nuevo (Local)", any(x["k"]=="proyector" and x["n"]=="Proyector y pantalla" for x in cat) and any(x["n"]=="Máquina de humo" and x.get("l") and not x.get("b") for x in cat), [x["n"] for x in cat])
    check("catálogo: la fila con error no se usó (Teclado)", not any(x["n"]=="Teclado" for x in cat))

    # 8) Locales: revisión, aplicar con respaldo y restaurar
    plan(); p.select_option("#plE", "locales")
    with p.expect_download() as dl: p.click("[data-act=plExp][data-e=locales]")
    lcsv = open(dl.value.path(), encoding="utf-8-sig", newline="").read()
    check("exportar locales con ID", lcsv.startswith("ID;Nombre;Zona;Tipo;") and "\r\nLV;Bar Villa;CABA;" in lcsv, lcsv[:160])
    p.fill("#plT", "ID;Nombre;Zona;Tipo;Barrio / zona;Dirección;Instagram;Comida\nLV;;;;;Av. Corrientes 5001;@barvilla;Sólo bebida\n;Sala Nueva;Rosario;Bar / pub;Centro;San Martín 100;;\n;Otra;Narnia;Bar / pub;;;;\nLS;;;;;;;\n")
    p.click("[data-act=plRevisar]"); p.wait_for_timeout(400)
    tx = p.inner_text("#plRes")
    check("revisión locales: 1 nuevo, 1 con cambios, 1 sin cambios, 1 error de zona", "1 nuevo" in tx and "1 con cambios" in tx and "1 sin cambios" in tx and "Zona desconocida" in tx, tx[:300])
    p.click("[data-act=plAplicar]"); p.wait_for_timeout(300); p.click("[data-act=advSi]"); p.wait_for_timeout(1500)
    d = dbq(); nuevos = [k for k,v in d.items() if k.startswith("locales/") and k.count("/")==1 and v["nombre"]=="Sala Nueva"]
    check("local cambiado (dirección, ig, comida) con copia", d["locales/LV"]["dir"] == "Av. Corrientes 5001" and d["locales/LV"]["ig"] == "barvilla" and d["locales/LV"]["comida"] == "bebida" and d["locales/LV"]["ver"] != "")
    check("local nuevo creado", len(nuevos) == 1 and d[nuevos[0]]["zona"] == "Rosario" and d[nuevos[0]]["barrio"] == "Centro")
    rl = [v for k,v in d.items() if k.startswith("respaldos/") and v["tipo"]=="locales"]
    check("respaldo de locales: lo de antes y el nuevo", len(rl) == 1 and rl[0]["datos"]["antes"][0]["c"]["dir"] == "Corrientes 5000" and rl[0]["datos"]["nuevos"] == [nuevos[0].split("/")[1]], rl)
    p.click("[data-act=respAct]"); p.wait_for_timeout(800)
    btn = p.query_selector_all("#respL [data-act=respRest]")
    check("lista de respaldos (4: tipos, sub-zonas, equipos y locales; el más nuevo primero)", len(btn) == 4 and "Locales" in p.inner_text("#respL .rev"), len(btn))
    btn[0].click(); p.wait_for_timeout(300); p.click("[data-act=advSi]"); p.wait_for_timeout(1500)
    d = dbq()
    check("restaurar locales: vuelve la dirección y el nuevo queda oculto", d["locales/LV"]["dir"] == "Corrientes 5000" and d["locales/LV"]["ig"] == "" and d["locales/LV"]["comida"] == "nc" and d[nuevos[0]].get("oculto") is True)
    # restaurar config/general (el respaldo de antes de guardar Tipos): vuelve el detalle de fábrica y crea otro respaldo
    p.wait_for_timeout(300); p.click("[data-act=respAct]"); p.wait_for_timeout(800)
    ids = p.eval_on_selector_all("#respL .rev", "l => l.map(x => x.innerText)")
    i = next(j for j,x in enumerate(ids) if "Tipos de local" in x)
    nr = len([k for k in dbq() if k.startswith("respaldos/")])
    p.query_selector_all("#respL [data-act=respRest]")[i].click(); p.wait_for_timeout(300); p.click("[data-act=advSi]"); p.wait_for_timeout(1200)
    g = dbq()["config/general"]
    check("restaurar Configuraciones: sin el tipo editado y sin el catálogo nuevo", not g.get("tiposL") and not g.get("cat") and g["zonas"][-1]["z"] == "Mar del Plata", (g.get("tiposL"), g.get("cat")))
    check("restaurar deja otro respaldo", len([k for k in dbq() if k.startswith("respaldos/")]) == nr + 1)
    p.screenshot(path="/tmp/pt/v040-planillas.png", full_page=True)

    check("sin errores de página", not errs, errs[:3])
    br.close()
print("\n%d de %d OK" % (sum(res), len(res)))
