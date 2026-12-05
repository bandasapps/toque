# Prueba de la v0.3.5 (pantalla de ingreso: Invitad@ separado, naranjas) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.3.5.py  (index.html se lee de /home/claude/toque)
# Cubre: textos nuevos (Entrar con Cuenta de Google, Entrar con email, Entrar como Invitad@, Modo Visita), logo de Google,
# aclaración dentro del recuadro de Invitad@, separación, relleno naranja sutil y "Instalar la app" en naranja claro.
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
    ctx = br.new_context(viewport={"width":360,"height":800}); ctx.route("**/*", route)
    p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
    p.on("console", lambda m: m.type=="error" and "Failed to load resource" not in m.text and "MIME type" not in m.text and "permission" not in m.text and errs.append("console: "+m.text))
    p.add_init_script("window.__UID=localStorage.getItem('__U')||''; window.__ANON=localStorage.getItem('__ANON')==='1'; window.__ANON_OFF=localStorage.getItem('__OFF')==='1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_u2','[\"CABA\"]'); localStorage.setItem('toque_busco_u1','[\"CABA\"]');")
    p.goto("https://toque.test/"); p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); localStorage.removeItem('toque_viendo'); localStorage.removeItem('toque_busco_inv'); }", DB); p.reload(); p.wait_for_timeout(1500)
    main = lambda: p.inner_text("#main")
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    vis = lambda sel: p.evaluate(f"(()=>{{ const e=document.querySelector('{sel}'); return !!e && !e.hidden && e.offsetParent!==null; }})()")
    # ---------- v0.3.5: pantalla de ingreso ----------
    t = p.inner_text("#loginIn")
    check("textos: Google, email, Invitad@ y Modo Visita", "Entrar con Cuenta de Google" in t and "Entrar con email" in t and "Entrar como Invitad@" in t and "Modo Visita (Limitad@: sólo ver Bandas, su música y “Fechas” Publicadas)" in t, t)
    check("logo de Google en su botón", p.evaluate("!!document.querySelector('[data-act=gIn] .lgg svg')"))
    check("la aclaración está dentro del recuadro de Invitad@ (con el botón)", p.evaluate("(()=>{const b=document.querySelector('.linv [data-act=invIn]'), m=document.querySelector('.linv .lmut'); return !!b && !!m && m.textContent.startsWith('Modo Visita');})()"))
    sep = p.evaluate("(()=>{const a=document.querySelector('[data-act=mailForm]').getBoundingClientRect(), b=document.querySelector('[data-act=invIn]').getBoundingClientRect(), c=document.querySelector('[data-act=gIn]').getBoundingClientRect(); return [Math.round(c.bottom), Math.round(a.top), Math.round(a.bottom), Math.round(b.top)];})()")
    check("Invitad@ bien separado (bastante más que entre Google y email)", (sep[3]-sep[2]) >= 3*(sep[1]-sep[0]), sep)
    bg = lambda sel: p.evaluate(f"getComputedStyle(document.querySelector('{sel}')).backgroundColor")
    check("Google y email con relleno naranja sutil", bg("[data-act=gIn]")==bg("[data-act=mailForm]") and "240, 122, 66" in bg("[data-act=gIn]"), bg("[data-act=gIn]"))
    p.evaluate("document.getElementById('pwaLogin').hidden=false")
    check("Instalar la app en naranja claro", bg("#pwaLogin .btn")=="rgb(255, 191, 148)", bg("#pwaLogin .btn"))
    p.screenshot(path="/tmp/pt/login-0.3.5.png", full_page=True)
    check("sin errores en la página", not errs, errs)
    br.close()
print("\n%d/%d OK" % (sum(res), len(res)))
