# Prueba de la v0.2.2 (Etapa B: menú del ícono de TOQUE y Ajustes) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.2.2.py  (index.html se lee de /home/claude/toque)
# Cubre: 1) el ícono es botón con ▾ y abre el menú (Ir a Fechas, Ir a Mi banda, Invitar, Fijar comportamiento). 2) Ir a Fechas /
# Ir a Mi banda cambian de pestaña y Atrás vuelve. 3) Tu cuenta tiene Ajustes; elegir "Ir a Fechas" lo guarda en usuarios/u1
# (con buscoEn) y el ícono va directo; se conserva al recargar; volver a "Menú completo". 4) Invitar fijado → menú de compartir.
# 5) El círculo de perfil abre Tu cuenta y de fondo pasa a Mi banda. 6) Con reglas viejas queda en el navegador. 7) Invitad@: el
# ícono no es botón y no ve Ajustes. 8) Demo: menú sin Invitar, Ajustes en Probar como…, círculo → Mi banda.
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
def banda(n, z="CABA", **o):
    d = {"nombre":n, "generos":["Rock"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":"", "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p2", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(o); return d
DB = {"bandas/u1":banda("Admin Uno"), "admins/u1":{}, "bandas/u2":banda("Las Dos"), "usuarios/u1":{"buscoEn":["CABA"], "actualizada":{"__ts":1}}}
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
    p.add_init_script("['u1','u2','u3','u4','inv','demo','anon1'].forEach(k=>localStorage.getItem('toque_radar_'+k)||localStorage.setItem('toque_radar_'+k,'{\"on\":false}'));")   # v0.5.0: sin el Radar al iniciar (esta prueba es de antes)
    p.add_init_script("window.__UID=localStorage.getItem('__U')||''; window.__ANON=localStorage.getItem('__ANON')==='1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=localStorage.getItem('__RV')==='1'; navigator.share = async d => { window.__SHARE = d; };")
    p.goto("https://toque.test/"); p.evaluate("db => { localStorage.clear(); localStorage.setItem('__DB', JSON.stringify(db)); localStorage.setItem('__U','u1'); localStorage.setItem('toque_busco_u1','[\"CABA\"]'); }", DB)
    p.reload(); p.wait_for_timeout(1800)
    tab = lambda: p.evaluate("(document.querySelector('#tabbar [data-tab].on')||{dataset:{}}).dataset.tab||''")
    sheet = lambda: p.inner_text("#shin") if p.evaluate("document.querySelector('#sheet').classList.contains('on')") else ""
    nube = lambda: p.evaluate("(JSON.parse(localStorage.getItem('__DB'))['usuarios/u1']||{}).icono")
    # 1) menú
    check("ícono es botón con ▾", p.query_selector("#hd button.logo-b[data-act=icono] .lg-v") is not None)
    p.click("[data-tab=buscar]"); p.wait_for_timeout(400)
    p.click("#hd [data-act=icono]"); p.wait_for_timeout(300); t = sheet()
    check("menú: 4 opciones", all(x in t for x in ["Ir a Fechas","Ir a Mi banda","Invitar bandas a TOQUE","Fijar comportamiento del ícono"]), t)
    # 2) ir a pestañas + Atrás
    p.click("#shin [data-act=irFechas]"); p.wait_for_timeout(500)
    check("Ir a Fechas: pestaña Fechas y hoja cerrada", tab()=="fechas" and not sheet())
    p.click("#hd [data-act=icono]"); p.wait_for_timeout(200); p.click("#shin [data-act=irBanda]"); p.wait_for_timeout(500)
    check("Ir a Mi banda", tab()=="banda")
    p.go_back(); p.wait_for_timeout(600)
    check("Atrás vuelve a Fechas", tab()=="fechas", tab())
    # 3) Ajustes
    p.click("#hd [data-act=icono]"); p.wait_for_timeout(200); p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(300); t = sheet()
    check("Fijar comportamiento → Ajustes con Menú completo marcado", t.startswith("Ajustes") and p.query_selector("#shin [data-icono=menu].on") is not None, t[:80])
    p.evaluate("document.querySelector('#ov').click()"); p.wait_for_timeout(150)
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(400)
    check("círculo: Tu cuenta con Ajustes, de fondo Mi banda", "Tu cuenta" in sheet() and "Ajustes" in sheet() and tab()=="banda", tab())
    p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(300)
    p.click("#shin [data-icono=fechas]"); p.wait_for_timeout(500)
    check("elegir Ir a Fechas: marcado, guardado en la cuenta y en el navegador", p.query_selector("#shin [data-icono=fechas].on") is not None and nube()=="fechas" and p.evaluate("localStorage.getItem('toque_icono_u1')")=="fechas", nube())
    check("buscoEn se conserva en usuarios/u1", p.evaluate("JSON.parse(localStorage.getItem('__DB'))['usuarios/u1'].buscoEn")==["CABA"])
    p.evaluate("document.querySelector('#ov').click()"); p.wait_for_timeout(150); check("ícono sin ▾ al fijar", p.query_selector("#hd .lg-v") is None)
    p.click("#hd [data-act=icono]"); p.wait_for_timeout(500)
    check("ícono fijado: va directo a Fechas", tab()=="fechas" and not sheet())
    p.evaluate("localStorage.removeItem('toque_icono_u1')"); p.reload(); p.wait_for_timeout(1800)
    p.click("[data-tab=buscar]"); p.wait_for_timeout(300); p.click("#hd [data-act=icono]"); p.wait_for_timeout(500)
    check("al recargar (sin copia local) se lee de la cuenta", tab()=="fechas" and not sheet(), tab())
    # 4) invitar fijado
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(300); p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(200)
    p.click("#shin [data-icono=invitar]"); p.wait_for_timeout(400); p.evaluate("document.querySelector('#ov').click()"); p.wait_for_timeout(150)
    p.click("#hd [data-act=icono]"); p.wait_for_timeout(500)
    sh = p.evaluate("window.__SHARE||null")
    check("Invitar fijado: abre compartir con el link", sh and "invita=u1" in sh.get("url",""), sh)
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(300); p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(200)
    p.click("#shin [data-icono=menu]"); p.wait_for_timeout(400); p.evaluate("document.querySelector('#ov').click()"); p.wait_for_timeout(150)
    p.click("#hd [data-act=icono]"); p.wait_for_timeout(300)
    check("vuelta a Menú completo", "Fijar comportamiento del ícono" in sheet() and nube()=="menu")
    p.evaluate("document.querySelector('#ov').click()"); p.wait_for_timeout(150)
    # 6) reglas viejas
    p.evaluate("localStorage.setItem('__RV','1')"); p.reload(); p.wait_for_timeout(1800)
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(300); p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(200)
    p.click("#shin [data-icono=banda]"); p.wait_for_timeout(500); p.evaluate("document.querySelector('#ov').click()"); p.wait_for_timeout(150)
    p.click("[data-tab=buscar]"); p.wait_for_timeout(300); p.click("#hd [data-act=icono]"); p.wait_for_timeout(500)
    check("reglas viejas: queda en el navegador y anda", tab()=="banda" and nube()=="menu" and p.evaluate("localStorage.getItem('toque_icono_u1')")=="banda")
    p.evaluate("localStorage.removeItem('__RV')")
    # 7) Invitad@
    p.evaluate("localStorage.setItem('__ANON','1'); localStorage.setItem('__U','anon1'); localStorage.setItem('toque_busco_inv','[\"CABA\"]')"); p.reload(); p.wait_for_timeout(1800)
    check("Invitad@: ícono no es botón", p.query_selector("#hd [data-act=icono]") is None and p.query_selector("#hd .logo") is not None)
    p.click("#hd [data-act=quien]"); p.wait_for_timeout(300)
    check("Invitad@: su hoja con Ajustes (Radar) (v0.5.0) y sigue en Buscar", "Invitad@" in sheet() and "Ajustes (Radar)" in sheet() and tab()=="buscar", tab())
    p.evaluate("document.querySelector('#ov').click()"); p.wait_for_timeout(150)
    # 8) Demo
    p.evaluate("localStorage.clear(); localStorage.setItem('toque_modo','demo'); localStorage.setItem('toque_busco_demo','[\"CABA\"]')"); p.reload(); p.wait_for_timeout(1500)
    if p.query_selector("#hd .demo") is None: p.evaluate("()=>{ const b=document.querySelector('[data-act=irDemo],[data-act=demo]'); if(b) b.click(); }"); p.wait_for_timeout(1200)
    if "¿Dónde buscás?" in p.inner_text("#main"):
        p.click("[data-zsel=CABA]"); p.click("[data-act=zListo]"); p.wait_for_timeout(600)
    check("demo: ícono botón", p.query_selector("#hd .demo") is not None and p.query_selector("#hd [data-act=icono]") is not None)
    p.click("[data-tab=buscar]"); p.wait_for_timeout(300); p.click("#hd [data-act=icono]"); p.wait_for_timeout(300); t = sheet()
    check("demo: menú sin Invitar", "Ir a Fechas" in t and "Invitar" not in t, t)
    p.evaluate("document.querySelector('#ov').click()"); p.wait_for_timeout(150); p.click("#hd [data-act=quien]"); p.wait_for_timeout(300)
    check("demo: Probar como… con Ajustes, de fondo Mi banda", "Probar como" in sheet() and "Ajustes" in sheet() and tab()=="banda")
    p.click("#shin [data-act=ajustes]"); p.wait_for_timeout(200)
    check("demo: Ajustes sin Invitar", "Invitar" not in sheet() and "Ir a Mi banda" in sheet())
    p.click("#shin [data-icono=fechas]"); p.wait_for_timeout(300); p.evaluate("document.querySelector('#ov').click()"); p.wait_for_timeout(150)
    p.click("[data-tab=buscar]"); p.wait_for_timeout(300); p.click("#hd [data-act=icono]"); p.wait_for_timeout(400)
    check("demo: fijado en el navegador", tab()=="fechas" and p.evaluate("localStorage.getItem('toque_icono_demo')")=="fechas")
    br.close()
print("errores:", errs[:5])
print("RESULTADO:", sum(res), "/", len(res), "· errores de página:", len(errs))
