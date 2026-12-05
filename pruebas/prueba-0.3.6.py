# Prueba de la v0.3.6 (pantalla de ingreso: Instalar la app a la vista, aclaración de la demo y Privacidad al pie) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.3.6.py  (index.html se lee de /home/claude/toque)
# Cubre: "Instalar la app" entra en pantalla sin desplazarse (412x780, 412x700 y 360x640, logo más chico en pantallas bajas),
# orden Probar demo → Instalar → versión → aclaración de la demo → Política de privacidad, Privacidad abre y el error se sigue viendo.
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
D = lambda n: (date.today()+timedelta(days=n)).isoformat()
def banda(n, z="CABA", **o):
    d = {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(o); return d
def fecha(org, dia, zona, **o):
    d = {"org":org, "tipo":"busca", "fecha":dia, "hora":"21:00", "zona":zona, "local":"bar", "lugar":"Bar de " + zona, "loc":"",
         "menores":{"t":"ne", "h":22}, "grilla":[{"id":org}], "libres":1, "generos":["Rock"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
LOCAL = lambda n, **o: dict({"nombre":n,"zona":"CABA","tipo":"bar","ig":"","carta":"","comida":"nc","acceso":"nc","bano":"nc","creador":"u2","por":"u2","ver":"","creado":{"__ts":1},"actualizada":{"__ts":1}}, **o)
DB = {"bandas/u1":banda("Admin Uno"), "admins/u1":{},
      "bandas/u2":banda("Las Dos", ig="lasdos", mail="las@dos.com", equipoZonas=["CABA"], links=[{"url":"https://youtu.be/abc","titulo":"Tema uno"}]),
      "aportes/u2":{"musicos":[{"rol":"ampBajo","eq":"Ampeg secreto","pot":"300 W","ap":True}], "equipoZonas":["CABA"]},
      "bandas/u3":banda("Rosarinos", "Rosario", generos=["Jazz"]),
      "locales/L1":LOCAL("Bar Uno", blE="si", bl=[{"k":"mics","n":2,"d":""}]),
      "resenas/L1_u2":{"loc":"L1","banda":"u2","n":4,"txt":"Muy bien","f":D(-10),"tl":"bar","actualizada":{"__ts":1}},
      "fechas/fC":fecha("u2", D(5), "CABA", loc="L1"), "fechas/fK":fecha("u1", D(7), "CABA", tipo="cerrada", libres=0, grilla=[{"id":"u1"},{"id":"u2"}])}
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
    ctx = br.new_context(viewport={"width":412,"height":780}); ctx.route("**/*", route)
    p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
    p.on("console", lambda m: m.type=="error" and "Failed to load resource" not in m.text and "MIME type" not in m.text and "permission" not in m.text and errs.append("console: "+m.text))
    p.add_init_script("window.__UID=localStorage.getItem('__U')||''; window.__ANON=localStorage.getItem('__ANON')==='1'; window.__ANON_OFF=localStorage.getItem('__OFF')==='1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_u2','[\"CABA\"]'); localStorage.setItem('toque_busco_u1','[\"CABA\"]');")
    p.goto("https://toque.test/"); p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); localStorage.removeItem('toque_viendo'); localStorage.removeItem('toque_busco_inv'); }", DB); p.reload(); p.wait_for_timeout(1500)
    main = lambda: p.inner_text("#main")
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    vis = lambda sel: p.evaluate(f"(()=>{{ const e=document.querySelector('{sel}'); return !!e && !e.hidden && e.offsetParent!==null; }})()")
    # ---------- v0.3.6: Instalar la app a la vista ----------
    bx = lambda sel: p.evaluate(f"(()=>{{const e=document.querySelector('{sel}'); if(!e) return null; const b=e.getBoundingClientRect(); return [Math.round(b.top), Math.round(b.bottom)];}})()")
    p.evaluate("document.getElementById('pwaLogin').hidden=false"); p.wait_for_timeout(150)
    for (w, h) in [(412,780),(412,700),(360,640)]:
        p.set_viewport_size({"width":w,"height":h}); p.wait_for_timeout(150)
        b = bx("#pwaLogin .btn"); lg = bx(".login .mk-full")
        check(f"{w}x{h}: Instalar la app entra sin desplazarse", b and b[1] <= h-10 and p.evaluate("document.querySelector('.login').scrollTop")==0, (b, h, "logo", lg))
    p.set_viewport_size({"width":412,"height":780}); p.wait_for_timeout(150)
    check("logo sin achicar en 412x780", bx(".login .mk-full")[1]-bx(".login .mk-full")[0] >= 230, bx(".login .mk-full"))
    orden = [bx(s)[0] for s in ["[data-act=irDemo]", "#pwaLogin .btn", "#verLogin", "#loginPie .lmut", "#loginPie [data-act=privacidad]"]]
    check("orden: Probar demo, Instalar, versión, aclaración, Privacidad", orden == sorted(orden), orden)
    check("aclaración de la demo con el texto nuevo", "Demo con datos de ejemplo: no se guarda nada en la nube." in p.inner_text("#loginPie"), p.inner_text("#loginPie"))
    check("ya no quedan la aclaración ni Privacidad en el bloque de arriba", "datos de ejemplo" not in p.inner_text("#loginIn") and not p.query_selector("#loginIn [data-act=privacidad]"))
    check("sin error, el renglón del error no ocupa lugar", p.evaluate("document.getElementById('lErr').getBoundingClientRect().height")==0)
    p.evaluate("document.getElementById('lErr').textContent='Error de prueba'")
    check("con error, se ve", p.evaluate("document.getElementById('lErr').getBoundingClientRect().height")>=18)
    p.evaluate("document.getElementById('lErr').textContent=''")
    p.screenshot(path="/tmp/pt/login-0.3.6.png", full_page=True)
    p.click("#loginPie [data-act=privacidad]"); p.wait_for_timeout(400)
    check("Política de privacidad abre desde el pie", "privacidad" in p.evaluate("document.body.innerText").lower() and p.evaluate("!!document.querySelector('.sheet, .ov.on, dialog[open]')"))
    p.reload(); p.wait_for_timeout(1200)
    p.click("[data-act=mailForm]"); p.wait_for_timeout(300)
    check("en Entrar con email el pie no aparece", p.inner_text("#loginPie").strip()=="" )
    p.click("[data-act=loginVolver]"); p.wait_for_timeout(300)
    check("al volver, el pie vuelve", "Política de privacidad" in p.inner_text("#loginPie"))
    check("sin errores en la página", not errs, errs)
    br.close()
print("\n%d/%d OK" % (sum(res), len(res)))
