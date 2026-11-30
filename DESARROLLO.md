# DESARROLLO — TOQUE (BandaBuscaBanda)

> Archivo para retomar el trabajo en un chat nuevo.
> Uso: *"Seguimos con TOQUE, etapa [X.Y]. Leé `DESARROLLO.md` del repo luchorcompartidos/toque."*
> Mantenerlo corto (idealmente menos de 1 página). Lo viejo va resumido en "Historial".
> Si crece mucho (más de ~30 KB), pasar el detalle a un `DESARROLLO-TECNICO.md` y dejar acá solo el resumen.

---

## 1. Ficha rápida
| Campo | Valor |
|---|---|
| App | TOQUE — BandaBuscaBanda |
| Repo | luchorcompartidos/toque |
| URL publicada | https://luchorcompartidos.github.io/toque/ |
| Tipo | Web HTML (un solo `index.html`) |
| Estado | Prototipo (datos de ejemplo en localStorage, sin backend) |
| Última versión (Release) | v0.0.2 — 2026-11-30 |
| Se conecta con | ninguno por ahora → Firebase (etapa 2) |
| Dispositivos viejos (Android 5/6) | No aplica (sin APK) |

## 2. Etapa actual
**Etapa 1.0 — Prototipo navegable (cerrada en v0.0.1)**
- Objetivo: validar la carga, la búsqueda con pre-match y las fechas publicadas antes de conectar Firebase.
- Hecho: 5 pestañas — **Fechas** (inicio), Buscar, Matches, Músicos, Mi banda.
  - Fechas: publicaciones "Se busca banda" / "Grilla incompleta" / "Próximo toque"; postulación, "Sumar" a la grilla y paso automático a Próximo toque al completarse; apto menores por fecha; compartir.
  - Locales: ficha propia (comida, acceso y baño para movilidad reducida, Instagram, carta con vista previa), reputación 1–5 ★ con comentarios y ranking "Mejores locales".
  - Buscar: lista sintética con % de afinidad → detalle de banda a lo largo ("Ver por qué"); filtros de a uno en hojas (Zona, Fecha, Género, Más filtros); equipo visible solo con zona coincidente.
  - Matches ("Me interesa" mutuo), Músicos (bandas que buscan + músicos libres), Mi banda (5 pasos con ✓, estado manual y programado por fechas).
  - Ingreso simulado (Google / email); círculo con la inicial para probar como otra banda.
- Marca (v0.0.2): logo completo en el ingreso, palabra en el encabezado e ícono "q" en la pestaña del navegador (ver sección 6).
- Look & feel elegido: **Propuesta C** — Figtree, logo "toque" en minúsculas, negro cálido con grano y resplandor naranja arriba, naranja quemado en botones (acento suave en filtros activos), ámbar en estrellas, texto crema, tarjetas con borde y sombra.

## 3. Próximos pasos
1. Revisar el prototipo publicado y ajustar campos, textos y pesos del puntaje.
2. Etapa 2: Firebase (Auth Google + email, Firestore: bandas, músicos, fechas, locales, reseñas) y reglas de seguridad (visibilidad del equipo, una reseña por banda y local).
3. Etapa 3: avisos (match, postulación a una fecha) y moderación básica.

## 4. Decisiones tomadas
- 2026-11-30 Backend Firebase (plan gratis), como ANote — base compartida multiusuario.
- 2026-11-30 Ingreso con Google y con email.
- 2026-11-30 Foco en bandas; músicos sueltos en pestaña aparte, ligada al estado "Buscando músico".
- 2026-11-30 Primero prototipo HTML con datos de ejemplo para validar antes de construir.
- 2026-11-30 Equipo visible solo si la zona buscada está entre las zonas donde la banda lo aporta **y** la banda que busca también toca ahí. En Firebase se hará cumplir con reglas de seguridad (no solo en pantalla).
- 2026-11-30 Locales como entidad propia (la reputación se acumula por lugar, no por fecha). Apto menores va por fecha.
- 2026-11-30 Logo elegido: "3B2-B" — palabra "toque" en Figtree con la "q" naranja como bombo (parche oscuro, punto crema), platillos con vibración, 5 reflectores (3 prendidos) cuyos haces rozan la "t" y la "e", piso de escenario con luz. Separación O–Q y Q–U igual a U–E. Tres marcas **permanentes** (carpeta `marca/`): `toque-logo-completo` (escenario), `toque-palabra` (palabra sola, aire arriba = aire bajo la línea de apoyo) y `toque-q` ("q" sola, con algo más de aire arriba).
- 2026-11-30 Se descartaron las propuestas A (oscura, todo en la tarjeta) y B (clara, misma estructura que C); quedó C.

## 5. Pendientes / dudas abiertas
- [ ] Pesos del puntaje (hoy: géneros 40, zona 25, disponibilidad 15, local 10, público 5, precio 5, equipo 10).
- [ ] ¿Los links de música se guardan completos y se muestran con reproductor embebido? (hoy solo se guarda el tipo).
- [ ] ¿Matches también entre banda y músico suelto?
- [ ] Fechas: ¿la postulación avisa al organizador? ¿puede postularse un músico suelto?
- [ ] Reputación: ¿solo opinan bandas que tocaron ahí? ¿moderación?
- [ ] Carta: la vista previa depende de que el sitio la permita (los PDF van por el visor de Google Docs); si no, se abre en otra pestaña.
- [ ] Zonas: lista fija (CABA, GBA Norte/Oeste/Sur, La Plata, Interior) o por partido/localidad.

## 6. Datos técnicos clave
- Archivos principales: `index.html` (todo: estilos, datos de ejemplo, lógica). Clave localStorage: `toque_proto_v1`. Fuente Figtree (Google Fonts).
- Modelo (banda): nombre, géneros, zona, wa/ig/mail, links (≤5), shows[{zona, local, pub, pmin, pmax, arr%}], musicos[{rol, eq, pot, ap}], equipoZonas[], estado, pausas[{desde, hasta, mot}], buscaInstr, likes[].
- Modelo (local): nombre, zona, tipo, ig, carta, comida (comida/bebida/nc), acceso y bano (si/no/nc), res[{b, n 1–5, txt, f}].
- Modelo (fecha): tipo (busca/incompleta/cerrada), org, fecha, hora, zona, local, loc (id del local), lugar, menores{t: acomp/hasta/no/ne, h}, grilla[{id|nombre}], libres, generos, pub, ticket, arr, equipo[], nota, post[].
- Marca: carpeta `marca/` con `toque-logo-completo`, `toque-palabra` y `toque-q` (SVG con Figtree embebida + PNG con fondo transparente), versiones `-fondo-oscuro`, `toque-icono.svg` (favicon) y `toque-icono-180.png` (apple-touch-icon). En `index.html` el logo completo va inline en el ingreso (`.mk-full`) y la palabra en el encabezado (`MK_WORD`, `.mk-word`). Medidas: palabra centrada en x=190 (centro del reflector del medio); separación entre letras con métricas reales de Figtree SemiBold.
- `asegurar()` completa datos viejos del localStorage (crea locales y fechas de ejemplo, asigna `loc` y `menores`).
- Cómo se publica: push a main → GitHub Pages (rama main, raíz).
- Cómo se prueba: Chrome headless + Playwright en el entorno de Claude (`/usr/bin/google-chrome`). Sin red, Figtree no carga en las capturas (usa la fuente del sistema).
- Releases: según `ESTANDAR-VERSIONES.md` del repo home (`[major]` / `[minor]` / `[patch]` / `[skip release]` en el commit). Flujos de `plantilla/` del repo home (la primera Release toma el número del HTML).

## 7. Historial (resumido)
- v0.0.2 2026-11-30 — Logo y marcas (ingreso, encabezado, favicon; carpeta `marca/`).
- v0.0.1 2026-11-30 — Prototipo navegable con datos de ejemplo (Propuesta C): fechas, locales con reputación, búsqueda, matches, músicos y Mi banda.
