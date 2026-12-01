# Prueba de v0.1.5 (PWA instalable) con Firebase simulado y un servidor local real (el service worker necesita
# http://localhost). Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-pwa.py   (sirve /home/claude/toque)
# Cubre: manifest e íconos; registro del service worker con la versión en la URL; copia guardada; abrir sin conexión
# (página desde la copia + aviso "Sin conexión"); aviso Instalar (beforeinstallprompt simulado) y "Ahora no";
# Instalar la app en Tu cuenta (instrucciones si el navegador no lo ofrece); botón en la pantalla de ingreso;
# atajo ?tab=fechas; versión nueva = copia nueva y se borra la vieja.
import json, threading, functools, http.server
from playwright.sync_api import sync_playwright
RAIZ, PUERTO = "/home/claude/toque", 8765
MOCK = "/tmp/pt/mock/"
class Silencio(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PUERTO), functools.partial(Silencio, directory=RAIZ))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://localhost:{PUERTO}/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
DB = {"bandas/u1":{"nombre":"Los Uno","generos":["Rock"],"zona":"CABA","zonas":["CABA"],"wa":"5491100000000","ig":"losuno","mail":"","links":[],"shows":[],"estado":"disp","pausas":[],"buscaInstr":"","acepto":"p1","creada":{"__ts":1},"actualizada":{"__ts":1}}}
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    if u.startswith(URL): return r.continue_()
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
FAKE_BIP = "window.__pr=0; const e=new Event('beforeinstallprompt',{cancelable:true}); e.prompt=()=>{window.__pr++}; e.userChoice=Promise.resolve({outcome:OUT}); dispatchEvent(e);"
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width":400,"height":860}); ctx.route("**/*", route)
    p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID = localStorage.getItem('__NOU') ? null : 'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_u1', '{json.dumps(ZS)}');")
    p.goto(URL); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1500)

    # 1) manifest e íconos
    m = p.evaluate("""async () => { const l = document.querySelector('link[rel=manifest]'); const j = await (await fetch(l.href)).json();
        const ok = await Promise.all(j.icons.map(async i => (await fetch(new URL(i.src, l.href))).ok)); return {j, ok}; }""")
    j = m["j"]
    check("manifest: nombre, standalone, colores", j["short_name"]=="TOQUE" and j["display"]=="standalone" and j["theme_color"]=="#16130f" and j["start_url"]=="./")
    check("manifest: íconos 192/512 any + maskable y todos existen", {"192x192","512x512"} <= {i["sizes"] for i in j["icons"] if i["purpose"]=="maskable"} and all(m["ok"]), m["ok"])
    check("meta de Apple y versión v0.1.5", p.evaluate("!!document.querySelector('meta[name=apple-mobile-web-app-capable]') && document.querySelector('meta[name=app-version]').content==='v0.1.5'"))

    # 2) service worker
    sw = p.evaluate("""async () => { const r = await navigator.serviceWorker.ready; await new Promise(z=>setTimeout(z,600));
        const ks = await caches.keys(); const c = await caches.open(ks.find(k=>k.startsWith('toque-'))); const req = (await c.keys()).map(x=>x.url);
        return {url: r.active.scriptURL, scope: r.scope, ks, req}; }""")
    check("SW registrado con la versión en la URL", sw["url"].endswith("sw.js?v=v0.1.5") and sw["scope"]==URL, sw["url"])
    check("copia guardada: página, manifest e íconos", sw["ks"]==["toque-v0.1.5"] and URL in sw["req"] and any("manifest" in u for u in sw["req"]) and any("icon-maskable-512" in u for u in sw["req"]), sw["req"])
    p.reload(); p.wait_for_timeout(1200)
    check("la página ya la controla el SW", p.evaluate("!!navigator.serviceWorker.controller"))

    # 3) sin conexión
    ctx.set_offline(True); p.reload(); p.wait_for_timeout(1500)
    check("sin conexión: abre desde la copia (es TOQUE, no el error del navegador)", "TOQUE" in p.title() and p.query_selector("#tabbar") is not None, p.title())
    check("sin conexión: aviso arriba", p.is_visible("#pwaSr"))
    ctx.set_offline(False); p.reload(); p.wait_for_timeout(1500)
    check("con conexión: sin aviso", not p.is_visible("#pwaSr"))

    # 4) aviso Instalar (Android/Chrome)
    p.evaluate(FAKE_BIP.replace("OUT", "'accepted'")); p.wait_for_timeout(4300)
    check("aviso Instalar visible (con la banda abierta)", p.is_visible("#pwaAv") and "Instalá TOQUE" in p.inner_text("#pwaAv"))
    p.click("#pwaAv [data-pwa=instalar]"); p.wait_for_timeout(300)
    check("Instalar abre el diálogo del navegador y se va el aviso", p.evaluate("window.__pr")==1 and not p.is_visible("#pwaAv"))
    p.evaluate("dispatchEvent(new Event('appinstalled'))"); p.wait_for_timeout(200)
    check("appinstalled: mensaje", "quedó instalada" in p.inner_text("#toast"))

    # 5) Tu cuenta → Instalar la app (sin aviso del navegador: instrucciones)
    p.click("header .av"); p.wait_for_timeout(400)
    check("Tu cuenta tiene Instalar la app", "Instalar la app" in p.inner_text("#shin"))
    p.click("#shin [data-pwa=instalar]"); p.wait_for_timeout(500)
    check("instrucciones de instalación", "Instalar TOQUE" in p.inner_text("#shin") and "Agregar a la pantalla principal" in p.inner_text("#shin") and p.is_visible("#sheet"))
    p.click("#shin [data-act=cerrar]"); p.wait_for_timeout(400)
    check("Entendido cierra", not p.evaluate("document.getElementById('sheet').classList.contains('on')"))

    # 6) Ahora no
    p.evaluate(FAKE_BIP.replace("OUT", "'dismissed'")); p.wait_for_timeout(300)
    check("aviso vuelve con un nuevo ofrecimiento", p.is_visible("#pwaAv"))
    p.click("#pwaAv [data-pwa=ahoraNo]"); p.wait_for_timeout(300)
    check("Ahora no: se oculta y se recuerda", not p.is_visible("#pwaAv") and p.evaluate("!!localStorage.getItem('toque_pwa_no')"))
    p.reload(); p.wait_for_timeout(1200); p.evaluate(FAKE_BIP.replace("OUT", "'accepted'")); p.wait_for_timeout(4300)
    check("después de recargar no insiste", not p.is_visible("#pwaAv"))
    p.evaluate("localStorage.removeItem('toque_pwa_no')")

    # 7) atajo ?tab=fechas
    p.goto(URL + "?tab=fechas"); p.wait_for_timeout(1600)
    check("atajo ?tab=fechas abre Fechas y limpia la URL", p.evaluate("document.querySelector('[data-tab=fechas]').classList.contains('on')") and "tab=" not in p.url, p.url)

    # 8) pantalla de ingreso
    p.evaluate("localStorage.setItem('__NOU','1')"); p.reload(); p.wait_for_timeout(1500)
    check("sin aviso del navegador no hay botón en el ingreso", not p.is_visible("#pwaLogin"))
    p.evaluate(FAKE_BIP.replace("OUT", "'accepted'")); p.wait_for_timeout(300)
    check("ingreso: botón Instalar la app (y no el aviso de abajo)", p.is_visible("#pwaLogin") and not p.is_visible("#pwaAv"))
    p.click("#pwaLogin [data-pwa=instalar]"); p.wait_for_timeout(300)
    check("ingreso: Instalar abre el diálogo", p.evaluate("window.__pr")==1)
    p.evaluate("localStorage.removeItem('__NOU')")

    # 9) versión nueva: copia nueva y se borra la vieja
    v = p.evaluate("""async () => { await navigator.serviceWorker.register('sw.js?v=v9.9.9', {scope:'./', updateViaCache:'none'});
        for(let i=0;i<30;i++){ const ks = await caches.keys(); if(ks.includes('toque-v9.9.9') && !ks.includes('toque-v0.1.5')) return ks; await new Promise(z=>setTimeout(z,200)); }
        return await caches.keys(); }""")
    check("versión nueva: queda solo su copia", v==["toque-v9.9.9"], v)

    check("sin errores de JavaScript", not errs, errs)
    br.close()
srv.shutdown()
print(f"\n{sum(res)}/{len(res)} OK")
