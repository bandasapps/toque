/* TOQUE — service worker (v0.1.5, PWA instalable)
   - La versión llega en la URL de registro (sw.js?v=vX.Y.Z, tomada de <meta name="app-version">):
     cada Release cambia la URL, el navegador instala este archivo de nuevo y se borran las copias viejas.
     No hace falta tocar este archivo en cada versión.
   - La página (index.html): primero la red (siempre la última versión); sin conexión, la última copia guardada.
   - Íconos, manifest y logos: la copia guardada y se actualiza por detrás.
   - Fuentes de Google y módulos de Firebase (URL con versión fija): se guardan para abrir más rápido.
   - Los datos (Firestore, ingreso, GitHub) NO pasan por acá: siempre van a la red. */
const VER = new URL(self.location.href).searchParams.get("v") || "dev";
const CACHE = "toque-" + VER;
const BASE = new URL("./", self.location.href).href;          // .../toque/
const PAGINA = BASE;                                            // la página se guarda con esta clave (sin ?parámetros)
const PRECARGA = ["./", "manifest.webmanifest", "marca/toque-icono.svg", "marca/toque-icono-180.png",
                  "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-192.png", "icons/icon-maskable-512.png"];
const AFUERA_OK = [/^https:\/\/fonts\.googleapis\.com\//, /^https:\/\/fonts\.gstatic\.com\//, /^https:\/\/www\.gstatic\.com\/firebasejs\/\d/];

self.addEventListener("install", e => {
  e.waitUntil((async () => {
    const c = await caches.open(CACHE);
    // de a uno: si falta un archivo, no se cae toda la instalación
    await Promise.all(PRECARGA.map(async p => {
      try{ const r = await fetch(new Request(new URL(p, BASE).href, { cache: "reload" })); if(r.ok) await c.put(p==="./" ? PAGINA : new URL(p, BASE).href, r); }catch(err){}
    }));
    await self.skipWaiting();
  })());
});

self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    for(const k of await caches.keys()) if(k.startsWith("toque-") && k!==CACHE) await caches.delete(k);
    await self.clients.claim();
  })());
});

const SIN_RED = `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#16130f"><title>TOQUE · sin conexión</title></head>
<body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#16130f;color:#f4ece1;font:16px/1.5 system-ui,sans-serif;text-align:center;padding:24px">
<div><p style="font-size:22px;font-weight:600;margin:0 0 8px">toque</p><p style="color:#a69a8b;margin:0 0 18px">Sin conexión. TOQUE necesita internet para abrir la primera vez.</p>
<button onclick="location.reload()" style="border:0;border-radius:12px;padding:10px 18px;background:#f07a42;color:#16130f;font:600 15px system-ui">Reintentar</button></div></body></html>`;

async function pagina(req){
  const c = await caches.open(CACHE);
  try{
    // "no-cache": pregunta siempre al servidor (si no cambió, responde corto); así la app instalada no queda vieja
    const r = await fetch(req, { cache: "no-cache" });
    if(r.ok && r.type==="basic") c.put(PAGINA, r.clone());
    return r;
  }catch(err){
    const g = await c.match(PAGINA) || await caches.match(PAGINA);
    return g || new Response(SIN_RED, { headers: { "Content-Type": "text/html; charset=utf-8" } });
  }
}

async function guardadaYActualizar(req, e){
  const c = await caches.open(CACHE), g = await c.match(req);
  const red = fetch(req).then(r => { if(r && (r.ok || r.type==="opaque")) c.put(req, r.clone()); return r; }).catch(() => null);
  if(g){ e.waitUntil(red); return g; }
  return (await red) || Response.error();
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if(req.method!=="GET") return;
  const u = new URL(req.url);
  if(u.origin===self.location.origin){
    if(!u.href.startsWith(BASE)) return;                                         // otras apps del mismo dominio: no se tocan
    if(req.mode==="navigate" || u.href===BASE || u.href===BASE+"index.html") return e.respondWith(pagina(req));
    if(u.pathname.endsWith("/sw.js")) return;
    return e.respondWith(guardadaYActualizar(req, e));
  }
  if(AFUERA_OK.some(rx => rx.test(req.url))) return e.respondWith(guardadaYActualizar(req, e));
  // todo lo demás (Firestore, ingreso con Google, api.github.com, cartas de locales, etc.): directo a la red
});
