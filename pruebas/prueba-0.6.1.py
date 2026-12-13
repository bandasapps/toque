# Prueba de v0.6.1 (Promocionar Banda y link de la banda) con Firebase simulado. Uso en el entorno de Claude:
#   mkdir -p /tmp/pt && cp -r pruebas/mock /tmp/pt/ && python3 -I pruebas/prueba-0.6.1.py  (index.html se lee de /home/claude/toque)
# Cubre: link de la banda (Copiar / Compartir) en la ficha; botón Promocionar solo para la propia banda (Así nos ven) o un
# Administrador; hoja con WhatsApp / Instagram, fotos (Principal primero, Oculta sin marcar), Vista previa y PROMOCIONAR
# (navigator.share con fotos y texto; en Instagram solo fotos y el texto copiado).
import io, json
from PIL import Image
from playwright.sync_api import sync_playwright
import base64, re
HTML = open("/home/claude/toque/index.html", encoding="utf-8").read()
MOCK = "/tmp/pt/mock/"
ZS = ["CABA","Buenos Aires","La Plata","Rosario","Funes"]
def banda(n, z="CABA", ig=""): return {"nombre":n, "generos":["Rock","Pop"], "zona":z, "zonas":[z], "wa":"5491100000000", "ig":ig, "mail":"", "links":[], "shows":[], "estado":"disp", "pausas":[], "buscaInstr":"", "acepto":"p1", "bio":"Banda de prueba.", "creada":{"__ts":1}, "actualizada":{"__ts":1}}
def foto(c):
    b = io.BytesIO(); Image.new("RGB", (60, 60), c).save(b, "JPEG"); return {"d":"data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(), "w":60, "h":60, "subida":{"__ts":1}}
B2 = banda("Los Otros", ig="losotros"); B2["fotoP"] = "f2"; B2["fotoOc"] = ["f3"]
DB = {"bandas/u1":banda("Los Uno"), "bandas/u2":B2, "bandas/u3":banda("Los Tres"), "admins/u1":{"nombre":"Lucho"},
      "bandas/u2/fotos/f1":foto((200,0,0)), "bandas/u2/fotos/f2":foto((0,200,0)), "bandas/u2/fotos/f3":foto((0,0,200))}
errs, res = [], []
def route(r):
    u = r.request.url
    if u.startswith("https://toque.test/"): return r.fulfill(body=HTML, content_type="text/html")
    if u.startswith("https://mock.test/"):
        return r.fulfill(body=open(MOCK+u.split("/")[-1]).read(), content_type="application/javascript", headers={"Access-Control-Allow-Origin":"*"})
    return r.abort()
def check(nombre, cond, extra=""):
    res.append(bool(cond)); print(("OK  " if cond else "MAL ") + nombre + (" · " + str(extra) if extra else ""))
SHARE = """navigator.share = d => { window.__SH = {text: d.text||'', url: d.url||'', n: (d.files||[]).length, names: (d.files||[]).map(f=>f.name)}; return Promise.resolve(); };
navigator.canShare = d => true; window.__CP = ''; try{ Object.defineProperty(navigator, 'clipboard', {value: {writeText: t => { window.__CP = t; return Promise.resolve(); }}}); }catch(e){}"""
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    def sesion(uid):
        ctx = br.new_context(viewport={"width":400,"height":860}); ctx.route("**/*", route)
        p = ctx.new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
        p.add_init_script(f"window.__UID='{uid}'; window.TOQUE_FB_BASE='https://mock.test/'; localStorage.setItem('toque_busco_{uid}', '{json.dumps(ZS)}');" + SHARE)
        p.goto("https://toque.test/"); p.evaluate("db => localStorage.setItem('__DB', JSON.stringify(db))", DB); p.reload(); p.wait_for_timeout(2000)
        return p
    def ficha(p, id):
        p.click("[data-tab=buscar]"); p.wait_for_timeout(1500)
        p.click(f"[data-det={id}]"); p.wait_for_timeout(1500)
    # --- banda común (u3) mirando otra banda
    p = sesion("u3"); ficha(p, "u2")
    check("la ficha muestra el link de la banda", p.is_visible("[data-act=prLkC]") and p.is_visible("[data-act=prLkS]"))
    check("una banda común no ve Promocionar en otra banda", not p.query_selector("[data-act=prAbrir]"))
    p.click("[data-act=prLkS]"); p.wait_for_timeout(300)
    sh = p.evaluate("window.__SH")
    check("Compartir el link abre Compartir con ?banda=u2", sh and sh["url"]=="https://bandasapps.github.io/toque/?banda=u2", sh)
    p.click("[data-act=prLkC]"); p.wait_for_timeout(300)
    check("Copiar el link", p.evaluate("window.__CP")=="https://bandasapps.github.io/toque/?banda=u2")
    # propia banda: Así nos ven
    p.evaluate("history.back()"); p.wait_for_timeout(500); p.click("[data-tab=banda]"); p.wait_for_timeout(800); p.click("[data-act=asiNos]"); p.wait_for_timeout(1000)
    check("la propia banda ve Promocionar en Así nos ven", p.is_visible("[data-act=prAbrir]"))
    p.click("[data-act=prAbrir]"); p.wait_for_timeout(1200)
    check("sin fotos: avisa que va solo el texto", "no tiene fotos" in p.inner_text("#prHoja"))
    p.context.close()
    # --- Administrador (u1) mirando u2
    p = sesion("u1"); ficha(p, "u2")
    btn = p.query_selector("[data-act=prAbrir]")
    bg = p.evaluate("getComputedStyle(document.querySelector('[data-act=prAbrir]')).backgroundColor"); rgb = [int(x) for x in re.findall(r"\d+", bg)[:3]]
    check("el Administrador ve Promocionar (naranja)", btn and rgb[0] > 180 and rgb[1] < 140 and rgb[2] < 110, bg)
    orden = p.evaluate("(()=>{ const a=[...document.querySelectorAll('#main .fotoH, #main [data-act=prAbrir], #main .prLk, #main .sec')].map(e=>e.className||e.dataset.act); return a.slice(0,4); })()")
    check("orden: foto Principal → Promocionar → link", orden[:3]==["fotoH","btn prmB","note prLk"], orden)
    p.click("[data-act=prAbrir]"); p.wait_for_timeout(1500)
    h = p.inner_text("#prHoja")
    check("la hoja tiene WhatsApp / Instagram, Fotos y Vista previa", all(x in h for x in ["WhatsApp","Instagram","Fotos","Vista previa","PROMOCIONAR"]))
    fs = p.evaluate("[...document.querySelectorAll('.prF')].map(b=>[b.dataset.id, b.classList.contains('on')])")
    check("3 fotos, la Principal primero y la Oculta sin marcar", fs==[["f2",True],["f1",True],["f3",False]], fs)
    pv = p.inner_html(".prPv")
    check("vista previa WhatsApp: encabezado en negrita, @ig con URL, leyenda y links", all(x in pv for x in ["<b>Presentación Banda</b>", "@losotros", 'href="https://www.instagram.com/losotros"', "Encontral@s en <b>toque</b>", "?banda=u2", ">https://bandasapps.github.io/toque/<"]), pv[:300])
    check("la vista previa muestra 2 fotos", p.evaluate("document.querySelectorAll('.prPv img').length")==2)
    p.click("[data-act=prFoto][data-id=f3]"); p.wait_for_timeout(300)
    check("tocar la Oculta la suma", p.evaluate("document.querySelectorAll('.prPv img').length")==3)
    p.click("[data-act=prShare]"); p.wait_for_timeout(600)
    sh = p.evaluate("window.__SH")
    check("PROMOCIONAR (WhatsApp) comparte 3 fotos + texto", sh and sh["n"]==3 and sh["text"].startswith("*Presentación Banda*") and "*toque*" in sh["text"] and sh["text"].strip().endswith("https://bandasapps.github.io/toque/"), sh)
    check("las fotos van con nombre de la banda", sh and sh["names"][0]=="toque-los-otros-1.jpg", sh and sh["names"])
    p.click("[data-act=prRed][data-r=ig]"); p.wait_for_timeout(300)
    pv = p.inner_text(".prPv")
    check("Instagram: negrita Unicode (sin asteriscos) y hashtags", "𝗣𝗿𝗲𝘀𝗲𝗻𝘁𝗮𝗰𝗶ó𝗻 𝗕𝗮𝗻𝗱𝗮" in pv and "𝘁𝗼𝗾𝘂𝗲" in pv and "*" not in pv and "#rock" in pv and "#toque" in pv, pv[:120])
    p.evaluate("window.__SH=null"); p.click("[data-act=prShare]"); p.wait_for_timeout(600)
    sh = p.evaluate("window.__SH")
    check("PROMOCIONAR (Instagram) comparte solo fotos y copia el texto", sh and sh["n"]==3 and sh["text"]=="" and "𝘁𝗼𝗾𝘂𝗲" in p.evaluate("window.__CP"), sh)
    p.context.close()
    br.close()
check("sin errores de JavaScript", not errs, errs[:3])
print(f"{sum(res)}/{len(res)} OK")
