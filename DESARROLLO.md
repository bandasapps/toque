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
| Estado | Ingreso real, Mi banda, Buscar, Músicos (bandas que buscan), Me interesa/Matches, Fechas con postulaciones y Mejores locales (locales, reseñas e historial de cambios) con datos reales en Firebase; las fechas todavía no se vinculan a un local |
| Última versión (Release) | v0.0.9 — 2026-11-30 |
| Se conecta con | Firebase, proyecto propio `toque-e3b8d` (Authentication + Firestore en `southamerica-east1`) |
| Dispositivos viejos (Android 5/6) | No aplica (sin APK) |

## 2. Etapa actual
**Etapa 2.3b1 — Locales y reseñas en la nube (cerrada en v0.0.9; falta la prueba del usuario)** · Próxima: **Etapa 2.3b2** (ver Próximos pasos)
- Hecho:
  - **Mejores locales** en el modo real (Fechas → Mejores locales): ranking por promedio de estrellas, **＋ Sumar un local** (también en la demo; si ya hay uno con el mismo nombre en la zona, abre ese) y *Actualizar* al pie.
  - **Reseñas reales** (`resenas/{local}_{banda}`): una por banda y local, editable y con **Borrar** (también en la demo). Cualquier banda puede opinar.
  - **Editar datos** del local: cualquier banda (también en la demo). Cada cambio guarda en el mismo lote una **copia de cómo estaba** (`locales/{id}/versiones/{v}`); si otra banda lo cambió en el medio, avisa "tocá Actualizar".
  - **Historial de cambios** (solo real): quién cambió qué y cuándo (últimos 20). Un **administrador** ve **Restaurar como estaba antes** (pide confirmar; deja su propia copia).
  - Publicar una fecha en el modo real sigue con el lugar dentro de la fecha (elegir un local de la lista llega en la 2.3b2).
- **Para probar (usuario)** — los pasos 1 y 2 son obligatorios:
  1. Pegar el `firestore.rules` nuevo en la consola: Firestore Database → Reglas → **Publicar** (incluye las de la v0.0.6 a v0.0.8, si no se habían publicado).
  2. Hacerse administrador: Firestore Database → Datos → **＋ Iniciar colección** `admins` → ID del documento = tu UID (Authentication → Usuarios → columna "UID de usuario") → un campo cualquiera (ej. `nombre` = tu nombre) → Guardar.
  3. Con la cuenta 1: Fechas → Mejores locales → **＋ Sumar un local** (con carta en link) → **Contar mi experiencia** (4 ★).
  4. Con la cuenta 2: *Actualizar* → el local aparece con ★ 4,0 → **Editar datos** (cambiar el Instagram) → **Historial de cambios**.
  5. Con la cuenta administradora: Historial → **Restaurar como estaba antes** (dos toques). Probar también **Borrar** la experiencia.

**Etapa 2.3a — Fechas y postulaciones en la nube (cerrada en v0.0.8; falta la prueba del usuario)**
- Hecho:
  - **Publicar una fecha** real (`fechas/{id}`, id automático): las tres marcas, grilla (tu banda + hasta 6 invitadas por nombre), lugares libres, géneros, público, ticket, arreglo, equipo, apto menores y nota. El **lugar va dentro de la fecha** (`lugarD`: Instagram, carta, comida, acceso, baño); la carta solo se acepta con `http(s)://`.
  - **Lista de Fechas real** (solo las de hoy en adelante), filtros de siempre, *Actualizar* al pie. "Mejores locales" no aparece en el modo real (llega en la 2.3b); en la fecha, nota "La reputación de los locales llega en la próxima versión".
  - **Me postulo / retirarse** (`postulaciones/{fecha}_{banda}`): se marca al instante y vuelve atrás si la nube lo rechaza. Solo bandas.
  - **El organizador** ve "Se postularon (n)" con **Ver / Descartar / Sumar**. Sumar agrega la banda a la grilla y borra la postulación en el mismo lote; al llenarse pasa sola a **Próximo toque**. **Quitar publicación** borra la fecha y sus postulaciones.
  - **Número en la pestaña Fechas**: postulaciones esperando respuesta en mis fechas abiertas (también en la demo). Se calcula al entrar, en segundo plano.
  - Demo: suma el botón **Descartar** y el número en la pestaña; lo demás, igual.
- **Para probar (usuario)** — con las reglas publicadas (paso 1 de la 2.3b1):
  2. Con la cuenta 1: Fechas → **Publicar una fecha** "Se busca banda", con "＋ Cargar datos del lugar" (probar una carta con link) y 2 bandas faltantes.
  3. Con la cuenta 2 (mismo género y zona): la fecha aparece con "✓ Encaja con tu banda"; abrirla → **Me postulo**.
  4. Con la cuenta 1, recargar: número 1 en Fechas sin abrirla. Abrir la fecha → **Sumar**: el número desaparece y la cuenta 2 ve "✓ Estás en la grilla" (tras *Actualizar*).
  5. Probar también **Descartar**, retirarse desde la cuenta 2 y **Quitar publicación**.
- Pendientes de prueba de antes: v0.0.8 (pasos de arriba), v0.0.7 (Me interesa y Matches), v0.0.6 (Buscar y Músicos reales, equipo por zona — pasos en Historial) y v0.0.3–v0.0.5 (ingreso, Tu música, tickets, desplazamiento, Equipo).

**Pasos en la consola de Firebase (hechos el 2026-11-30)**: proyecto `toque` (`toque-e3b8d`), app web "TOQUE web", Google + Correo/contraseña habilitados, `luchorcompartidos.github.io` en Dominios autorizados, Firestore en modo producción en `southamerica-east1`. Pendiente: publicar las reglas de la v0.0.9 y crear `admins/{tu UID}` (pasos 1 y 2 de la 2.3b1).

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
1. **Etapa 2.3b2** — Al publicar una fecha, elegir un local de la lista o crearlo (la fecha guarda `loc`; desde la fecha, "Ver reputación" y "Próximas fechas acá" en el local), y pasar el `lugarD` de las fechas ya publicadas a locales (lo hace la app del organizador; si hay un local con el mismo nombre en la zona, lo usa). (~8–10%)
2. **Etapa 2.4** — Importación de bandas por planilla (CSV), link de invitación, textos de privacidad y limpieza final. (~8–15%)
3. Después: avisos fuera de la app (push/mail requieren Cloud Functions → plan Blaze) y moderación básica.

## 4. Decisiones tomadas
- 2026-11-30 v0.0.9 (2.3b1): la 2.3b se partió en **2.3b1** (locales, reseñas y ranking) y **2.3b2** (local al publicar y pasaje de fechas viejas). Reseñas: **cualquier banda** (opción a). Datos del local: **cualquier banda los edita, con copia de seguridad** de la versión anterior que un **administrador** puede restaurar (pedido del usuario). Administradores en `admins/{uid}`, creados a mano en la consola. El ranking se calcula en la app leyendo todas las reseñas (sin contadores en el local). Release Patch.
- 2026-11-30 v0.0.8 (2.3a): el **lugar va dentro de la fecha** (`lugarD`) hasta la 2.3b (opción a); **solo bandas** se postulan (opción a); aviso al organizador **dentro de la app**, con número en la pestaña Fechas (opción a; con plan Spark no hay avisos fuera de la app). Postulaciones en documentos aparte (`postulaciones/{fecha}_{banda}`), así quien se postula no escribe en la fecha de otro. El organizador puede **Descartar**; la banda descartada puede volver a postularse. Release Patch.
- 2026-11-30 v0.0.7: Me interesa en `intereses/{de}_{para}` (un documento por par; se lee con dos consultas, `de == yo` y `para == yo`); el número de Matches cuenta **solo los matches** (como en la demo); al entrar se traen las bandas en segundo plano para tenerlo. La banda que recibe el interés no lo puede borrar.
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
- [ ] ¿El número de Matches debería sumar también "Les interesa tu banda" (hoy cuenta solo matches)? ¿La banda que recibe un interés puede descartarlo?
- [ ] Pesos del puntaje (hoy: géneros 40, zona 25, disponibilidad 15, local 10, público 5, precio 5, equipo 10).
- [ ] ¿Los links de música se muestran con reproductor embebido? (desde v0.0.3 se guardan completos; desde v0.0.4 con título).
- [ ] ¿Matches también entre banda y músico suelto?
- [ ] Fechas: ¿postulación de músicos sueltos? (hoy solo bandas). ¿Avisar a la banda que la sumaron o la descartaron? (hoy lo ve al abrir la fecha).
- [ ] Fechas cerradas que todavía tienen postulaciones: quedan en "Se postularon" para descartarlas (no suman al número).
- [ ] Reputación: moderación (hoy un administrador solo puede borrar reseñas o locales desde la consola). Si crecen mucho, guardar promedio y cantidad en el local en lugar de leer todas las reseñas.
- [ ] Módulo de Administrador en la app (borrar reseñas/locales, sumar administradores); hoy solo "Restaurar" en el historial.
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
- v0.0.9 (2.3b1): `LOC` `{est, t, err}` y `cargarLocales(forzar)` (lo llama `render()` con `V.local` o en Fechas → Mejores locales): trae `locales` (≤500), `resenas` (≤3000) y `admins/{yo}` (→ `ADMIN`); arma `S.locales` con `localDe(id, d)` (usa `lugarDe`) y `res[]`. `hojaLocal(l|null)` (demo y real; `V.editL`) → `guardarLocal(t)`: crear con `setDoc` (`creador`, `por`, `ver: ""`, `creado`, `actualizada`); editar con lote = copia en `locales/{id}/versiones/{auto}` `{antes: datosL(l), por, cuando}` + `update` del local con `ver` = id de la copia. `guardarResena` / `borrarResena`. `hojaHist(l)` (últimas 20 por `cuando` desc; `VERS`) y `restaurarVer(l, vid, t)` (solo `ADMIN`; mismo lote que editar). `LOCING` evita dobles envíos. `CAMPOS_L` = campos del local. En el modo real el selector de Publicar no ofrece locales de la lista (2.3b2).
- Reglas (v0.0.9): `tieneBanda()`, `datosLocal(d)` (mapa con los 8 campos) y `localValido(d)` (campos exactos, nombre 1–80, zona/tipo/comida/acceso/baño de las listas, carta vacía o `http(s)://`, `por` = quien escribe, `actualizada == request.time`). `locales/{lid}` — leer: ingresado; crear: `creador` = él, `ver == ''`, `creado == request.time`; actualizar: `creador`/`creado` fijos, `ver` nuevo y `getAfter(.../versiones/{ver}).data.antes == datosLocal(resource.data)`; borrar: nadie. `versiones/{vid}` — crear: solo `antes/por/cuando`, `antes == datosLocal(get(local))` y `getAfter(local).ver == vid`; no se cambian ni se borran. `resenas/{rid}` — crear/actualizar: `rid == loc + '_' + uid`, `n` entero 1–5, `txt` ≤500, `f` fecha, existe el local; borrar: `rid.split('_')[1] == uid`. `admins/{uid}` — leer: solo el dueño.
- v0.0.8 (2.3a): `FECH` `{est, t, err}` y `cargarFechas(forzar)` (lo llama `render()` en la pestaña Fechas y `alUsuario` en segundo plano): trae `fechas` con `fecha >= hoy()` (≤300) y `postulaciones` con dos consultas (`org == yo`, `banda == yo`) para armar `f.post` (organizador: quiénes; otras: `[yo]`). `fechaDe(id, d)` y `lugarDe(l)` normalizan (carta solo `http(s)://` con `urlOk`). `publicarFecha(t)` (demo y real; en real `setDoc` con `CAMPOS_F` + `creada`/`actualizada`), `postular(f)`, `sumarReal(f, id)` (lote: `update` de la fecha + `delete` de la postulación), `descartarReal`, `borrarReal` (lote con sus postulaciones). `POSTING` = fechas con cambios en camino (deshabilita botones; `cargarFechas` respeta lo local). `badgeF()` → `#bF`. `PRONTO` quedó vacío.
- Reglas (v0.0.8): `fechas/{fid}` — leer: ingresado; crear: existe su banda, `fechaValida` (campos permitidos/obligatorios, `org` = quien escribe, `grilla[0] == {id: uid}`, ≤14, `libres` 0–6 y `libres == 0` ⇔ `cerrada`, números enteros con topes, `lugarD` con 5 claves, `actualizada == request.time`) y `creada == request.time`; actualizar/borrar: solo `org` (`creada` fija). `postulaciones/{pid}` — leer: `banda` u `org`; crear: `banda` = quien escribe, `pid == fecha + '_' + uid`, solo `fecha/banda/org/creado`, existe su banda y `fechaAbierta` (la fecha es de `org` ≠ él, no `cerrada`, `libres > 0`); borrar: la banda (`pid.split('_')[1]`), el `org`, o si ya no existe (`resource == null`, para que no falle el lote al quitar una fecha). Las reglas no controlan qué banda se suma a la grilla: confían en la app.
- v0.0.7 (2.2b): `interes(id)` (marca/quita al instante, `setDoc`/`deleteDoc` en `intereses/{uid}_{id}`, vuelve atrás si falla; `LIKING` = cambios en camino, deshabilita el botón); `cargarOtras` además trae los intereses (`where` de/para) y arma `likes` (mi banda: a quién; otras: `[yo]` si me marcaron); `OTRAS.intErr` si fallan; `badgeM()` actualiza el número. `matches` ya no es pantalla "pronto" (`PRONTO` queda solo con `fechas`).
- Reglas (v0.0.7): `intereses/{iid}` — leer: `de` o `para` es quien lee; crear/actualizar: `de` = quien escribe, `para` ≠ él, `iid == uid + '_' + para`, solo `de/para/creado`, `creado == request.time`, existen `bandas/{uid}` y `bandas/{para}`; borrar: `iid.split('_')[0] == uid`.
- Reglas (v0.0.6): `bandas` se lee entre cuentas con email confirmado; `equipos/{uid}` solo el dueño; `aportes/{uid}` el dueño o quien tenga en su `bandas/{uid}.zonas` alguna de `equipoZonas` (`misZonas()` hace un `get` de la banda de quien lee); `zonasValidas()` (lista fija, ≤6), `zonas` incluye `zona`. Además, cada cuenta escribe solo lo suyo, validan campos permitidos, nombre (1–60), 1–16 géneros, zona y estado de la lista, al menos un contacto, tamaños de listas (links ≤5, shows/pausas ≤30, músicos ≤20), `actualizada == request.time` y `creada` fija.
- Modelo (banda): nombre, géneros, zona, wa/ig/mail, links[{url, titulo}] (≤5; los viejos en texto se convierten con `normLinks` al leer, en `asegurar()` y en `cargarBanda`), shows[{zona, local, pub, pmin, pmax, arr%}] (tickets múltiplos de 100, 0 = Entrada libre), musicos[{rol (clave de `EQUIPOS`), eq, pot, ap}], equipoZonas[], estado, pausas[{desde, hasta, mot}], buscaInstr, likes[].
- Modelo (local): nombre, zona, tipo, ig, carta, comida (comida/bebida/nc), acceso y bano (si/no/nc), res[{b, n 1–5, txt, f}] (en la nube: documentos de `resenas`); en la nube además creador, por (último que editó), ver (id de la última copia), creado, actualizada.
- Modelo (fecha): tipo (busca/incompleta/cerrada), org, fecha, hora, zona, local, loc (id del local; solo demo), lugar, lugarD{ig, carta, comida, acceso, bano} (solo real, v0.0.8), menores{t: acomp/hasta/no/ne, h}, grilla[{id|nombre}], libres, generos, pub, ticket, arr, equipo[] (claves de `EQUIPOS`), nota, post[] (en memoria: en la nube son documentos de `postulaciones`).
- Marca: carpeta `marca/` con `toque-logo-completo`, `toque-palabra` y `toque-q` (SVG con Figtree embebida + PNG con fondo transparente), versiones `-fondo-oscuro`, `toque-icono.svg` (favicon) y `toque-icono-180.png` (apple-touch-icon). En `index.html` el logo completo va inline en el ingreso (`.mk-full`) y la palabra en el encabezado (`MK_WORD`, `.mk-word`). Medidas: palabra centrada en x=190 (centro del reflector del medio); separación entre letras con métricas reales de Figtree SemiBold.
- Constantes v0.0.4: `LINKS_MAX` (5) y `TICKET` `{paso:100, min:0, max:90000}` (a futuro, desde Administración → Configuraciones); `redT()` redondea/topea, `fmtT()` y `rangoT()` muestran "Entrada libre". Títulos: `tituloLink(url)` (oEmbed) y `pedirTitulo(b, url)`; `buscandoTit` marca los que están en camino. Edición: `V.lkEdit` (link a reemplazar) y `V.shEdit` (fila de Dónde tocan); stepper con `data-stp` y `fijaT()`.
- v0.0.6 (2.2a): `OTRAS` `{est: ""|cargando|ok|error, t, err}`; `cargarOtras(forzar)` (lo llama `render()` en Buscar/Músicos; `getDocs` de `bandas` + `getDoc` de `aportes` solo donde comparten zona; deja `S.bandas = [propia, ...otras]`); `bandaDe(id, d)` normaliza (campos `PUB`); `estadoOtras()`; acción `actualizar`. `subir()` escribe `bandas` (+`zonas`, `equipoZonas`), `equipos` y `aportes` en el mismo lote y pone `OTRAS.t = 0`. `S.migrar` completa bandas viejas al entrar.
- Constantes v0.0.5: `EQUIPOS` (clave → nombre, a futuro desde Administración → Configuraciones), `EQ_VIEJO` (claves de antes), `EQ_NOTA`; `eqN()` muestra el nombre, `eqClave()` traduce, `normEquipo(b)` (en `asegurar()` y en `cargarBanda`, después de leer `equipos/{uid}`) y `normEqFecha(f)`. `INSTR` queda solo para músicos y "¿Qué músico buscan?".
- Diseño: `.wrap` lleva `padding:0 18px`; cualquier padding vertical de un contenedor con `.wrap` hay que darlo con un selector más fuerte (ej. `main.wrap`).
- Pruebas sin acceso a `S`: el script está dentro de un bloque `{ }`, así que en Playwright se lee el estado de la demo desde `localStorage` (`toque_proto_v1`); oEmbed se simula con `page.route("**/oembed**")`.
- `asegurar()` completa datos viejos del localStorage (crea locales y fechas de ejemplo, asigna `loc` y `menores`).
- Cómo se publica: push a main → GitHub Pages (rama main, raíz).
- Cómo se prueba: Chrome headless + Playwright en el entorno de Claude (`/usr/bin/google-chrome`). Sin red, Figtree no carga en las capturas (usa la fuente del sistema). Sin red tampoco hay Firebase: el modo real se prueba con módulos simulados (`firebase-app/auth/firestore.js` mínimos, con la base en `localStorage.__DB` —compartida entre pestañas para probar dos cuentas a la vez, `window.__UID` por pestaña— que imita las reglas de `aportes`, `intereses`, `fechas` y `postulaciones` —la de la v0.0.9 imita solo `locales`, `versiones` y `resenas` y deja lo demás abierto; soporta subcolecciones, `orderBy` y lotes con `getAfter`—; desde la v0.0.8 la copia de trabajo está en `/tmp/pt/mock/` del entorno de Claude y se rehace en cada chat) servidos con `page.route` (dominio inventado + `Access-Control-Allow-Origin: *`) y `TOQUE_FB_BASE` apuntando a ellos; el ingreso real lo prueba el usuario en la URL publicada.
- Releases: según `ESTANDAR-VERSIONES.md` del repo home (`[major]` / `[minor]` / `[patch]` / `[skip release]` en el commit). Flujos de `plantilla/` del repo home (la primera Release toma el número del HTML).

## 7. Historial (resumido)
- v0.0.9 2026-11-30 — Etapa 2.3b1: Mejores locales real (ranking, sumar local, reseñas `resenas/{local}_{banda}`), edición de locales por cualquier banda con copias en `locales/{id}/versiones`, historial y Restaurar para administradores (`admins/{uid}`); reglas nuevas.
- v0.0.8 2026-11-30 — Etapa 2.3a: Fechas reales (`fechas/{id}`, lugar dentro de la fecha), Me postulo/retirarse (`postulaciones/{fecha}_{banda}`), Sumar/Descartar del organizador, número en la pestaña Fechas; reglas nuevas.
- v0.0.7 2026-11-30 — Etapa 2.2b: Me interesa en la nube (`intereses/{de}_{para}`), Matches reales (matches, Les interesa tu banda, Esperando respuesta), quitarlo, número en la pestaña; reglas nuevas.
- v0.0.6 2026-11-30 — Etapa 2.2a: Buscar y Músicos (bandas que buscan) con bandas reales; equipo público en `aportes/{uid}` protegido por zona en las reglas; `zonas` y `equipoZonas` en la banda. Prueba pendiente: con la cuenta 1 cargar equipo con "aporta"; con la cuenta 2 (misma zona) verlo en Buscar; cambiarle la zona + *Actualizar* → 🔒; cuenta 2 en "Buscando músico" → aparece en Músicos de la 1.
- v0.0.5 2026-11-30 — Arreglo del desplazamiento (lo último quedaba bajo la barra) y lista nueva de Equipo (amplificadores, batería en dos partes, monitores, consola).
- v0.0.4 2026-11-30 — Tu música con títulos (automáticos y editables), reordenar y reemplazar; Dónde tocan editable con tickets de a $100 (Entrada libre a $90.000).
- v0.0.3 2026-11-30 — Etapa 2.1: ingreso real con Google y email (confirmación del correo), alta de la banda en Firestore, reglas, "Probar demo" separado y links de música completos.
- v0.0.2 2026-11-30 — Logo y marcas (ingreso, encabezado, favicon; carpeta `marca/`).
- v0.0.1 2026-11-30 — Prototipo navegable con datos de ejemplo (Propuesta C): fechas, locales con reputación, búsqueda, matches, músicos y Mi banda.
