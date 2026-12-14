# Prueba de v0.6.7 (foto completa en la publicación, otra foto del perfil, guía en Fotos) con Firebase simulado. Uso:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.6.7.py  (index.html se lee de /home/claude/toque)
import io, json, base64, datetime, os
from zoneinfo import ZoneInfo
from PIL import Image
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"; OUT = "/tmp/pt/pub067/"; os.makedirs(OUT, exist_ok=True)
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
HOY = datetime.datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
D = lambda n: (HOY + datetime.timedelta(days=n)).isoformat()
def jpg(w, h, col):
    im = Image.new("RGB", (w, h), col)
    for i in range(0, w, 40): im.paste((min(255, col[0]+60), col[1], col[2]), (i, 0, i+12, h))
    b = io.BytesIO(); im.save(b, "JPEG", quality=85); return b.getvalue()
du = lambda b: "data:image/jpeg;base64," + base64.b64encode(b).decode()
FOTO_U2 = du(jpg(900, 600, (40, 90, 160))); FOTO_U2b = du(jpg(1080, 300, (160, 60, 40))); FOTO_U2c = du(jpg(600, 600, (30, 150, 60)))
FOTO_U1 = du(jpg(600, 1000, (200, 180, 40)))
def banda(n, ig=""): return {"nombre":n, "generos":["Rock"], "zona":"CABA", "zonas":["CABA"], "wa":"5491100000000", "ig":ig, "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
def fecha(org, dia, grilla, libres, tipo="busca", hora="21:00", **o):
    d = {"org":org, "tipo":tipo, "fecha":dia, "hora":hora, "zona":"CABA", "local":"bar", "lugar":"Bar " + org, "loc":"",
         "menores":{"t":"no", "h":22}, "grilla":[{"id":g} if g.startswith("u") else {"nombre":g} for g in grilla], "libres":libres, "generos":["Rock","Blues"], "pub":80, "ticket":5000, "arr":70,
         "equipo":[], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
F = {"fB": fecha("u2", D(2), ["u2","u1"], 0, "cerrada", hora="22:00"),          # u1 en la grilla de un Próximo toque → sí
     "fI": fecha("u1", D(4), ["u1","u2","Los Invitados"], 1, "incompleta"),     # u1 organiza una Grilla incompleta → sí (+1 a confirmar)
     "fA": fecha("u1", D(5), ["u1"], 2),                                        # Se busca banda → no
     "fD": fecha("u2", D(6), ["u2","u3"], 0, "cerrada"),                        # cerrada ajena → no
     "fE": fecha("u2", D(-3), ["u2","u1"], 0, "cerrada"),                       # pasada → no
     "fG": fecha("u2", D(7), ["u2","u1"], 0, "cerrada", cancelada={"__ts":9})}  # cancelada → no
DB = {"bandas/u1":banda("Los Uno", "losuno"), "bandas/u2":dict(banda("Marea Dos", "@mareados"), fotoP="f1"), "bandas/u3":banda("Tres"),
      "bandas/u2/fotos/f1":{"d":FOTO_U2, "w":900, "h":600, "subida":{"__ts":3}},
      "bandas/u2/fotos/f2":{"d":FOTO_U2b, "w":1080, "h":300, "subida":{"__ts":4}}, "bandas/u2/fotos/f3":{"d":FOTO_U2c, "w":600, "h":600, "subida":{"__ts":5}},
      "bandas/u1/fotos/f1":{"d":FOTO_U1, "w":600, "h":1000, "subida":{"__ts":3}}}
DB["bandas/u2"]["fotoOc"] = ["f3"]; DB["bandas/u1"]["fotoP"] = "f1"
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
    ctx = br.new_context(viewport={"width":400,"height":860}, timezone_id="America/Argentina/Buenos_Aires", accept_downloads=True); ctx.route("**/*", route)
    ctx.grant_permissions(["clipboard-read","clipboard-write"], origin="https://toque.test")
    p = ctx.new_page()
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.add_init_script(f"window.__UID=localStorage.getItem('__U')||'u1'; window.TOQUE_FB_BASE='https://mock.test/'; window.__REGLAS_VIEJAS=false; localStorage.setItem('toque_busco_'+window.__UID, '{json.dumps(ZS)}'); localStorage.setItem('toque_busco_demo', '{json.dumps(ZS)}');"
                      "if(localStorage.getItem('__SH')==='1'){ window.__sh=[]; navigator.canShare=()=>true; navigator.share=d=>{ window.__sh.push(d.files.map(f=>[f.name,f.type,f.size])); return Promise.resolve(); }; }")
    p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(1600)
    toast = lambda: p.evaluate("(document.querySelector('#toast')||{}).textContent||''")
    def tab(t):
        for _ in range(4):
            if p.is_visible(f"[data-tab={t}]"): break
            p.evaluate("history.back()"); p.wait_for_timeout(350)
        p.click(f"[data-tab={t}]"); p.wait_for_timeout(600)
    def abrir(fid):
        tab("fechas")
        if p.query_selector("[data-segfl=fechas]"): p.click("[data-segfl=fechas]"); p.wait_for_timeout(300)
        p.click("[data-segf=todas]"); p.wait_for_timeout(300)
        p.click(f"#main .item[data-fecha={fid}], #main [data-fecha={fid}]"); p.wait_for_timeout(500)
    tiene = lambda: bool(p.query_selector("#main [data-pubf]"))
    def lienzo(): return p.evaluate("(()=>{const c=document.querySelector('#pubC'); return c ? [c.width, c.height, c.dataset.listo||''] : null;})()")
    def esperar(k):
        for _ in range(30):
            l = lienzo()
            if l and l[2]==k: return l
            p.wait_for_timeout(150)
        return lienzo()
    def guardar(nombre):
        d = p.evaluate("document.querySelector('#pubC').toDataURL('image/jpeg', .85)")
        open(OUT + nombre + ".jpg", "wb").write(base64.b64decode(d.split(",")[1]))

    px = lambda X, Y: p.evaluate(f"Array.from(document.querySelector('#pubC').getContext('2d').getImageData({X},{Y},1,1).data).slice(0,3)")
    abrir("fI"); p.click("#main [data-pubf]"); p.wait_for_timeout(900)
    p.click("[data-pdis=fotos]"); p.click("[data-pfmt=c11]"); esperar("c11/fotos"); p.wait_for_timeout(800)
    check("tres opciones de Ajuste y arranca en Completa", len(p.query_selector_all("[data-paj]"))==3 and "on" in p.get_attribute("[data-paj=completa]", "class"))
    check("Completa: sin botón Encuadre", not p.query_selector("[data-act=pubFotoPos]"))
    p.click("[data-pubk=u2] [data-act=pubFotoOtra]"); p.wait_for_timeout(900)
    ids = p.evaluate("[...document.querySelectorAll('[data-pubk=u2] .pubo [data-fid]')].map(b=>b.dataset.fid)")
    check("Otra del perfil de otra banda: Visibles y Principal, sin la Oculta", ids==["f1","f2"], ids)
    p.click("[data-pubk=u2] [data-fid=f2]"); p.wait_for_timeout(900)
    check("elegida otra foto: estado y se cierra la lista", "Otra foto del perfil" in p.inner_text("[data-pubk=u2]") and not p.query_selector("[data-pubk=u2] .pubo"), p.inner_text("[data-pubk=u2]").replace("\n"," | "))
    esperar("c11/fotos"); p.wait_for_timeout(600); guardar("completa")
    # mosaico c11 con 4 lugares (2×2): u2 es el segundo (arriba a la derecha). La foto f2 (1080×300, roja) entera deja franjas difuminadas arriba y abajo.
    arriba, medio = px(810, 3), px(810, 125)   # v0.6.8: la foto entera sube y deja un margen chico arriba
    check("Completa: la foto alargada entra entera (fondo difuminado arriba, foto al medio)", medio[0] > 140 and arriba[0] < medio[0] - 30, [arriba, medio])
    p.click("[data-paj=rellenar]"); p.wait_for_timeout(300); esperar("c11/fotos"); p.wait_for_timeout(500); guardar("rellenar")
    arriba2 = px(810, 20)
    check("Rellenar: la foto llena el lugar", arriba2[0] > 140, arriba2)
    check("Rellenar: aparece Encuadre", "Encuadre: Centro" in p.inner_text("[data-pubk=u2]"))
    p.click("[data-pubk=u2] [data-act=pubFotoPos]"); p.wait_for_timeout(500)
    check("Encuadre cambia a Arriba / izq.", "Encuadre: Arriba / izq." in p.inner_text("[data-pubk=u2]"))
    p.click("[data-paj=auto]"); p.wait_for_timeout(500); esperar("c11/fotos"); p.wait_for_timeout(400); guardar("auto")
    check("Auto: la muy alargada no se recorta (queda entera)", px(810, 3)[0] < 140, px(810, 3))
    check("se recuerda el ajuste", '"aj":"auto"' in p.evaluate("localStorage.getItem('toque_pub')"))
    p.click("[data-pubk=u1] [data-act=pubFotoOtra]"); p.wait_for_timeout(900)
    check("mi banda: ve sus fotos del perfil", p.evaluate("[...document.querySelectorAll('[data-pubk=u1] .pubo [data-fid]')].map(b=>b.dataset.fid)")==["f1"])
    p.evaluate("history.back()"); p.wait_for_timeout(500)
    tab("banda"); p.click("[data-paso=fotos]"); p.wait_for_timeout(900)
    t = p.inner_text("#main")
    check("Fotos: guía para publicaciones", "Para que salga bien en las publicaciones" in t)
    check("Fotos: aviso en la foto alargada (600×1000)", "muy alargada" in t, t[:300].replace("\n"," | "))
    check("sin errores de página", not errs, errs[:2])
    br.close()
print(f"\n{sum(res)} de {len(res)} controles bien")
