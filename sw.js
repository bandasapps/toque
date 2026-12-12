// Service worker genérico (estándar caja de apps): app instalable y apertura sin conexión.
// TOQUE (desde plantilla/sw.js del repo home, v0.6.0; antes: propio de la v0.1.5). No hace falta tocarlo en cada versión.
// Propio de TOQUE: solo atiende lo que está debajo de /toque/ (otras apps del mismo dominio no se tocan),
// página "Sin conexión" si nunca se guardó una copia, y fuentes de Google / Firebase primero de la caché.
//
// Se registra desde la app como sw.js?v=<app-version> (sale de <meta name="app-version">):
//   navigator.serviceWorker.register("sw.js?v=" + encodeURIComponent(APP_VERSION))
// Cada Release cambia esa URL: el service worker se reinstala solo, arma una copia nueva y borra la vieja.
//
// Regla para que "al abrir después de una actualización ya cargue la última":
//   todo lo propio de la app (página, .js, .css) va PRIMERO A LA RED, revalidando la caché HTTP
//   (cache: "no-cache"; GitHub Pages guarda 10 min y si no, podía llegar una página nueva con un .js viejo).
//   La copia guardada se usa solo sin conexión. Los datos (Firebase, APIs) quedan fuera del service worker.

const PREFIJO = "toque-";
const VERSION = PREFIJO + (new URL(self.location.href).searchParams.get("v") || "dev");
const BASE = new URL("./", self.location.href).href;      // .../toque/
const SHELL = [                             // lo necesario para abrir sin conexión
  "./",
  "manifest.webmanifest",
  "marca/toque-icono.svg", "marca/toque-icono-180.png",
  "icons/icon-192.png", "icons/icon-512.png", "icons/icon-maskable-192.png", "icons/icon-maskable-512.png",
];
// Hosts que maneja la propia app (no se interceptan)
const FUERA = ["googleapis.com", "firebaseio.com", "firebaseapp.com", "google.com", "api.github.com"];
// Bibliotecas externas con versión fija en la URL: primero caché (no cambian)
const CDN = ["fonts.googleapis.com", "fonts.gstatic.com", "www.gstatic.com", "cdn.jsdelivr.net", "cdnjs.cloudflare.com"];

const SIN_RED = `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#16130f"><title>TOQUE · sin conexión</title></head>
<body style="margin:0;min-height:100vh;display:grid;place-items:center;background:#16130f;color:#f4ece1;font:16px/1.5 system-ui,sans-serif;text-align:center;padding:24px">
<div><p style="font-size:22px;font-weight:600;margin:0 0 8px">toque</p><p style="color:#a69a8b;margin:0 0 18px">Sin conexión. TOQUE necesita internet para abrir la primera vez.</p>
<button onclick="location.reload()" style="border:0;border-radius:12px;padding:10px 18px;background:#f07a42;color:#16130f;font:600 15px system-ui">Reintentar</button></div></body></html>`;

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(VERSION)
      .then((cache) => Promise.all(SHELL.map((u) =>          // de a uno: si falta un archivo, no se cae la instalación
        fetch(new Request(new URL(u, BASE).href, { cache: "reload" }))
          .then((r) => r.ok && cache.put(u === "./" ? "index.html" : new URL(u, BASE).href, r)).catch(() => {}))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith(PREFIJO) && k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (CDN.includes(url.hostname) && (url.hostname !== "www.gstatic.com" || /^\/firebasejs\/\d/.test(url.pathname))) {
    event.respondWith(
      caches.open(VERSION).then(async (cache) => {
        const hit = await cache.match(req);
        if (hit) return hit;
        const res = await fetch(req);
        if (res.ok) cache.put(req, res.clone());
        return res;
      })
    );
    return;
  }

  if (FUERA.some((h) => url.hostname === h || url.hostname.endsWith("." + h))) return;
  if (url.origin !== self.location.origin) return;
  if (!url.href.startsWith(BASE) || url.pathname.endsWith("/sw.js")) return;   // otras apps del mismo dominio: no se tocan

  const esPagina = req.mode === "navigate";
  event.respondWith(
    fetch(esPagina ? new Request(req.url, { cache: "no-cache", credentials: "same-origin" }) : new Request(req, { cache: "no-cache" }))
      .then((res) => {
        if (res.ok) {
          const copia = res.clone();
          caches.open(VERSION).then((c) => c.put(esPagina ? "index.html" : req, copia));
        }
        return res;
      })
      .catch(() =>
        caches.open(VERSION).then(async (c) =>
          (await c.match(esPagina ? "index.html" : req, { ignoreSearch: true })) ||
          (esPagina ? new Response(SIN_RED, { headers: { "Content-Type": "text/html; charset=utf-8" } }) : null) ||
          new Response("", { status: 504 })
        )
      )
  );
});
