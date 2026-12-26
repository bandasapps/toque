# Capturas de MANUAL-DE-USO.md con Firebase simulado y datos de ejemplo (ninguna banda real). Uso:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/capturas-manual.py [salida] [filtro]
# Tipografía: /tmp/ft/package/files/figtree-latin-wght-normal.woff2 (npm pack @fontsource-variable/figtree); si no está, usa la del sistema.
import io, json, base64, datetime, os, sys, math, re, random
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from playwright.sync_api import sync_playwright
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"; OUT = (sys.argv[1] if len(sys.argv) > 1 else "/home/claude/toque/manual/img").rstrip("/") + "/"; os.makedirs(OUT, exist_ok=True)
FILTRO = sys.argv[2] if len(sys.argv) > 2 else ""
TXT = os.environ.get("TXT", "")   # carpeta para volcar también el texto de cada pantalla
FTE = "/tmp/ft/package/files/figtree-latin-wght-normal.woff2"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
HOY = datetime.datetime.now(ZoneInfo("America/Argentina/Buenos_Aires")).date()
AHORA = datetime.datetime.now().timestamp()*1000
D = lambda n: (HOY + datetime.timedelta(days=n)).isoformat()
def foto(tono, semilla, w=1080, h=810):   # escenario dibujado: luces, equipos y público (sin personas reales)
    r = random.Random(semilla); im = Image.new("RGB", (w, h), (18, 14, 20)); d = ImageDraw.Draw(im, "RGBA")
    for i in range(6):
        x = w*(i+.5)/6; dx = r.randint(-220, 220); c = tono if i % 2 else (250, 180, 90)
        d.polygon([(x-8, 0), (x+8, 0), (x+dx+120, h*.8), (x+dx-120, h*.8)], fill=c+(60,))
    im = im.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, h*.76, w, h], fill=(30, 22, 24))
    for x in (w*.12, w*.72):
        d.rounded_rectangle([x, h*.46, x+w*.16, h*.76], 12, fill=(38, 32, 34), outline=(120, 105, 95), width=4)
        for a in (0, 1):
            for b in (0, 1): cx, cy, q = x+w*(.045+.07*a), h*(.56+.12*b), w*.028; d.ellipse([cx-q, cy-q, cx+q, cy+q], fill=(20, 17, 18), outline=(90, 80, 75), width=3)
    q = w*.1; d.ellipse([w*.5-q, h*.52, w*.5+q, h*.52+2*q], fill=tono+(255,), outline=(235, 225, 210), width=8)
    for x, y in ((.38, .42), (.62, .42), (.33, .36), (.67, .35)): d.ellipse([w*x-70, h*y, w*x+70, h*y+16], fill=(230, 180, 80)); d.line([w*x, h*y, w*x, h*.76], fill=(150, 140, 130), width=4)
    for i in range(26):
        x = w*i/25 + r.randint(-14, 14); q = r.randint(28, 42); y = h*.93 + r.randint(-24, 16); d.ellipse([x-q, y-q, x+q, y+q], fill=(8, 6, 8)); d.rectangle([x-q*1.3, y+q*.7, x+q*1.3, h], fill=(8, 6, 8))
    b = io.BytesIO(); im.save(b, "JPEG", quality=82); return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(), w, h
def lk(p, t, k): return {"p":p, "t":p, "url":("https://www.youtube.com/watch?v=" if p=="youtube" else "https://open.spotify.com/track/")+k, "titulo":t}
def banda(n, g, z, **o):
    d = {"nombre":n, "generos":g, "zona":z, "zonas":[z], "wa":"5491100000000", "ig":re.sub(r"\W", "", n.lower()), "mail":"", "links":[], "shows":[], "equipoZonas":[z], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p2", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
    d.update(o); d["zonas"] = sorted({s["zona"] for s in d["shows"] if s["zona"] in ZS} | {z}); return d
sh = lambda z, l, pub, a, b, arr: {"zona":z, "local":l, "pub":pub, "pmin":a, "pmax":b, "arr":arr}
Bs = {
 "u1": banda("Los Faroles", ["Rock","Blues"], "CABA", bio="Rock de barrio con alma de blues. Tocamos juntos desde 2019 y estamos presentando nuestro segundo disco.", subz=["Almagro","Boedo"], fotoP="f1",
     links=[lk("youtube","Vereda sin luz (en vivo)","abcdefghi01"), lk("spotify","Tren de la una","4aBcDeFgHiJkLmNoPqRsT1")], shows=[sh("CABA","bar",80,3000,5000,70), sh("CABA","club",180,5000,8000,60)]),
 "u2": banda("Marea Baja", ["Indie","Rock","Pop"], "CABA", bio="Canciones para escuchar con los ojos cerrados. Cuatro integrantes, dos voces.", subz=["Palermo"], fotoP="f1",
     links=[lk("spotify","Marejada","4aBcDeFgHiJkLmNoPqRsT2"), lk("youtube","Costanera (sesión)","abcdefghi02")], shows=[sh("CABA","bar",90,4000,6000,70), sh("CABA","club",250,6000,9000,65)]),
 "u3": banda("Hollín", ["Rock","Blues"], "CABA", links=[lk("youtube","Chapa y pintura","abcdefghi03")], shows=[sh("CABA","bar",70,3000,5000,70)]),
 "u4": banda("La Sudestada Funk", ["Funk","Jazz","Pop"], "CABA", estado="busca", buscaInstr="Bajo", shows=[sh("CABA","bar",90,4000,7000,70)]),
 "u5": banda("Mala Junta", ["Punk","Ska","Rock"], "Buenos Aires", part="Morón", loca="Haedo", shows=[sh("Buenos Aires","bar",100,2500,4000,80), sh("CABA","bar",60,3000,4500,75)]),
 "u6": banda("Eco Lunar", ["Rock","[Tributo] / [Homenaje]"], "CABA", genTrib="Los Cometas", genTribT="hom", fotoP="f1", shows=[sh("CABA","club",200,6000,9000,60)]),
 "u7": banda("Cumbia Sideral", ["Cumbia","Reggae"], "La Plata", shows=[sh("La Plata","club",300,5000,7000,65)]),
 "u8": banda("Trueno Azul", ["Rock","Pop"], "Rosario", estado="busca", buscaInstr="Voz", shows=[sh("Rosario","club",200,4000,6000,65)]),
}
EQ = {"u1":[{"rol":"bateria","eq":"Pearl Export 5 cuerpos","pot":"","ap":True},{"rol":"ampBajo","eq":"Ampeg BA-210","pot":"450 W","ap":True},{"rol":"ampGuitarra","eq":"Fender Hot Rod Deluxe","pot":"40 W","ap":False}],
      "u2":[{"rol":"monitores","eq":"2 QSC K10.2","pot":"2000 W","ap":True},{"rol":"consola","eq":"Behringer XR18","pot":"","ap":True}], "u3":[{"rol":"ampBajo","eq":"Fender Rumble 500","pot":"500 W","ap":True}]}
def local(n, z, t, **o):
    d = {"nombre":n, "zona":z, "tipo":t, "creador":"u2", "por":"u2", "ver":"", "ig":"", "carta":"", "comida":"nc", "acceso":"nc", "bano":"nc", "barrio":"", "part":"", "loca":"", "dir":"", "gm":"", "creado":{"__ts":1}}; d.update(o); return d
Ls = {
 "l1": local("Bar La Rueda Loca","CABA","bar", barrio="Palermo", dir="Thames y Gorriti", ig="larueda.loca", comida="comida", acceso="si", bano="no", blE="si", blN="Traer platillos, fierros y amplificadores.",
     bl=[{"k":"mics","n":3,"d":"Shure SM58"},{"k":"bateria","n":1,"d":"De la casa"},{"k":"monitores","n":2,"d":""},{"k":"consola","n":1,"d":""}], blP="b", blU="u2", blT={"__ts":AHORA - 20*864e5}),
 "l2": local("Sala Cósmica","CABA","club", barrio="Almagro", dir="Av. Corrientes 3800", ig="salacosmica", comida="bebida", acceso="si", bano="si"),
 "l3": local("El Galpón de Tito","CABA","bar", barrio="Boedo", dir="Av. Boedo y San Ignacio", comida="bebida", acceso="no", bano="no", blE="no"),
 "l4": local("Club Los Aromos","Buenos Aires","club", part="Morón", loca="Haedo", comida="comida", acceso="si", bano="si")}
R = lambda l, b, n, t, d, tl: (f"resenas/{l}_{b}", {"loc":l, "banda":b, "n":n, "txt":t, "f":D(-d), "tl":tl})
def fecha(org, dia, grilla, libres, tipo, l, gen, **o):
    L = Ls[l] if l else {"zona":"CABA","tipo":"bar","nombre":""}
    d = {"org":org, "tipo":tipo, "fecha":D(dia), "hora":"21:00", "zona":L["zona"], "local":L["tipo"], "lugar":L["nombre"], "loc":l, "menores":{"t":"hasta","h":22},
         "grilla":[{"id":g} if g in Bs else {"nombre":g} for g in grilla], "libres":libres, "generos":gen, "pub":90, "ticket":5000, "arr":70, "equipo":["mics","bateria","monitores","consola"] if l=="l1" else [], "nota":"", "creada":{"__ts":5}, "actualizada":{"__ts":5}}
    d.update(o); return d
Fs = {
 "f1": fecha("u1", 7, ["u1","u3"], 1, "incompleta", "l1", ["Rock","Blues"], nota="Prueba de sonido a las 19. Compartimos batería."),
 "f2": fecha("u2", 5, ["u2"], 2, "busca", "l2", ["Rock","Indie","Pop"], pub=150, ticket=7000, arr=60, nota="Buscamos dos bandas con temas propios."),
 "f3": fecha("u1", 14, ["u1","u2","u6"], 0, "cerrada", "l2", ["Rock","Indie"], hora="22:00", ticket=8000),
 "f4": fecha("u3", 1, ["u3","Los del Pasaje"], 0, "cerrada", "l3", ["Rock","Blues"]),
 "f5": fecha("u5", 9, ["u5"], 3, "busca", "l4", ["Punk","Ska"]),
 "f6": fecha("u4", 0, ["u4","Trío Bonaerense"], 0, "cerrada", "l3", ["Funk","Jazz"]),
 "f7": fecha("u1", -12, ["u1","u3"], 0, "cerrada", "l3", ["Rock"]),
 "f8": fecha("u6", 20, ["u6"], 1, "busca", "l1", ["Rock"]),
}
DB = {"config/general":{}, "reglasVer/43":{"v":43}}
DB.update({"bandas/"+k:v for k, v in Bs.items()}); DB.update({"locales/"+k:v for k, v in Ls.items()}); DB.update({"fechas/"+k:v for k, v in Fs.items()})
for k, v in EQ.items():
    DB["equipos/"+k] = {"musicos":v, "equipoZonas":["CABA"]}; DB["aportes/"+k] = {"musicos":[x for x in v if x["ap"]], "equipoZonas":["CABA"]}
for k, c, s in (("u1",(200,80,40),1),("u2",(50,110,190),2),("u6",(130,70,180),3)):
    f, w, h = foto(c, s); DB[f"bandas/{k}/fotos/f1"] = {"d":f, "w":w, "h":h, "subida":{"__ts":3}}
f, w, h = foto((40,150,110), 9); DB["bandas/u1/fotos/f2"] = {"d":f, "w":w, "h":h, "subida":{"__ts":4}}
DB.update([R("l1","u2",5,"Muy buena onda del encargado, nos dejó probar sonido con tiempo.",45,"bar"), R("l1","u3",4,"Buen sonido y pagan en la noche. El escenario es chico para cinco.",20,"bar"),
  R("l2","u4",5,"La mejor sala para tocar funk: sonido y luces de primera.",10,"club"), R("l2","u1",4,"Muy buena, algo cara la barra.",60,"club"), R("l3","u1",3,"Acústica cruda pero honesta.",12,"bar"), R("l4","u5",4,"Camarín, monitores y público que escucha.",15,"club")])
for a, b in (("u1","u2"),("u2","u1"),("u3","u1"),("u1","u6")): DB[f"intereses/{a}_{b}"] = {"de":a, "para":b, "cuando":{"__ts":2}}
for f, b in (("f1","u6"),("f1","u5")): DB[f"postulaciones/{f}_{b}"] = {"fecha":f, "banda":b, "org":Fs[f]["org"], "cuando":{"__ts":2}}
ADM = {"admins/u1":{"nombre":"Los Faroles","por":"","cuando":{"__ts":1}}, "admins/u2":{"nombre":"Marea Baja","por":"u1","cuando":{"__ts":2}},
  "reportes/l1_u3_u2":{"res":"l1_u3","loc":"l1","banda":"u3","por":"u2","motivo":"falsa","nota":"No tocaron ese día.","cuando":{"__ts":3}},
  "pre/p1":dict(banda("Ruta Perdida",["Rock"],"CABA"), subz=[]), "preClave/p1":{"tok":"ejemplo"}}
errs = []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/datos/"): return r.fulfill(body=open("/home/claude/toque/datos/localidades-pba.json").read(), content_type="application/json")
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"): return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    if "fonts.googleapis" in u and os.path.exists(FTE): return r.fulfill(body="@font-face{font-family:Figtree;font-weight:300 900;src:url(https://fonts.gstatic.com/f.woff2) format('woff2')}", content_type="text/css")
    if "fonts.gstatic" in u and os.path.exists(FTE): return r.fulfill(body=open(FTE, "rb").read(), content_type="font/woff2", headers={"Access-Control-Allow-Origin":"*"})
    if "nominatim" in u:   # mapa simulado para las direcciones de ejemplo
        alm = "Corrientes" in u or "corrientes" in u
        return r.fulfill(body=json.dumps([{"address":{"road":"Avenida Corrientes" if alm else "Thames","house_number":"3800" if alm else "1600","suburb":"Almagro" if alm else "Palermo","city":"Buenos Aires","state":"Ciudad Autónoma de Buenos Aires","ISO3166-2-lvl4":"AR-C","country":"Argentina"}}]), content_type="application/json", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
class Sesion:
    def __init__(s, br, uid="u1", admin=False, extra=None, busco=True, alto=820, sinB=False):
        s.ctx = br.new_context(viewport={"width":390,"height":alto}, device_scale_factor=2, timezone_id="America/Argentina/Buenos_Aires", locale="es-AR", has_touch=True); s.ctx.route("**/*", route)
        p = s.p = s.ctx.new_page(); p.set_default_timeout(4000); p.on("pageerror", lambda e: errs.append(str(e)))
        db = dict(DB); db.update(ADM if admin else {}); db.update(extra or {})
        if uid and busco: db["usuarios/"+uid] = {"buscoEn":["CABA","Buenos Aires"]}
        p.add_init_script(f"window.__UID='{uid}'; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_pwa_no', '9999999999999');")
        p.goto("https://toque.test/"); p.evaluate("db => { localStorage.setItem('__DB', JSON.stringify(db)); }", db); p.reload(); p.wait_for_timeout(1700)
        p.add_style_tag(content="#pwaAv,.toast,#vsUpd,#pwaSr{display:none!important} *{animation:none!important;transition:none!important;caret-color:transparent!important}")
    def c(s, sel, ms=450):
        s.p.click(sel); s.p.wait_for_timeout(ms); return s
    def tab(s, t):
        for _ in range(5):
            if s.p.is_visible(f"[data-tab={t}]"): break
            s.p.evaluate("history.back()"); s.p.wait_for_timeout(350)
        return s.c(f"[data-tab={t}]", 700)
    def a(s, texto):   # baja hasta un texto
        s.p.evaluate("t=>{const w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode()){if(n.nodeValue.includes(t)&&n.parentElement.offsetParent){n.parentElement.scrollIntoView({block:'start'});const sh=document.querySelector('#sheet.on');(sh||window).scrollBy(0,-70);return}}console.log('no',t)}", texto); s.p.wait_for_timeout(200); return s
    def foto(s, nombre, marcas=(), clip=None, abajo=False, pie=False):   # marcas = selectores que se numeran 1, 2, 3…; clip = (y0, y1) en px de pantalla
        p = s.p
        if abajo: p.evaluate("(()=>{const h=document.querySelector('.sheet.on'); if(h) h.scrollTo(0,99999); else scrollTo(0,99999)})()")
        p.wait_for_timeout(200); im = Image.open(io.BytesIO(p.screenshot())).convert("RGB"); d = ImageDraw.Draw(im); W, H = im.size
        fu = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 30)
        if pie: d.rectangle([0, clip[1]*2-68, W, H], fill=(22, 19, 15))
        for i, m in enumerate(marcas, 1):
            r = next((x for x in (e.bounding_box() for e in p.query_selector_all(m) if e.is_visible()) if x and (0 if m.startswith("#hd") else 58) <= x["y"] < H/2 - 8), None)
            if not r: print("   SIN MARCA", nombre, i, m); continue
            x0, y0, x1, y1 = [2*v for v in (r["x"]-3, r["y"]-3, r["x"]+r["width"]+3, r["y"]+r["height"]+3)]; x0 = max(3, x0); x1 = min(W-3, x1); y1 = min(H-3, y1)
            d.rounded_rectangle([x0, y0, x1, y1], 18, outline=(77, 171, 255), width=5)
            cx, cy = min(max(x1-4, 26), W-26), min(max(y0+4, 26), H-26)
            if pie: cx, cy = (x0+x1)/2, clip[1]*2 - 34
            d.ellipse([cx-24, cy-24, cx+24, cy+24], fill=(24, 119, 210), outline="white", width=4); d.text((cx, cy), str(i), font=fu, fill="white", anchor="mm")
        if clip: im = im.crop((0, clip[0]*2, W, min(H, clip[1]*2)))
        im = im.resize((585, round(im.height*585/W)), Image.LANCZOS); im.save(OUT+nombre+".jpg", quality=82, optimize=True)
        if TXT: open(TXT+nombre+".txt", "w").write(p.evaluate("(document.querySelector('#login.on')||document.querySelector('.sheet.on')||document.querySelector('#main')).innerText"))
        print("·", nombre); return s
    def y(s, px): s.p.evaluate(f"scrollTo(0,{px})"); s.p.wait_for_timeout(150); return s
PASOS = []
def paso(f): PASOS.append(f); return f
@paso
def ingreso(br):
    s = Sesion(br, ""); s.foto("01-ingreso", ["[data-act=gIn]","[data-act=mailForm]","[data-act=invIn]","#login [data-act=irDemo]"]); s.c("[data-act=mailForm]").c("[data-segl=up]").foto("02-crear-cuenta", ["[data-segl=up]","#lE","[data-act=mailUp]"])
@paso
def alta(br):
    s = Sesion(br, "u9", busco=False, alto=920); s.c("#main >> text=Ciudad Autónoma").c("#main >> text=GBA").foto("03-busco-en", ["#main .sec","[data-act=zTodas]","[data-act=zListo]"]); s.c("[data-act=zListo]", 900).foto("04-alta-estado", ["[data-est=disp]","[data-act=altaSig]"])
    s.c("[data-act=altaSig]"); s.p.fill("#bN", "Los Faroles"); s.c("[data-bg=Rock]", 200).c("[data-bg=Blues]", 200).foto("05-alta-basico", ["#bN","[data-bg=Rock]"], clip=(0, 640))
    s.p.fill("#bW", "5491100000000"); s.p.fill("#bI", "losfaroles"); s.p.fill("#bM", ""); s.p.check("#aPriv"); s.foto("05b-alta-contacto", ["#bW","#bI","#aPriv","[data-act=altaCrear]"], abajo=True)
@paso
def banda_(br):
    s = Sesion(br); s.foto("06-radar", ["[data-rdp]","[data-rdt=hoy]","#main [data-fecha]"]); s.foto("07-cabecera", ["#hd .logo","#hd [data-act=zonas]","#hd [data-act=viendo]","#hd [data-act=quien]"], clip=(0, 100), pie=True); s.foto("08-barra", clip=(755, 820)); s.ctx.close()
    s = Sesion(br, alto=1010); s.tab("banda").foto("10-mi-banda", ["[data-act=prAbrir]","[data-paso=estado]","[data-paso=basico]","[data-paso=links]","[data-paso=shows]","[data-paso=equipo]","[data-paso=fotos]","[data-act=asiNos]"]); s.ctx.close()
    s = Sesion(br); s.tab("banda")
    for k, n, m in (("estado","11-estado",["[data-est=disp]","#pD","#pM","[data-act=addPausa]"]),("links","13-musica",["[data-lktit]","[data-lkmv='0'][data-dir='1']","[data-lkrep]","#lU"]),("shows","14-lugares",["[data-shed='0']","#sZ","#sP","#sMin"]),("fotos","16-fotos",["[data-act=fotoVis]","[data-act=fotoPri]","[data-act=fotoElegir]"])):
        s.c(f"#main [data-paso={k}]", 700).foto(n, m); s.tab("banda")
    s.c("#main [data-paso=basico]", 700); s.a("Zona").foto("12-basico-zona"); s.tab("banda")
    s.c("#main [data-paso=equipo]", 700).foto("15-equipo", ["[data-apo='2']","#eR","[data-ez=CABA]"], abajo=True); s.tab("banda")
    s.c("[data-act=asiNos]", 900).foto("17-asi-nos-ven", clip=(0, 640)); s.foto("17b-no-se-ve", abajo=True); s.tab("banda").c("[data-act=prAbrir]", 900).foto("18-promocionar", ["[data-act=prRed]","[data-act=prFoto]","#prTa"]); s.foto("18b-promocionar", ["[data-act=prCopiar]","[data-act=prShare]"], abajo=True)
@paso
def fechas(br):
    s = Sesion(br); s.tab("fechas").foto("20-fechas", ["[data-segfl=fechas]","#main [data-act=irCal], #main .mias, #main [data-segfl=cal]","#main [data-paso=publicar]","[data-segf=mias]"]); s.y(480).foto("20b-lista"); s.y(0).c("[data-segfl=cal]", 700).foto("21-calendario"); s.c("[data-segfl=fechas]")
    s.c("#main [data-fecha=f2]", 700).foto("22-detalle", ["#main .sec","[data-act=postular]","#actin a"]); s.tab("fechas")
    s.c("#main [data-fecha=f1] >> nth=0", 700).foto("26-postulaciones", ["#main .sec >> text=Ver","[data-act=descartar], #main button:has-text('Descartar')","#main button:has-text('Sumar')","[data-act=cancelarF]","[data-act=editarF]"], abajo=True); s.tab("fechas")
    s.c("#main [data-paso=publicar]", 900).foto("23-publicar", ["#main label, #main .opt","#nF, #main input[type=date]","#nLoc"]); s.p.select_option("#nLoc", "l1"); s.p.wait_for_timeout(400); s.a("Hay en el lugar").foto("24-equipos"); s.foto("25-publicar-fin", ["#main textarea","[data-act=publicarF]"], abajo=True)
@paso
def difusion(br):
    s = Sesion(br); s.tab("fechas").c("#main [data-fecha=f3] >> nth=0", 700).foto("27-proximo", ["[data-pubf]","[data-act=compartirF]","[data-act=editarF]"]); s.c("[data-act=compartirF]", 1500).foto("28-whatsapp"); s.foto("28b-whatsapp", ["[data-act=copiarCF]","#sheet .btn:text-is('WhatsApp')"], abajo=True); s.c("#sheet [data-act=cerrar] >> nth=0")
    s.c("#main [data-pubf]", 2500).foto("29-instagram"); s.a("Bandas y fotos").foto("29c-bandas"); s.foto("29d-texto", ["#pubTxt","[data-act=pubShare]","[data-act=pubBajar]","[data-act=pubCopiar]"], abajo=True)
    s.y(300).c("#main button:text-is('Fotos')", 2500).y(0).foto("29b-fotos", clip=(0, 640))
@paso
def pasada(br):
    s = Sesion(br); s.tab("fechas").c("[data-segfl=cal]", 700).c("#main >> text=/^14$/", 600); s.c("#main [data-fecha=f7]", 700).foto("27b-pasada", ["[data-act=reactivarF]","[data-act=reusarF]"]); s.c("[data-act=reactivarF]", 700).foto("27c-reactivar")
@paso
def buscar(br):
    s = Sesion(br); s.tab("buscar").foto("30-buscar", ["#main button:has-text('Más filtros')","#main [data-det]"]); s.c("text=Más filtros", 600).foto("31-filtros"); s.p.evaluate("history.back()"); s.p.wait_for_timeout(500)
    s.tab("buscar").c("[data-det=u5]", 900).foto("33-ficha", ["#main .sec","#actin button","#actin a"]); s.tab("matches").foto("34-matches", clip=(0, 560)); s.tab("musicos").foto("35-musicos", clip=(0, 300))
@paso
def locales(br):
    s = Sesion(br); s.tab("fechas").c("[data-segfl=locales]", 800).foto("40-locales", ["[data-act=nuevoLocal]","#main [data-loc]"]); s.c("#main [data-loc=l1]", 800).foto("41-local", ["[data-act=editLocal]","[data-act=histLocal]","[data-act=exp]"]); s.a("BACKLINE").foto("41b-backline", clip=(0, 480))
    s.c("[data-act=exp]", 600).foto("42-experiencia", clip=(310, 820)); s.c("#sheet [data-act=cerrar] >> nth=0"); s.y(0).c("[data-act=editLocal]", 800).c("[data-act=verDir]", 1200).foto("43-editar-local")
@paso
def cuenta(br):
    s = Sesion(br); s.c("[data-act=quien]", 700).foto("50-cuenta"); s.c("[data-act=ajustes]", 700).foto("51-ajustes"); s.ctx.close()
    s = Sesion(br); s.c("[data-act=radarP] >> nth=0", 800).foto("52-personalizar"); s.ctx.close()
@paso
def invitado(br):
    s = Sesion(br, ""); s.c("[data-act=invIn]", 1500).c("#main >> text=Ciudad Autónoma").c("[data-act=zListo]", 1200).tab("fechas").foto("53-invitado")
@paso
def admin(br):
    s = Sesion(br, admin=True); s.c("[data-act=quien]", 700).foto("60-cuenta-admin", ["[data-act=irAdmin]"]); s.c("[data-act=irAdmin]", 1500).foto("61-admin", ["[data-act=borrarResA]","[data-act=descartarRep]","[data-act=editLocalA]","[data-act=ocultarL]"])
    s.a("Bandas ocultas").foto("61b-ocultas", clip=(0, 330)); s.a("Configuraciones").foto("61c-config"); s.a("Administradores").foto("61d-admins")
    for a, n in (("hojaCfgT","63-tickets"),("hojaCfgZ","64-zonas"),("hojaCfgE","65-equipos"),("hojaCfgSZ","66-subzonas")):
        s.c(f"[data-act={a}]", 900).foto(n); s.p.evaluate("history.back()"); s.p.wait_for_timeout(600)
    s.c("[data-act=hojaTpl] >> nth=0", 900).foto("67-plantilla"); s.p.evaluate("history.back()"); s.p.wait_for_timeout(600)
    s.c("[data-act=irReportes]", 900).foto("68-reportes", clip=(0, 640)); s.p.evaluate("history.back()"); s.p.wait_for_timeout(900)
    s.c("[data-act=irPlanillas]", 900).foto("69-planillas"); s.p.evaluate("history.back()"); s.p.wait_for_timeout(900)
    s.c("[data-act=irImportar]", 900).foto("62-importar", ["[data-act=csvModelo]","#main input[type=file]","[data-act=csvVer]"])
if __name__ == "__main__":
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--no-proxy-server", "--lang=es-AR"], env={**os.environ, "LANGUAGE":"es_AR", "LANG":"es_AR.UTF-8"})
        for f in PASOS:
            if FILTRO and not re.search(FILTRO, f.__name__): continue
            try: f(br)
            except Exception as e: print("FALLA", f.__name__, str(e)[:600])
    print("errores de página:", errs[:5])
