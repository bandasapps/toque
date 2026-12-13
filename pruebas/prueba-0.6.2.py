# Prueba de v0.6.2 (plantillas de Promocionar Banda, solo Administradores) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && git show <commit v0.6.1>:index.html > /tmp/pt/viejo.html && python3 -I pruebas/prueba-0.6.2.py
# Cubre: el texto de fábrica es idéntico al de la v0.6.1 (WhatsApp e Instagram, bandas con y sin Instagram / Bio / géneros);
# las dos plantillas en Administración → Configuraciones; el link "Plantilla (Admin)" en la hoja solo para administradores;
# editor con diccionario y vista previa con la banda; Guardar en config/general.tpl.pw y el texto nuevo en la hoja;
# en Instagram, *negrita* de la plantilla sale en letras negritas; Valores de fábrica.
import io, json, os
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
VIEJO = open("/tmp/pt/viejo.html", encoding="utf-8").read() if os.path.exists("/tmp/pt/viejo.html") else None
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, z="CABA", ig="", bio="Banda de prueba.", gen=("Rock","Pop")): return {"nombre":n, "generos":list(gen), "zona":z, "zonas":[z], "wa":"5491100000000", "ig":ig, "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "bio":bio, "creada":{"__ts":1}, "actualizada":{"__ts":1}}
DB = {"bandas/u1":banda("Los Uno"), "bandas/u2":banda("Los Otros", ig="losotros"), "bandas/u3":banda("Los Tres", bio="", gen=()),
      "bandas/u4":banda("Experimentales", ig="@exp", gen=("Experimental (Experiencia)","Jazz")), "admins/u1":{"nombre":"Lucho"}}
errs, res = [], []
# solo en la prueba: acceso a const / let del bloque principal (gancho después de "const band")
GANCHO = lambda h: h.replace("const band = id => S.bandas.find(b=>b.id===id);", "const band = id => S.bandas.find(b=>b.id===id); window.__T = () => ({S, band, CONFIG, promoTexto});", 1)
HTML = GANCHO(HTML); VIEJO = VIEJO and GANCHO(VIEJO)
ACT = {"html": HTML}
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=ACT["html"], content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra)[:300] if extra else ""))
TXT = "(()=>{ const T = __T(); return ['u1','u2','u3','u4'].flatMap(id=>['wa','ig'].map(r=>T.promoTexto(T.band(id), r))); })()"
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    def sesion(uid):
        ctx = br.new_context(viewport={"width":400,"height":860}); ctx.route("**/*", route)
        p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
        p.add_init_script(f"window.__UID='{uid}'; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_busco_{uid}', '{json.dumps(ZS)}');")
        p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(2000)
        return p
    def ficha(p, id):
        p.click("[data-tab=buscar]"); p.wait_for_timeout(1500)
        p.click(f"[data-det={id}]"); p.wait_for_timeout(1500)
    # --- texto de fábrica = v0.6.1
    if VIEJO:
        ACT["html"] = VIEJO; p = sesion("u1"); viejo = p.evaluate(TXT); p.context.close(); ACT["html"] = HTML
        p = sesion("u1"); nuevo = p.evaluate(TXT); p.context.close()
        dif = [i for i in range(len(viejo)) if viejo[i]!=nuevo[i]]
        check("texto de fábrica idéntico a la v0.6.1 (4 bandas × WhatsApp / Instagram)", not dif, [(viejo[i], nuevo[i]) for i in dif][:1])
    # --- banda común: sin link de plantilla
    p = sesion("u3"); p.click("[data-tab=banda]"); p.wait_for_timeout(800); p.click("[data-act=asiNos]"); p.wait_for_timeout(1000)
    p.click("[data-act=prAbrir]"); p.wait_for_timeout(1200)
    check("la banda común no ve la Plantilla (Admin) en Promocionar", not p.query_selector("[data-act=prTpl]"))
    p.context.close()
    # --- Administrador
    p = sesion("u1")
    p.click("[data-act=quien]"); p.wait_for_timeout(300); p.click("[data-act=irAdmin]"); p.wait_for_timeout(1500)
    m = p.inner_text("#main")
    check("Configuraciones lista las dos plantillas de Promocionar Banda", "Plantilla: Promocionar Banda (WhatsApp)" in m and "Plantilla: Promocionar Banda (Instagram)" in m)
    p.click("[data-act=hojaTpl][data-k=pw]"); p.wait_for_timeout(600)
    h = p.inner_text("body")
    check("editor: aclara que es Promocionar Banda, con vista previa de una banda", "Promocionar Banda → WhatsApp" in h and "con la banda Los Uno" in h, h[:200])
    check("diccionario con las variables de la banda", all(p.query_selector(f'#tplDic [data-v="{v}"]') for v in ["nombre","generos","zona","bio","instagram","link_banda","hashtags"]))
    p.fill("#tplTa", "🔥 *{nombre}* ({generos})[[ · {instagram}]]\n{link_banda}"); p.wait_for_timeout(300)
    pv = p.inner_html("#tplPv")
    check("vista previa en vivo con negrita de WhatsApp", "<b>Los Uno</b>" in pv and "?banda=u1" in pv, pv)
    p.fill("#tplTa", "🔥 *{nombre}* {noexiste}"); p.wait_for_timeout(300)
    check("avisa de variables que no existen", "noexiste" in p.inner_text("#tplAv"))
    p.fill("#tplTa", "🔥 *{nombre}* ({generos})[[ · {instagram}]]\n{link_banda}"); p.wait_for_timeout(200)
    p.click("[data-act=guardarTpl]"); p.wait_for_timeout(1500)
    cfg = p.evaluate("JSON.parse(localStorage.getItem('__DB')||'{}')['config/general']") or p.evaluate("__T().CONFIG")
    check("se guarda en config/general.tpl.pw", cfg and cfg.get("tpl",{}).get("pw","").startswith("🔥 *{nombre}*"), cfg and cfg.get("tpl"))
    # la hoja de Promocionar usa la plantilla nueva
    p.evaluate("history.back()"); p.wait_for_timeout(800)
    if not p.is_visible("[data-tab=buscar]"): p.reload(); p.wait_for_timeout(2500)
    ficha(p, "u2"); p.click("[data-act=prAbrir]"); p.wait_for_timeout(1500)
    t = p.evaluate("__T().promoTexto(__T().band('u2'),'wa')")
    check("Promocionar (WhatsApp) usa la plantilla nueva", t=="🔥 *Los Otros* (Rock · Pop) · @losotros\nhttps://bandasapps.github.io/toque/?banda=u2", t)
    t3 = p.evaluate("__T().promoTexto(__T().band('u3'),'wa')")
    check("[[ ]] se quita sin Instagram", t3=="🔥 *Los Tres* ()\nhttps://bandasapps.github.io/toque/?banda=u3", t3)
    check("la hoja muestra Plantilla (Admin)", p.is_visible("[data-act=prTpl]"))
    # Instagram desde la hoja: abre la plantilla pi con la banda de la hoja
    p.click("[data-act=prRed][data-r=ig]"); p.wait_for_timeout(500); p.click("[data-act=prTpl]"); p.wait_for_timeout(700)
    check("desde la hoja abre la plantilla de Instagram con esa banda", "Promocionar Banda (Instagram)" in p.inner_text("body") and "con la banda Los Otros" in p.inner_text("body"))
    p.fill("#tplTa", "*{nombre}* en vivo\n{hashtags}"); p.wait_for_timeout(300)
    pv = p.inner_text("#tplPv")
    check("Instagram: *negrita* de la plantilla en letras negritas", pv.startswith("𝗟𝗼𝘀 𝗢𝘁𝗿𝗼𝘀 en vivo") and "#toque" in pv, pv)
    p.click("[data-act=guardarTpl]"); p.wait_for_timeout(1500)
    check("al guardar vuelve a la hoja de Promocionar con el texto nuevo", p.query_selector("#prHoja") and "𝗟𝗼𝘀 𝗢𝘁𝗿𝗼𝘀 en vivo" in p.inner_text("#prHoja"))
    # Valores de fábrica
    p.click("[data-act=prRed][data-r=wa]"); p.wait_for_timeout(400); p.click("[data-act=prTpl]"); p.wait_for_timeout(700)
    p.click("[data-act=tplFab]"); p.wait_for_timeout(300); p.click("[data-act=guardarTpl]"); p.wait_for_timeout(1500)
    cfg = p.evaluate("__T().CONFIG")
    check("Valores de fábrica: pw sale de config (queda pi)", "pw" not in (cfg.get("tpl") or {}) and "pi" in (cfg.get("tpl") or {}), cfg.get("tpl"))
    check("WhatsApp vuelve al texto de fábrica", p.evaluate("__T().promoTexto(__T().band('u2'),'wa')").startswith("*Presentación Banda*"))
    p.context.close()
    check("sin errores de JavaScript", not errs, errs)
    br.close()
print(f"{sum(res)}/{len(res)} OK")
