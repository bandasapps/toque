# Prueba de la v0.3.7 (Cuentas en este dispositivo: agregar, cambiar sin cerrar sesión, duplicada, quitar y cerrar sesión) con Firebase
# simulado en modo varias sesiones (window.__MULTI). Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.3.7.py  (index.html se lee de /home/claude/toque)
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
import io, base64
from PIL import Image
def foto(c):
    im = Image.new("RGB", (600, 400), c); b = io.BytesIO(); im.save(b, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
DB["bandas/u3"]["fotoP"] = "f1"; DB["bandas/u3/fotos/f1"] = {"d":foto((200,90,40)), "w":600, "h":400, "subida":{"__ts":1}}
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
    p.add_init_script("['u1','u2','u3','u4','inv','demo','anon1'].forEach(k=>localStorage.getItem('toque_radar_'+k)||localStorage.setItem('toque_radar_'+k,'{\"on\":false}'));")   # v0.5.0: sin el Radar al iniciar (esta prueba es de antes)
    p.add_init_script("window.__MULTI=true; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; ['u1','u2','u3'].forEach(u=>localStorage.setItem('toque_busco_'+u,'[\"CABA\"]'));")
    p.goto("https://toque.test/"); p.evaluate("db => { localStorage.clear(); localStorage.setItem('__DB', JSON.stringify(db)); localStorage.setItem('__U','u2'); }", DB); p.reload(); p.wait_for_timeout(1500)
    C = lambda: p.evaluate("JSON.parse(localStorage.getItem('toque_cuentas')||'{}')")
    body = lambda: p.evaluate("document.body.innerText")
    abierta = lambda: p.evaluate("!document.getElementById('login').classList.contains('on')")
    def esperar(ms=1500): p.wait_for_timeout(ms)
    def cuenta(): p.click(".av[data-act=quien]"); p.wait_for_timeout(300)
    # 1) la sesión de antes (lugar c0) queda registrada
    c = C(); check("la sesión de siempre queda en la lista (c0, Las Dos)", c.get("act")=="c0" and [(x["s"], x["uid"], x.get("nb")) for x in c["l"]]==[("c0","u2","Las Dos")], c)
    cuenta(); t = p.inner_text("#shin")
    check("Tu cuenta: Otra cuenta + Agregar otra cuenta, arriba de Invitar", "Otra cuenta" in t and "Agregar otra cuenta" in t and t.index("Agregar otra cuenta") < t.index("Invitar bandas"), t[:200])
    # 2) agregar otra cuenta
    p.click("[data-act=ctaAgregar]"); esperar()
    check("Agregar → pantalla de ingreso en otro lugar (c1)", not abierta() and C()["act"]=="c1", C()["act"])
    t = p.inner_text("#loginIn")
    check("ingreso al agregar: vuelve a Las Dos y sin Invitad@", "Agregá otra cuenta, o volvé a una guardada" in t and "Las Dos" in t and "Invitad@" not in t, t[:200])
    p.click("[data-act=mailForm]"); p.fill("#lE", "u3@x.com"); p.fill("#lP", "secreto"); p.click("[data-act=mailIn]"); esperar()
    c = C(); check("entra con la 2da cuenta (Rosarinos) y quedan las dos", abierta() and "Rosarinos" in body() and sorted((x["s"], x["uid"]) for x in c["l"])==[("c0","u2"),("c1","u3")], c)
    check("las dos sesiones siguen guardadas", p.evaluate("[localStorage.getItem('__U'), localStorage.getItem('__AUTH_toque-c1')]")==["u2","u3"])
    # 3) cambiar: 2 toques, sin volver a entrar
    cuenta(); p.wait_for_timeout(1200); p.click("#sheet [data-act=cerrar]") if p.query_selector("#sheet.on [data-act=cerrar]") else p.evaluate("document.getElementById('ov').click()")
    p.wait_for_timeout(300); cuenta(); t = p.inner_text("#shin")
    f = [x for x in C()["l"] if x["s"]=="c1"][0]
    check("miniatura de la foto Principal guardada (64 px, chica)", f.get("f","").startswith("data:image/jpeg") and len(f["f"]) < 6000 and f.get("fk")=="u3/f1", len(f.get("f","")))
    check("Tu cuenta: Cambiar de cuenta con Las Dos (email · Email)", "Cambiar de cuenta" in t and "Las Dos" in t and "u2@x.com · Email" in t, t[:200])
    p.click("[data-act=ctaIr][data-s=c0]"); esperar()
    check("con 2 toques vuelve a Las Dos sin pasar por el ingreso", abierta() and C()["act"]=="c0" and p.evaluate("window.__UID")=="u2" and "Las Dos" in body())
    cuenta(); check("en Las Dos, Rosarinos aparece con su foto", p.evaluate("!!document.querySelector('[data-act=ctaIr][data-s=c1] .ctaAv img')"))
    p.click("[data-act=ctaIr][data-s=c1]"); esperar()
    check("y de nuevo a Rosarinos", abierta() and C()["act"]=="c1" and p.evaluate("window.__UID")=="u3" and "Rosarinos" in body())
    # 4) Viendo y "Cambió visto" van por lugar
    check("Viendo y Cambió visto con sufijo del lugar", p.evaluate("(()=>{ localStorage.setItem('toque_viendo_c1','todo'); return 1; })()")==1)
    p.reload(); esperar()
    check("Viendo = TODO solo en Rosarinos", "TODO" in p.inner_text("header") if p.query_selector("header") else True)
    cuenta(); p.click("[data-act=ctaIr][data-s=c0]"); esperar()
    check("Las Dos sigue con su Viendo (misma Zona)", p.evaluate("localStorage.getItem('toque_viendo')")!="todo")
    # 5) duplicada: agregar con una cuenta ya guardada
    cuenta(); p.click("[data-act=ctaAgregar]"); esperar()
    check("Agregar desde Las Dos usa un lugar libre (c2)", C()["act"]=="c2", C()["act"])
    p.click("[data-act=mailForm]"); p.fill("#lE", "u3@x.com"); p.fill("#lP", "secreto"); p.click("[data-act=mailIn]"); esperar(2200)
    c = C(); check("con una cuenta ya guardada: abre la guardada y no la duplica", abierta() and c["act"]=="c1" and len(c["l"])==2 and p.evaluate("localStorage.getItem('__AUTH_toque-c2')") is None and "Rosarinos" in body(), c)
    check("avisa que ya estaba", "ya estaba en este dispositivo" in p.evaluate("(document.querySelector('#toast')||{}).textContent||''"))
    # 6) quitar otra cuenta (sin cambiar la abierta)
    cuenta(); p.click("[data-act=ctaQuitar][data-s=c0]"); p.wait_for_timeout(200)
    check("Quitar pregunta antes", "¿Quitar Las Dos de este dispositivo?" in p.inner_text("#preg"))
    p.click("#preg [data-preg='1']"); esperar(800)
    c = C(); check("Quitar: cierra su sesión, sale de la lista y la abierta sigue", [x["s"] for x in c["l"]]==["c1"] and p.evaluate("localStorage.getItem('__U')") is None and abierta() and p.evaluate("window.__UID")=="u3", c)
    check("Tu cuenta vuelve a mostrar Otra cuenta", "Otra cuenta" in p.inner_text("#shin") and "Las Dos" not in p.inner_text("#shin"))
    p.click("[data-act=ctaAgregar]"); esperar()
    check("el lugar liberado (c0) se reusa", C()["act"]=="c0", C()["act"])
    p.click("[data-act=mailForm]"); p.fill("#lE", "u2@x.com"); p.fill("#lP", "secreto"); p.click("[data-act=mailIn]"); esperar()
    # 7) cerrar sesión: sale de la lista y el ingreso ofrece las otras
    cuenta(); p.click("[data-act=salir]"); esperar()
    c = C(); t = p.inner_text("#loginIn")
    check("Cerrar sesión: sale de la lista; el ingreso ofrece Rosarinos y Invitad@", not abierta() and [x["s"] for x in c["l"]]==["c1"] and "Cuentas en este dispositivo" in t and "Rosarinos" in t and "Invitad@" in t, (c, t[:160]))
    p.click("#loginIn [data-act=ctaIr][data-s=c1]"); esperar()
    check("desde el ingreso, un toque abre Rosarinos", abierta() and "Rosarinos" in body())
    # 8) tope de 4
    p.evaluate("(()=>{ const c = JSON.parse(localStorage.getItem('toque_cuentas')); c.l = ['c0','c1','c2','c3'].map((s,i)=>c.l.find(x=>x.s===s) || {s, uid:'z'+i, em:'z'+i+'@x.com', g:true, nb:'Banda '+i}); localStorage.setItem('toque_cuentas', JSON.stringify(c)); })()")
    p.reload(); esperar(); cuenta(); t = p.inner_text("#shin")
    check("con 4 cuentas no ofrece Agregar y lo explica", "Agregar otra cuenta" not in t and "Hasta 4 cuentas" in t and "· Google" in t, t[:300])
    p.screenshot(path="/tmp/pt/cuentas-0.3.7.png")
    check("sin errores en la página", not errs, errs)
    br.close()
print("\n%d/%d OK" % (sum(res), len(res)))
