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
| Estado | Ingreso real, Mi banda, Buscar y Músicos (bandas que buscan) con datos reales en Firebase; Me interesa/Matches y Fechas siguen solo en la demo |
| Última versión (Release) | v0.0.6 — 2026-11-30 |
| Se conecta con | Firebase, proyecto propio `toque-e3b8d` (Authentication + Firestore en `southamerica-east1`) |
| Dispositivos viejos (Android 5/6) | No aplica (sin APK) |

## 2. Etapa actual
**Etapa 2.2a — Buscar y Músicos con bandas reales (cerrada en v0.0.6; falta la prueba del usuario)** · Próxima: **Etapa 2.2b** (ver Próximos pasos)
- Hecho:
  - **Buscar** lee las bandas de las otras cuentas (`bandas`, hasta 500) con el mismo puntaje, filtros y detalle de la demo. Se traen al abrir Buscar o Músicos (se reusan 2 min; después de guardar Mi banda se vuelven a traer) y con *Actualizar* al pie. Estados "Buscando bandas…", error con *Reintentar* y "Todavía no hay otras bandas en TOQUE".
  - **Equipo que aportan**: documento público aparte `aportes/{uid}` (solo los músicos con "aporta", sin los privados) que las **reglas** dejan leer únicamente si la banda que busca toca en alguna de las zonas donde lo comparten. La app solo lo pide en ese caso; si no, queda el 🔒 con las zonas.
  - Al guardar, `bandas/{uid}` lleva además `zonas` (zona principal + zonas de "Dónde tocan") y `equipoZonas` (vacío si nadie aporta). Las bandas creadas antes de la v0.0.6 se completan solas al entrar.
  - **Músicos → Bandas que buscan**: bandas reales en estado "Buscando músico". *Músicos libres*: "llegan más adelante".
  - En modo real, el detalle de una banda **no** muestra "Me interesa" (llega en la 2.2b); Matches y Fechas siguen con "llega en la próxima versión".
- **Para probar (usuario)** — el paso 1 es obligatorio: con las reglas viejas, la v0.0.6 **no puede guardar** (campos y colección nuevos):
  1. Pegar el `firestore.rules` nuevo en la consola: Firestore Database → Reglas → **Publicar** (reemplaza también el paso pendiente de la 2.1).
  2. En https://luchorcompartidos.github.io/toque/ entrar con la cuenta 1, abrir Mi banda (se completan `zonas` y `aportes`) y cargar equipo con "aporta" en alguna zona.
  3. Entrar con una **segunda cuenta** (otro Google o email confirmado), crear otra banda en la misma zona: en Buscar tiene que aparecer la primera, con su equipo. Cambiarle la zona (sin esa zona en "Dónde tocan"), tocar *Actualizar*: el equipo pasa al 🔒.
  4. Poner la segunda en "Buscando músico" y verla desde la primera en Músicos.
- Pendientes de prueba de antes (v0.0.3–v0.0.5): ingreso con Google y email, títulos automáticos de Tu música, tickets − / +, desplazamiento con la ventana baja, lista nueva de Equipo (ver Historial).

**Pasos en la consola de Firebase (hechos el 2026-11-30)**: proyecto `toque` (`toque-e3b8d`), app web "TOQUE web", Google + Correo/contraseña habilitados, `luchorcompartidos.github.io` en Dominios autorizados, Firestore en modo producción en `southamerica-east1`. Pendiente: publicar las reglas de la v0.0.6 (paso 1 de arriba).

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
1. **Etapa 2.2b** — "Me interesa" en la nube (colección aparte, p. ej. `intereses/{de}_{para}`: una banda no puede escribir en el documento de otra), Matches cuando es mutuo, quitarlo, badge de Matches y "Les interesa tu banda" / "Esperando respuesta"; con reglas. Solo entre bandas. Release Patch → v0.0.7. (~12–18%)
2. **Etapa 2.3** — Fechas, postulaciones, locales y reseñas reales (una reseña por banda y local). (~20–30%)
3. **Etapa 2.4** — Importación de bandas por planilla (CSV), link de invitación, textos de privacidad y limpieza final. (~8–15%)
4. Después: avisos fuera de la app (push/mail requieren Cloud Functions → plan Blaze) y moderación básica.

## 4. Decisiones tomadas
- 2026-11-30 Etapa 2.2 partida en **2.2a** (Buscar y Músicos reales, v0.0.6) y **2.2b** (Me interesa y Matches, v0.0.7), ambas Patch.
- 2026-11-30 Equipo de otra banda: se ve si la banda que busca toca en la zona (su **zona principal o las de "Dónde tocan"**, opción a). Se hace cumplir con reglas mirando el campo `zonas` de la banda que lee; las reglas no pueden recalcularlo desde "Dónde tocan", así que confían en lo que guarda la app.
- 2026-11-30 En lugar de un documento de equipo por zona, **un solo `aportes/{uid}`** con `equipoZonas`: las reglas comparan con `hasAny` contra las zonas de quien lee (mismo resultado, menos escrituras). `equipos/{uid}` queda privado (incluye los que no aportan).
- 2026-11-30 Matches **solo entre bandas** por ahora (músicos sueltos, más adelante).
- 2026-11-30 Backend Firebase (plan gratis Spark), **proyecto propio para TOQUE** (no se reutiliza el de ANote: usuarios externos y reglas distintas).
- 2026-11-30 Una cuenta administra una banda (el modelo queda listo para sumar integrantes después).
- 2026-11-30 Pasaje a app real por etapas 2.1 a 2.4; la 2.1 sale como Release Patch (v0.0.3). Arranque con una zona (ej. CABA) y 15–20 bandas conocidas.
- 2026-11-30 Ingreso con Google y con email; con email hay que **confirmar el correo** antes de entrar (las reglas piden `email_verified`).
- 2026-11-30 Demo y modo real **nunca se mezclan**: la demo no carga Firebase; el modo elegido se recuerda en el navegador (`toque_modo`).
- 2026-11-30 Documentos por cuenta: `bandas/{uid}` (datos de la banda) y `equipos/{uid}` (equipo aparte desde ya, para que en la 2.2 las bandas se puedan leer entre cuentas sin mostrar el equipo).
- 2026-11-30 v0.0.4 se partió en dos entregas para no encarecer la sesión: v0.0.4 (Tu música y Dónde tocan) y v0.0.5 (arreglo del desplazamiento y Equipo).
- 2026-11-30 v0.0.4: títulos de links automáticos y editables (opción a); tickets de a $100 entre $0 (Entrada libre) y $90.000; lista de Equipo nueva (amplificadores de guitarra y bajo, batería en dos partes, monitores, consola). Release Patch.
- 2026-11-30 v0.0.5: el equipo se guarda por **clave** (`ampGuitarra`, `ampBajo`, `bateria`, `platillos`, `monitores`, `consola`), no por texto, para que la lista pueda ser configurable después; PA viejo pasa a Consola. Release Patch.
- 2026-11-30 Links de música: se guarda el link completo (resuelve la mitad del pendiente; el reproductor embebido sigue abierto).
- 2026-11-30 Foco en bandas; músicos sueltos en pestaña aparte, ligada al estado "Buscando músico".
- 2026-11-30 Primero prototipo HTML con datos de ejemplo para validar antes de construir.
- 2026-11-30 Equipo visible solo si la zona buscada está entre las zonas donde la banda lo aporta **y** la banda que busca también toca ahí. En Firebase se hará cumplir con reglas de seguridad (no solo en pantalla).
- 2026-11-30 Locales como entidad propia (la reputación se acumula por lugar, no por fecha). Apto menores va por fecha.
- 2026-11-30 Logo elegido: "3B2-B" — palabra "toque" en Figtree con la "q" naranja como bombo (parche oscuro, punto crema), platillos con vibración, 5 reflectores (3 prendidos) cuyos haces rozan la "t" y la "e", piso de escenario con luz. Separación O–Q y Q–U igual a U–E. Tres marcas **permanentes** (carpeta `marca/`): `toque-logo-completo` (escenario), `toque-palabra` (palabra sola, aire arriba = aire bajo la línea de apoyo) y `toque-q` ("q" sola, con algo más de aire arriba).
- 2026-11-30 Se descartaron las propuestas A (oscura, todo en la tarjeta) y B (clara, misma estructura que C); quedó C.

## 5. Pendientes / dudas abiertas
- [ ] Pesos del puntaje (hoy: géneros 40, zona 25, disponibilidad 15, local 10, público 5, precio 5, equipo 10).
- [ ] ¿Los links de música se muestran con reproductor embebido? (desde v0.0.3 se guardan completos; desde v0.0.4 con título).
- [ ] ¿Matches también entre banda y músico suelto?
- [ ] Fechas: ¿la postulación avisa al organizador? ¿puede postularse un músico suelto?
- [ ] Reputación: ¿solo opinan bandas que tocaron ahí? ¿moderación?
- [ ] Carta: la vista previa depende de que el sitio la permita (los PDF van por el visor de Google Docs); si no, se abre en otra pestaña.
- [ ] Privacidad: texto con consentimiento al registrarse, borrar cuenta, reportar reseñas; revisar Ley 25.326 (protección de datos personales) antes de abrir al público.
- [ ] Contactos (WhatsApp, Instagram, mail) visibles solo para usuarios ingresados.
- [ ] Confirmar cuotas del plan Spark al crear el proyecto; avisos por ahora solo dentro de la app.
- [ ] **Módulo de reglas configurables** (próximas entregas): valores de tickets (paso, mínimo, tope) con mensajes de aviso, y lista de Equipo configurable, desde un módulo de Administrador → Configuraciones.
- [ ] Zonas: lista fija (CABA, GBA Norte/Oeste/Sur, La Plata, Interior) o por partido/localidad.

## 6. Datos técnicos clave
- Archivos principales: `index.html` (todo: estilos, datos de ejemplo, lógica) y `firestore.rules` (se pegan a mano en la consola). Claves localStorage: `toque_proto_v1` (datos de la demo) y `toque_modo` (`demo` o vacío). Fuente Figtree (Google Fonts).
- Firebase: SDK web **11.0.2** desde `www.gstatic.com/firebasejs/` con `import()` dinámico (sin compilación). `initializeAuth` con persistencia IndexedDB/localStorage y **sin** resolver de ventanas; `browserPopupRedirectResolver` solo en `signInWithPopup` (como Planillas/ANote). Firestore se carga recién con la sesión iniciada (`getFirestore`, caché en memoria). `firebaseConfig` en `FB_CONFIG` (no es secreta). `window.TOQUE_FB_BASE` permite cambiar la URL de los módulos (pruebas con simulacros).
- Modo real: `MODO` (`null` ingreso · `demo` · `real`); `S` = `{me: uid, bandas:[la propia], fechas:[], locales:[], musicos:[], alta}`; `save()` en modo real llama a `guardarNube()` (agrupa 0,7 s; `writeBatch` con `bandas/{uid}` en `merge` y `equipos/{uid}`; al crear, `creada` = `serverTimestamp()`); campos de la banda en `CAMPOS`. Alta: `V.alta` + `V.paso` (`estado` → `basico`), acciones `altaSig` / `altaAtras` / `altaCrear`. Acciones de ingreso en `LOGIN_ACTS`; pantallas de ingreso en `vLogin(estado)`.
- Reglas (v0.0.6): `bandas` se lee entre cuentas con email confirmado; `equipos/{uid}` solo el dueño; `aportes/{uid}` el dueño o quien tenga en su `bandas/{uid}.zonas` alguna de `equipoZonas` (`misZonas()` hace un `get` de la banda de quien lee); `zonasValidas()` (lista fija, ≤6), `zonas` incluye `zona`. Además, cada cuenta escribe solo lo suyo, validan campos permitidos, nombre (1–60), 1–16 géneros, zona y estado de la lista, al menos un contacto, tamaños de listas (links ≤5, shows/pausas ≤30, músicos ≤20), `actualizada == request.time` y `creada` fija.
- Modelo (banda): nombre, géneros, zona, wa/ig/mail, links[{url, titulo}] (≤5; los viejos en texto se convierten con `normLinks` al leer, en `asegurar()` y en `cargarBanda`), shows[{zona, local, pub, pmin, pmax, arr%}] (tickets múltiplos de 100, 0 = Entrada libre), musicos[{rol (clave de `EQUIPOS`), eq, pot, ap}], equipoZonas[], estado, pausas[{desde, hasta, mot}], buscaInstr, likes[].
- Modelo (local): nombre, zona, tipo, ig, carta, comida (comida/bebida/nc), acceso y bano (si/no/nc), res[{b, n 1–5, txt, f}].
- Modelo (fecha): tipo (busca/incompleta/cerrada), org, fecha, hora, zona, local, loc (id del local), lugar, menores{t: acomp/hasta/no/ne, h}, grilla[{id|nombre}], libres, generos, pub, ticket, arr, equipo[] (claves de `EQUIPOS`), nota, post[].
- Marca: carpeta `marca/` con `toque-logo-completo`, `toque-palabra` y `toque-q` (SVG con Figtree embebida + PNG con fondo transparente), versiones `-fondo-oscuro`, `toque-icono.svg` (favicon) y `toque-icono-180.png` (apple-touch-icon). En `index.html` el logo completo va inline en el ingreso (`.mk-full`) y la palabra en el encabezado (`MK_WORD`, `.mk-word`). Medidas: palabra centrada en x=190 (centro del reflector del medio); separación entre letras con métricas reales de Figtree SemiBold.
- Constantes v0.0.4: `LINKS_MAX` (5) y `TICKET` `{paso:100, min:0, max:90000}` (a futuro, desde Administración → Configuraciones); `redT()` redondea/topea, `fmtT()` y `rangoT()` muestran "Entrada libre". Títulos: `tituloLink(url)` (oEmbed) y `pedirTitulo(b, url)`; `buscandoTit` marca los que están en camino. Edición: `V.lkEdit` (link a reemplazar) y `V.shEdit` (fila de Dónde tocan); stepper con `data-stp` y `fijaT()`.
- v0.0.6 (2.2a): `OTRAS` `{est: ""|cargando|ok|error, t, err}`; `cargarOtras(forzar)` (lo llama `render()` en Buscar/Músicos; `getDocs` de `bandas` + `getDoc` de `aportes` solo donde comparten zona; deja `S.bandas = [propia, ...otras]`); `bandaDe(id, d)` normaliza (campos `PUB`); `estadoOtras()`; acción `actualizar`. `subir()` escribe `bandas` (+`zonas`, `equipoZonas`), `equipos` y `aportes` en el mismo lote y pone `OTRAS.t = 0`. `S.migrar` completa bandas viejas al entrar.
- Constantes v0.0.5: `EQUIPOS` (clave → nombre, a futuro desde Administración → Configuraciones), `EQ_VIEJO` (claves de antes), `EQ_NOTA`; `eqN()` muestra el nombre, `eqClave()` traduce, `normEquipo(b)` (en `asegurar()` y en `cargarBanda`, después de leer `equipos/{uid}`) y `normEqFecha(f)`. `INSTR` queda solo para músicos y "¿Qué músico buscan?".
- Diseño: `.wrap` lleva `padding:0 18px`; cualquier padding vertical de un contenedor con `.wrap` hay que darlo con un selector más fuerte (ej. `main.wrap`).
- Pruebas sin acceso a `S`: el script está dentro de un bloque `{ }`, así que en Playwright se lee el estado de la demo desde `localStorage` (`toque_proto_v1`); oEmbed se simula con `page.route("**/oembed**")`.
- `asegurar()` completa datos viejos del localStorage (crea locales y fechas de ejemplo, asigna `loc` y `menores`).
- Cómo se publica: push a main → GitHub Pages (rama main, raíz).
- Cómo se prueba: Chrome headless + Playwright en el entorno de Claude (`/usr/bin/google-chrome`). Sin red, Figtree no carga en las capturas (usa la fuente del sistema). Sin red tampoco hay Firebase: el modo real se prueba con módulos simulados (`firebase-app/auth/firestore.js` mínimos, con una base en `window.__DB` que imita la regla de `aportes`) servidos con `page.route` (dominio inventado + `Access-Control-Allow-Origin: *`) y `TOQUE_FB_BASE` apuntando a ellos; el ingreso real lo prueba el usuario en la URL publicada.
- Releases: según `ESTANDAR-VERSIONES.md` del repo home (`[major]` / `[minor]` / `[patch]` / `[skip release]` en el commit). Flujos de `plantilla/` del repo home (la primera Release toma el número del HTML).

## 7. Historial (resumido)
- v0.0.6 2026-11-30 — Etapa 2.2a: Buscar y Músicos (bandas que buscan) con bandas reales; equipo público en `aportes/{uid}` protegido por zona en las reglas; `zonas` y `equipoZonas` en la banda.
- v0.0.5 2026-11-30 — Arreglo del desplazamiento (lo último quedaba bajo la barra) y lista nueva de Equipo (amplificadores, batería en dos partes, monitores, consola).
- v0.0.4 2026-11-30 — Tu música con títulos (automáticos y editables), reordenar y reemplazar; Dónde tocan editable con tickets de a $100 (Entrada libre a $90.000).
- v0.0.3 2026-11-30 — Etapa 2.1: ingreso real con Google y email (confirmación del correo), alta de la banda en Firestore, reglas, "Probar demo" separado y links de música completos.
- v0.0.2 2026-11-30 — Logo y marcas (ingreso, encabezado, favicon; carpeta `marca/`).
- v0.0.1 2026-11-30 — Prototipo navegable con datos de ejemplo (Propuesta C): fechas, locales con reputación, búsqueda, matches, músicos y Mi banda.
