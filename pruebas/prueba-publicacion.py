# Prueba de v0.1.2 (Etapa 5.1b: Crear publicación para Instagram) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-publicacion.py  (index.html se lee de /home/claude/toque)
# Cubre: quién ve "Crear publicación" (fechas vigentes Próximo toque / Grilla incompleta, solo bandas de la grilla); el botón
# en el día del Calendario; los 5 formatos × 3 diseños (tamaño del canvas, sin errores); la Principal de otra banda (se pide
# a Firestore) y una foto del dispositivo; el texto del posteo (@, hashtags, "+ 1 banda a confirmar"); Copiar texto;
# Descargar (nombre del archivo); Compartir con el menú del celular (simulado) y sin él (descarga); Volver y Atrás; demo.
# Deja imágenes de muestra en /tmp/pt/pub/ para mirarlas.
import io, json, base64, datetime, os
from zoneinfo import ZoneInfo
from PIL import Image
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"; OUT = "/tmp/pt/pub/"; os.makedirs(OUT, exist_ok=True)
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
HOY = datetime.datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
D = lambda n: (HOY + datetime.timedelta(days=n)).isoformat()
def jpg(w, h, col):
    im = Image.new("RGB", (w, h), col)
    for i in range(0, w, 40): im.paste((min(255, col[0]+60), col[1], col[2]), (i, 0, i+12, h))
    b = io.BytesIO(); im.save(b, "JPEG", quality=85); return b.getvalue()
FOTO_U2 = "data:image/jpeg;base64," + base64.b64encode(jpg(900, 600, (40, 90, 160))).decode()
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
      "bandas/u2/fotos/f1":{"d":FOTO_U2, "w":900, "h":600, "subida":{"__ts":3}}}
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
    # --- quién ve el botón
    abrir("fB"); check("Próximo toque con u1 en la grilla: Crear publicación", tiene())
    tab("fechas"); abrir("fI"); check("Grilla incompleta que organiza u1: Crear publicación", tiene())
    abrir("fA"); check("Se busca banda: sin botón", not tiene())
    abrir("fD"); check("Próximo toque ajeno: sin botón (sigue Compartir)", not tiene() and p.is_visible("#actin [data-act=compartirF]"))
    abrir("fG"); check("cancelada: sin botón", "canceló" in p.inner_text("#main") and not tiene())
    # --- pantalla de publicación (fI: grilla incompleta)
    abrir("fI"); p.click("#main [data-pubf]"); p.wait_for_timeout(900)
    check("se abre Crear publicación", "Crear publicación" in p.inner_text("#main h1") and p.is_visible("#pubC"))
    check("arranca en Historia 9:16 + Afiche", esperar("h9/afiche")==[1080, 1920, "h9/afiche"], lienzo())
    tam = {"h9":(1080,1920), "f45":(1080,1350), "p34":(1080,1440), "c11":(1080,1080), "hz":(1080,566)}
    malos = []
    for dis in ["afiche","fotos","minimal"]:
        p.click(f"[data-pdis={dis}]")
        for fm, (w, h) in tam.items():
            p.click(f"[data-pfmt={fm}]"); l = esperar(f"{fm}/{dis}")
            if l != [w, h, f"{fm}/{dis}"]: malos.append([fm, dis, l])
            guardar(f"fI-{dis}-{fm}")
    check("los 15 formatos × diseños se dibujan con su tamaño", not malos, malos)
    check("sin errores al dibujar", not errs, errs[:2])
    t = p.inner_text("#pubFotos")
    check("Marea Dos usa su Principal (pedida a Firestore)", "Principal de la banda" in p.inner_text("[data-pubk=u2]"), t.replace("\n"," | "))
    check("Los Uno sin Principal y Los Invitados sin foto", "Sin foto Principal" in p.inner_text("[data-pubk=u1]") and "Sin foto" in p.inner_text("[data-pubk=n2]"))
    with p.expect_file_chooser() as fc: p.click("[data-pubk=u1] [data-act=pubFotoM]")
    fc.value.set_files({"name":"yo.jpg", "mimeType":"image/jpeg", "buffer":jpg(1600, 1200, (160, 60, 40))}); p.wait_for_timeout(1500)
    check("foto del dispositivo para Los Uno (no se sube)", "Del dispositivo" in p.inner_text("[data-pubk=u1]") and not any(k.startswith("bandas/u1/fotos") for k in p.evaluate("Object.keys(JSON.parse(localStorage.getItem('__DB')))")))
    p.click("[data-pdis=fotos]"); p.click("[data-pfmt=h9]"); esperar("h9/fotos"); p.wait_for_timeout(300); guardar("fI-fotos-h9-con-fotos")
    px = p.evaluate("(()=>{const x=document.querySelector('#pubC').getContext('2d'); return [...x.getImageData(270, 200, 1, 1).data.slice(0,3), ...x.getImageData(810, 200, 1, 1).data.slice(0,3)];})()")
    check("el mosaico usa las fotos (rojiza de Los Uno, azul de Marea Dos)", px[0] > px[2] and px[5] > px[3], px)
    p.click("[data-pubk=n2] [data-act=pubFotoNo]") if p.query_selector("[data-pubk=n2] [data-act=pubFotoNo]") else None
    p.click("[data-pubk=u2] [data-act=pubFotoNo]"); p.wait_for_timeout(300)
    check("Sin foto y volver a la Principal", "Sin foto (tiene Principal)" in p.inner_text("[data-pubk=u2]") and p.is_visible("[data-pubk=u2] [data-act=pubFotoP]"))
    p.click("[data-pubk=u2] [data-act=pubFotoP]"); p.wait_for_timeout(300)
    # --- texto
    tx = p.input_value("#pubTxt")
    check("texto del posteo con grilla, @, a confirmar y hashtags", all(s in tx for s in ["Grilla:", "Los Uno @losuno", "Marea Dos @mareados", "Los Invitados", "+ 1 banda a confirmar", "#rock", "#blues", "#caba", "Solo mayores de 18", "$5.000", "luchorcompartidos.github.io/toque"]), tx.replace("\n"," | "))
    p.fill("#pubTxt", "texto cambiado"); p.click("[data-act=pubCopiar]"); p.wait_for_timeout(300)
    check("Copiar texto copia lo editado", p.evaluate("navigator.clipboard.readText()")=="texto cambiado", toast())
    p.click("[data-act=pubTxtRe]"); p.wait_for_timeout(200)
    check("Volver al texto armado", "Grilla:" in p.input_value("#pubTxt"))
    p.uncheck("#pubUrl"); p.wait_for_timeout(500)
    check("se puede sacar la dirección de la imagen", not p.is_checked("#pubUrl"))
    # --- descargar y compartir (sin menú: descarga)
    p.click("[data-pdis=afiche]"); p.click("[data-pfmt=f45]"); esperar("f45/afiche"); p.wait_for_timeout(400)
    with p.expect_download() as dl: p.click("[data-act=pubBajar]")
    check("Descargar baja un JPG con nombre de fecha, formato y diseño", dl.value.suggested_filename==f"toque-{D(4)}-feed-afiche.jpg", dl.value.suggested_filename)
    with p.expect_download() as dl: p.click("[data-act=pubShare]")
    check("Compartir sin menú del celular: descarga y avisa", dl.value.suggested_filename.endswith(".jpg") and "descarg" in toast(), toast())
    # --- Volver: a la fecha
    p.click("#hd [data-act=back]"); p.wait_for_timeout(500)
    check("Volver lleva a la fecha", tiene() and "Bar u1" in p.inner_text("#main h1"))
    # --- con menú de compartir (simulado) y desde el Calendario
    p.evaluate("localStorage.setItem('__SH','1')"); p.reload(); p.wait_for_timeout(1600)
    tab("fechas"); p.click("[data-segfl=cal]"); p.wait_for_timeout(400)
    y, m = int(D(2)[:4]), int(D(2)[5:7])
    if (y, m) != (HOY.year, HOY.month): p.click("[data-cmes='1']"); p.wait_for_timeout(200)
    p.click(f"[data-cdia='{D(2)}']"); p.wait_for_timeout(400)
    check("Calendario: el día muestra Crear publicación para Instagram", p.is_visible("#main .pubcal[data-pubf=fB]"))
    p.click("#main .pubcal[data-pubf=fB]"); p.wait_for_timeout(900); esperar("f45/afiche")
    check("se recuerdan formato y diseño elegidos", p.get_attribute("[data-pfmt=f45]","class").endswith("on") and p.get_attribute("[data-pdis=afiche]","class").endswith("on"))
    p.wait_for_timeout(600); p.click("[data-act=pubShare]"); p.wait_for_timeout(900)
    sh = p.evaluate("window.__sh")
    check("Compartir abre el menú con un JPG", sh and sh[0][0][0]==f"toque-{D(2)}-feed-afiche.jpg" and sh[0][0][1]=="image/jpeg" and sh[0][0][2] > 20000, sh)
    check("y copia el texto del posteo", "Próximo toque" in p.evaluate("navigator.clipboard.readText()") and "copiado" in toast(), toast())
    p.evaluate("history.back()"); p.wait_for_timeout(500)
    check("Atrás desde el Calendario vuelve al Calendario", p.is_visible("#main .cal") and p.is_visible("#main .pubcal[data-pubf=fB]"))
    # --- otra cuenta (u3) no puede abrirla
    p.evaluate("localStorage.setItem('__U','u3')"); p.reload(); p.wait_for_timeout(1600)
    abrir("fB"); check("u3 (no está en la grilla) no ve Crear publicación en fB", "Bar u2" in p.inner_text("#main h1") and not tiene())
    # --- demo
    p.evaluate("localStorage.setItem('toque_modo','demo'); localStorage.removeItem('__SH')"); p.reload(); p.wait_for_timeout(1300)
    abrir("f7"); check("demo: Los Faroles ve Crear publicación en su Próximo toque", tiene())
    p.click("#main [data-pubf]"); p.wait_for_timeout(900)
    p.click("[data-pdis=minimal]"); p.click("[data-pfmt=c11]"); l = esperar("c11/minimal"); guardar("demo-f7-minimal-c11")
    check("demo: se dibuja", l==[1080, 1080, "c11/minimal"], l)
    check("sin errores de página", not errs, errs[:3])
    br.close()
print(f"\n{sum(res)} de {len(res)} controles bien")
