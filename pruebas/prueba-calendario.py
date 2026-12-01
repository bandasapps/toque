# Prueba de v0.1.0 (Mis fechas, Calendario y Cancelar la fecha) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-calendario.py  (index.html se lee de /home/claude/toque)
# Cubre: número de Fechas = compromisos vigentes (organiza o está en la grilla; no pasadas ni canceladas) y color de aviso
# con postulaciones; caja "Tenés N fechas por delante" y pestaña "★ Mis fechas (N)"; colores del calendario (puede, no,
# postulada, construcción, confirmada, apagada); "Ya pasó" por hora; Cancelar la fecha (queda con cancelada, se borran
# las postulaciones, no se puede editar) y cómo la ve otra banda; ejemplos de la demo.
import json, datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
HOY = datetime.datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
D = lambda n: (HOY + datetime.timedelta(days=n)).isoformat()
def banda(n): return {"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
def fecha(org, dia, grilla, libres, tipo="busca", hora="21:00", **o):
    d = {"org":org, "tipo":tipo, "fecha":dia, "hora":hora, "zona":"CABA", "local":"bar", "lugar":"Bar " + org, "loc":"",
         "menores":{"t":"ne", "h":22}, "grilla":[{"id":g} for g in grilla], "libres":libres, "generos":["Rock"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
F = {"fA": fecha("u1", D(3), ["u1"], 1),                              # organiza u1, con postulación de u2 → en construcción
     "fB": fecha("u2", D(10), ["u2","u1"], 0, "cerrada"),             # u1 en la grilla completa → confirmada
     "fC": fecha("u2", D(5), ["u2"], 2),                              # encaja → puede
     "fD": fecha("u2", D(7), ["u2","u3"], 0, "cerrada"),              # cerrada ajena → no
     "fE": fecha("u2", D(-3), ["u2","u1"], 1),                        # pasada (con u1) → apagada
     "fF": fecha("u2", D(8), ["u2"], 1),                              # u1 se postuló → postulada
     "fG": fecha("u2", D(6), ["u2","u1"], 1, cancelada={"__ts":9}),   # cancelada (con u1) → apagada
     "fH": fecha("u1", D(0), ["u1"], 1, hora="00:01")}                # hoy pero ya pasó la hora
DB = {"bandas/u1":banda("Uno"), "bandas/u2":banda("Dos"), "bandas/u3":banda("Tres"),
      "postulaciones/fA_u2":{"fecha":"fA", "banda":"u2", "org":"u1", "creado":{"__ts":6}},
      "postulaciones/fF_u1":{"fecha":"fF", "banda":"u1", "org":"u2", "creado":{"__ts":6}}}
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
    ctx = br.new_context(viewport={"width":400,"height":860}, timezone_id="America/Argentina/Buenos_Aires"); ctx.route("**/*", route)
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}');")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)
    db = lambda: p.evaluate("JSON.parse(localStorage.getItem('__DB'))")
    def tab(t):
        for _ in range(4):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(600)
    bf = lambda: p.evaluate("(()=>{const b=document.querySelector('#bF'); return [b.hidden, b.textContent, b.classList.contains('at')];})()")
    def celda(dia):
        if p.query_selector("[data-cmes='0']"): p.click("[data-cmes='0']"); p.wait_for_timeout(150)
        y, m = int(dia[:4]), int(dia[5:7]); n = (y*12 + m) - (HOY.year*12 + HOY.month)
        for _ in range(abs(n)): p.click("[data-cmes='%d']" % (1 if n > 0 else -1)); p.wait_for_timeout(150)
        return p.get_attribute(f"[data-cdia='{dia}']", "class") or ""
    # --- Número y caja Mis fechas
    tab("fechas")
    check("número de Fechas = 2 compromisos, con aviso de postulación", bf()==[False, "2", True], bf())
    mt = p.inner_text("#mias") if p.query_selector("#mias") else ""
    check("caja Tenés 2 fechas por delante (A en construcción, B confirmada)", "Tenés 2 fechas por delante" in mt and "En construcción" in mt and "Confirmada" in mt and "1 banda se postuló" in mt, mt.replace("\n"," | "))
    check("pestaña ★ Mis fechas (2) destacada", "Mis fechas (2)" in (p.inner_text(".pill.hot") if p.query_selector(".pill.hot") else ""))
    th = p.inner_text("[data-fecha=fH].item") if p.query_selector("[data-fecha=fH].item") else ""
    check("fecha de hoy con la hora pasada: Ya pasó", "Ya pasó" in th and "off" in (p.get_attribute("[data-fecha=fH].item","class") or ""), th.replace("\n"," | "))
    p.click("[data-segf=mias]"); p.wait_for_timeout(300)
    ids = [x.get_attribute("data-fecha") for x in p.query_selector_all(".item[data-fecha]")]
    check("Mis fechas filtra las mías", set(ids) <= {"fA","fB","fG","fH"} and {"fA","fB"} <= set(ids), ids)
    # --- Calendario
    p.click("[data-segfl=cal]"); p.wait_for_timeout(400)
    check("Calendario con leyenda", p.query_selector(".cal") is not None and "Podés postularte" in p.inner_text(".ley"))
    esp = {"fA":"e-construccion", "fB":"e-confirmada", "fC":"e-puede", "fD":"e-no", "fF":"e-postulada"}
    for k, c in esp.items():
        cl = celda(F[k]["fecha"]); check(f"{k} se pinta {c}", c in cl.split() and "off" not in cl.split(), cl)
    for k in ["fE", "fG"]:
        cl = celda(F[k]["fecha"]); check(f"{k} apagada", "off" in cl.split(), cl)
    celda(F["fC"]["fecha"]); p.click(f"[data-cdia='{F['fC']['fecha']}']"); p.wait_for_timeout(300)
    check("tocar un día lista sus fechas", p.query_selector("[data-fecha=fC]") is not None)
    p.click("[data-cmes='1']"); p.wait_for_timeout(200); p.click("[data-cmes='0']"); p.wait_for_timeout(200)
    check("mes siguiente y Hoy", p.query_selector(f"[data-cdia='{D(0)}'].hoy.sel") is not None)
    # --- Cancelar la fecha
    p.click("[data-segfl=fechas]"); p.wait_for_timeout(300); p.click("[data-fecha=fA].item"); p.wait_for_timeout(400)
    check("la fecha propia tiene Cancelar la fecha", p.query_selector("[data-act=cancelarF]") is not None)
    p.click("[data-act=cancelarF]"); p.click("[data-act=cancelarF]"); p.wait_for_timeout(900)
    d = db()
    check("queda con cancelada y sin postulaciones", "cancelada" in d["fechas/fA"] and "postulaciones/fA_u2" not in d, d["fechas/fA"].get("cancelada"))
    check("aviso Cancelaste y sin Editar", "Cancelaste esta fecha" in p.inner_text("#main") and p.query_selector("#actin [data-act=editarF]") is None)
    tab("fechas"); p.click("[data-segfl=fechas]"); p.wait_for_timeout(300)
    check("número baja a 1, sin aviso", bf()==[False, "1", False], bf())
    tc = p.inner_text("[data-fecha=fA].item") if p.query_selector("[data-fecha=fA].item") else ""
    check("la tarjeta dice Cancelada", "Cancelada" in tc, tc.replace("\n"," | "))
    # --- Otra banda
    p.evaluate("localStorage.setItem('__U','u2')"); p.reload(); p.wait_for_timeout(1500)
    tab("fechas"); p.click("[data-segfl=fechas]"); p.wait_for_timeout(300); p.click("[data-fecha=fA].item"); p.wait_for_timeout(400)
    check("otra banda: Fecha cancelada, sin Me postulo", "Fecha cancelada" in p.inner_text("#actin") and p.query_selector("[data-act=postular]") is None)
    check("otra banda: aviso de la cancelación", "canceló esta fecha" in p.inner_text("#main"))
    # --- Demo
    check("demo: ejemplos nuevos (confirmada, pasada, cancelada)", all(f'F("{k}"' in HTML for k in ["f7","f8","f9"]) and "fechasEjemplo010()" in HTML)
    check("sin errores de página", not errs, errs[:3])
    br.close()
print(f"\n{sum(res)}/{len(res)} OK")
