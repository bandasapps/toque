# DESARROLLO — TOQUE (BandaBuscaBanda)

> Archivo para retomar el trabajo en un chat nuevo.
> Uso: *"Seguimos con TOQUE, etapa [X.Y]. Leé `DESARROLLO.md` del repo luchorcompartidos/toque."*
> Mantenerlo corto (idealmente menos de 1 página). Lo viejo va resumido en "Historial".
> **El detalle está en `DESARROLLO-TECNICO.md`** (desde la v0.0.10): pruebas paso a paso, decisiones completas, datos técnicos (funciones, reglas, modelo) e historial completo. **No leerlo entero**: buscar ahí solo el tema que se va a tocar. Al cerrar cada etapa, el detalle nuevo va a ese archivo y acá solo el resumen.

---

## 1. Ficha rápida
| Campo | Valor |
|---|---|
| App | TOQUE — BandaBuscaBanda |
| Repo | luchorcompartidos/toque |
| URL publicada | https://luchorcompartidos.github.io/toque/ |
| Tipo | Web HTML (un solo `index.html`) |
| Estado | Etapa 2 completa (todo real en Firebase: ingreso, Mi banda, Buscar, Músicos, Matches, Fechas, Mejores locales, importación por CSV, invitaciones, privacidad). Etapa 3.1: Administración y Reportar reseñas. Etapa 3.2: Configuraciones (tickets y Equipo). Etapa 4.1a: zonas nuevas y 1er filtro "Busco en". Etapa 4.1b: Equipo con textos más largos y Ocultar banda. Etapa 4.1c: Zonas administrables con alcance y Aviso a la banda oculta. v0.0.17: botón Atrás de Android. v0.0.18: Editar una fecha y Locales en Administración. v0.0.19: Géneros que busca en sus fechas. v0.1.0: Mis fechas, Calendario y Cancelar la fecha. v0.1.1: Etapa 5.1a, Fotos de la banda. v0.1.2: Etapa 5.1b, Crear publicación para Instagram |
| Última versión (Release) | v0.1.2 — 2026-12-01 |
| Se conecta con | Firebase, proyecto propio `toque-e3b8d` (Authentication + Firestore en `southamerica-east1`) |
| Dispositivos viejos (Android 5/6) | No aplica (sin APK) |

## 2. Etapa actual
**Etapa 5.1b — Crear publicación para Instagram, v0.1.2 (cerrada; falta la prueba del usuario)** · Próxima: a definir (ver sección 3)
- Hecho: en fechas **vigentes** de **Próximo toque** o **Grilla incompleta**, las bandas de la grilla tienen **Crear publicación** (en la fecha y en el día del **Calendario**). Vista previa con **5 formatos** (Historia/Reel 9:16, Feed 4:5, Perfil 3:4, Cuadrado 1:1, Horizontal 1.91:1) y **3 diseños** (Afiche, Fotos, Minimal) con la marca TOQUE; fotos por banda: **Principal**, **del dispositivo** (no se sube) o sin foto; **texto del posteo** editable (@ de las bandas, hashtags); **Compartir** (menú del celular, copia el texto), **Descargar** (JPG) y **Copiar texto**. Formato y diseño se recuerdan en el dispositivo. Sin cambios de reglas.
- **Para probar (usuario)**: no hace falta publicar reglas; pasos 1 a 6 en `DESARROLLO-TECNICO.md` → A (v0.1.2).
- v0.1.1 (5.1a Fotos): Mi banda → **Fotos** (opcional, fuera del progreso): hasta **4 fotos**, se achican en el navegador (1080 px, ~200 KB) y se guardan en **Firestore** (sin plan Blaze), una por documento en `bandas/{uid}/fotos/{f1..f4}`. **★ Principal para publicaciones** (la primera queda sola; si se borra, pasa a la primera) en `fotoP` de la banda. La **ficha de la banda** muestra arriba su Principal. Demo: en el navegador. Reglas: fotos + `fotoP`, `reglasVer` 21.
  Para probar: 1) pegar el `firestore.rules` de la v0.1.1 en la consola y **Publicar** (sin esto, Fotos no anda); 2) pasos 2 a 5 en `DESARROLLO-TECNICO.md` → A (v0.1.1).
- v0.1.0 (Mis fechas, Calendario y Cancelar la fecha): el ícono de **Fechas** muestra cuántas fechas vigentes tiene la banda (organiza o está en la grilla; vigente = no cancelada y sin pasar día y hora); amarillo si hay postulaciones por responder. Arriba de la lista, caja **"Tenés N fechas por delante"** (En construcción / Confirmada, cuánto falta) y pastilla **★ Mis fechas (N)**. Nuevo botón **Calendario** (Fechas · Calendario · Mejores locales): gris = cerrada o no encaja, verde = podés postularte, naranja punteado = te postulaste, naranja con borde = en construcción, naranja lleno con brillo = confirmada, apagadas las pasadas y canceladas. Quien organiza puede **Cancelar la fecha** (queda publicada como Cancelada; Quitar publicación la sigue borrando). Reglas: `cancelada` en fechas, `reglasVer` 20.
  Pasos 2 a 5 en `DESARROLLO-TECNICO.md` → A (v0.1.0).
- v0.0.19 (Géneros que busca): Mi banda → Lo básico → **Géneros que buscás en tus fechas**; vienen marcados al publicar y se editan en cada fecha; "Busca: …" en las tarjetas. Pasos en `DESARROLLO-TECNICO.md` → A (v0.0.19).
- v0.0.18 (Editar una fecha y Locales en Administración): en su fecha, quien organiza tiene **Editar** (mismo formulario que Publicar, precargado; las bandas sumadas desde TOQUE siguen en la grilla). Si cambia día, hora o lugar, las bandas anotadas (en la grilla o postuladas) ven **"Cambió"** en la lista hasta abrir la fecha, y en la fecha el aviso "La banda que organiza cambió …". Administración → **Locales**: todos (los ocultos primero), buscar, **＋ Agregar local**, **Editar**, **Ocultar / Volver a mostrar** y **Ver** (historial y Restaurar). Las bandas siguen pudiendo sumar y corregir locales. Reglas: `cambio` en fechas, `reglasVer` 18.
  Pasos 2 a 5 en `DESARROLLO-TECNICO.md` → A (v0.0.18).
- Pendientes de prueba de antes (pasos en `DESARROLLO-TECNICO.md` → A): v0.0.17 (Atrás), v0.0.16 (4.1c), v0.0.15 (4.1b), v0.0.14 (4.1a), v0.0.13 (3.2), v0.0.12 (3.1), v0.0.11 (ojo: Importar está en Administración), v0.0.10, v0.0.9 (crear `admins/{tu UID}` a mano: sigue haciendo falta para el primer administrador), v0.0.8, v0.0.7, v0.0.6 y v0.0.3–v0.0.5.

## 3. Próximos pasos
1. Probar v0.1.2 (Crear publicación; sin reglas nuevas). Publicar las reglas de la v0.1.1 y probar v0.1.1 (Fotos), v0.1.0, v0.0.19, v0.0.18, el botón Atrás (v0.0.17) y 4.1c, 4.1b y 4.1a.
2. Después, otros pendientes de la sección 5 (reproductor embebido, reportes de bandas y fechas) y avisos fuera de la app (push/mail requieren Cloud Functions → plan Blaze).

## 4. Decisiones tomadas (las últimas; todas en `DESARROLLO-TECNICO.md` → B)
- 2026-12-01 v0.1.2 (5.1b Crear publicación): completa en una etapa; solo fechas vigentes Próximo toque / Grilla incompleta y bandas de la grilla; también desde el día del Calendario; canvas en el navegador (JPG); diseños Afiche, Fotos y Minimal; fotos del dispositivo no se suben; Compartir copia el texto; sin publicar directo. Release Patch.
- 2026-12-01 v0.1.1 (5.1a Fotos): versión completa; fotos en Firestore sin Blaze (opción 1), tope 4 con ids fijos f1–f4; Principal en la banda (`fotoP`, pública); la primera subida queda Principal; las leen todas las cuentas ingresadas y las borra la banda o un administrador. Release Patch.
- 2026-12-01 Etapa 5.1 (pedido; hecho en 5.1a y 5.1b): todos los formatos, 3 diseños, marca TOQUE, fechas Próximo toque y Grilla incompleta, fotos a mano o la Principal de cada banda; el mecanismo y lo demás según la propuesta de Claude (imagen armada en la app con canvas; compartir con el menú del celular, sin publicar directo: eso pide la API de Meta y servidor).
- 2026-12-01 v0.1.0 (Mis fechas + Calendario): todo junto; compromiso = organiza o está en la grilla (postularse no cuenta), vigente por día y hora; el número de Fechas cuenta compromisos (las postulaciones por responder lo ponen amarillo); Calendario como tercer botón; color del día = estado más importante; se agregó **Cancelar la fecha** (`cancelada`, no se descancela) para tener "cancelada por el organizador"; se cargan las pasadas de 2 meses. Release Minor.
- 2026-11-30 v0.0.19 (Géneros que busca): versión completa; valor por defecto en la banda (`genBusco`, en Lo básico; vacío = los de la banda) y editable en cada fecha; cambiar géneros no marca "Cambió". Release Patch.
- 2026-11-30 v0.0.18 (Editar fecha + Locales): las dos juntas; editar = todos los datos, las bandas sumadas quedan; si cambia día/hora/lugar, las anotadas siguen igual y ven la marca "Cambió" (campo `cambio` `{c, t}`, se acumula; "visto" por dispositivo); Locales en Administración sin cambio de reglas (las bandas siguen pudiendo sumar y corregir). Release Patch.
- 2026-11-30 v0.0.17 (Atrás): una entrada propia en el historial frena la salida; se arma al tocar la página (Chrome saltea entradas agregadas sin tocar); pestañas: vuelve a la anterior visitada; filtros y menús se cierran sin preguntar; pregunta en formularios con cambios y al salir. Release Patch.
- 2026-11-30 v0.0.16 (4.1c): completa (Zonas + Aviso); alcance = localidades por zona (`al`), la banda elige una opcional (`localidad`); renombrar guarda el nombre anterior (`an`); una localidad no puede ser zona ni estar en dos; aviso a la banda oculta configurable (`ocAviso`, Sí por defecto; no es secreto a nivel API). Release Patch.
- 2026-11-30 v0.0.15 (4.1b): zonas administrables pasan a 4.1c; Equipo 120 / aclaración 600; bandas ocultas en `ocultas/{id}` aparte (solo administradores, también la propia); se ocultan en la app (como los locales: por la API se siguen leyendo); la oculta ve un aviso en Mi banda; sus fechas no se muestran. Release Patch.
- 2026-11-30 v0.0.14 (4.1a): pedido partido en 4.1a/4.1b; "Busco en" se recuerda hasta que se cambie (por cuenta, `usuarios/{uid}`); demo igual, en el navegador; al menos una zona y botón Todas; 1 zona = "Busco en: X", varias = "Zonas [n]"; GBA viejas → Buenos Aires; reglas sin lista fija de zonas; Matches sin filtro. Release Patch.
- 2026-11-30 v0.0.13 (3.2): Configuraciones en un solo documento `config/general` (solo administradores lo escriben; todos lo leen); Equipo con claves fijas (renombrar no rompe lo cargado); versión de reglas con `reglasVer/{n}` para avisar cuando las publicadas son viejas. Release Patch.
- 2026-11-30 v0.0.12 (3.1): completa; locales se **ocultan** (no se borran; las fechas siguen mostrando el lugar); reseñas reportadas **solo a la lista del administrador**, sin marca visible para los demás; administradores se suman eligiendo una banda y nadie se quita a sí mismo. Release Patch.
- 2026-11-30 v0.0.11 (2.4): importa solo un administrador; importadas visibles "sin reclamar" (sin Me interesa); link personal para reclamar (solo cuenta sin banda) + link general; clave del link aparte (`preClave`, solo administradores); privacidad obligatoria al crear la banda (`acepto` = `p1`). Release Patch.
- 2026-11-30 v0.0.10 (2.3b2): local de la lista o nuevo al publicar (si coincide nombre y zona, se usa el existente); la fecha guarda `loc` y ya no `lugarD`; las fechas viejas las pasa la app del organizador (el `lugarD` queda de respaldo; las pasadas no se pasan); el nombre del lugar se muestra desde el local. Release Patch.
- 2026-11-30 Backend Firebase (plan Spark) con proyecto propio; una cuenta administra una banda; demo y modo real nunca se mezclan; ingreso con Google y email (con confirmación).
- 2026-11-30 Look & feel: Propuesta C (Figtree, negro cálido, naranja quemado); logo "3B2-B" con tres marcas permanentes en `marca/`.

## 5. Pendientes / dudas abiertas
- [ ] ¿El número de Matches debería sumar también "Les interesa tu banda" (hoy cuenta solo matches)? ¿La banda que recibe un interés puede descartarlo?
- [ ] Pesos del puntaje (hoy: géneros 40, zona 25, disponibilidad 15, local 10, público 5, precio 5, equipo 10).
- [ ] ¿Los links de música se muestran con reproductor embebido? (desde v0.0.3 se guardan completos; desde v0.0.4 con título).
- [ ] ¿Matches también entre banda y músico suelto?
- [ ] Fechas: ¿postulación de músicos sueltos? (hoy solo bandas). ¿Avisar a la banda que la sumaron o la descartaron? (hoy lo ve al abrir la fecha).
- [ ] Fotos (v0.1.1): ¿botón para que un administrador borre fotos de otra banda? (las reglas ya lo permiten). ¿Mostrar todas las fotos en la ficha (hoy solo la Principal)? Cada foto leída son ~200 KB de la cuota diaria de Firestore: si crece, pensar en miniaturas.
- [ ] Publicación (v0.1.2): ¿guardar las fotos del dispositivo para reusarlas? ¿Más diseños o textos configurables por la administración? ¿También para "Se busca banda" (convocatoria)? Sin probar en un celular real: el menú de compartir y la fuente Figtree en la imagen los confirma el usuario.
- [ ] Calendario: ¿más de 2 meses hacia atrás? ¿Descancelar una fecha? ¿Avisar fuera de la app cuando se cancela? (hoy lo ve al entrar).
- [ ] Fechas cerradas que todavía tienen postulaciones: quedan en "Se postularon" para descartarlas (no suman al número).
- [ ] Reputación: si crecen mucho, guardar promedio y cantidad en el local en lugar de leer todas las reseñas.
- [ ] Reportes: ¿también de bandas, fechas o datos de locales? (hoy solo reseñas). Los locales ocultos se siguen pudiendo leer por la API (la app los esconde).
- [ ] Carta: la vista previa depende de que el sitio la permita (los PDF van por el visor de Google Docs); si no, se abre en otra pestaña.
- [ ] Privacidad (`PRIV_MAIL` ya completado por el usuario en la web): revisar el texto con alguien que sepa de la Ley 25.326 antes de abrir al público (incluye que los datos se guardan en Brasil).
- [ ] Invitación general: ¿hacer algo con `invito` (ej. sugerir Match con quien invitó)?
- [ ] Confirmar cuotas del plan Spark al crear el proyecto; avisos por ahora solo dentro de la app.
- [ ] Configuraciones: ¿algo más configurable (géneros, tipos de local, pesos del puntaje)? ¿Validar el tope de ticket también en las reglas de las fechas? (zonas: hechas en la 4.1c)
- [ ] Bandas ocultas: el aviso es configurable desde la v0.0.16 (Configuraciones → Aviso a la banda oculta). Por la API se siguen leyendo (como los locales ocultos). ¿Ocultar también sus reseñas en Mejores locales? (hoy se ven, con su nombre).
- [ ] Zonas: ¿Matches también debería respetar "Busco en"? (hoy se ven todos). ¿Bandas que quedaron en "Interior" o en una zona quitada: avisarles fuera de la app? ¿Localidad también en fechas y locales (hoy solo la banda)?

## 6. Datos técnicos clave (resumen; detalle en `DESARROLLO-TECNICO.md` → C)
- Archivos: `index.html` (todo: estilos, datos de ejemplo, lógica), `firestore.rules` (se pegan a mano en la consola), `marca/` (logos), `pruebas/` (Firebase simulado y script de prueba de Playwright).
- Firebase: SDK web 11.0.2 con `import()` dinámico; `window.TOQUE_FB_BASE` cambia la URL de los módulos (pruebas). Colecciones: `bandas` (con `acepto`, `invito`, `fotoP`; + `fotos` f1–f4, v0.1.1), `equipos`, `aportes`, `intereses`, `fechas` (con `loc`), `postulaciones`, `locales` (+ `versiones`), `resenas`, `admins` (se suman desde la app desde la v0.0.12; el primero, a mano), `pre` (precargadas), `preClave` (clave del link, solo admin), `reclamos`, `reportes` (de reseñas), `config` (`general`: Configuraciones) `reglasVer` (marca de versión de las reglas, sin documentos) y `usuarios` ("Busco en" de cada cuenta, v0.0.14) y `ocultas` (bandas ocultas por la administración, v0.0.15). `config/general` con `zonas` (`{z, d, al, an}`) y `ocAviso` (v0.0.16); bandas con `localidad` opcional (v0.0.16). Locales con `oculto`.
- Carga en segundo plano: `cargarOtras` (también `pre`), `cargarFechas`, `cargarLocales` (estados `OTRAS` / `FECH` / `LOC`); `migrarLugares()` pasa las fechas viejas a locales. Etapa 2.4: bloque propio en `index.html` (`tomarInv`, `vImportar`/`IMP`, `hojaPriv`, `borrarCuenta`, acciones en `ACTS24`). Etapa 3.1: bloque propio (`vAdmin`/`pintarAdmin`/`ADM`, `accRev`, reportes, `ocultarL`, `hojaPre`, acciones en `ACTS31`). Etapa 3.2: `TICKET`/`EQUIPOS`/`EQ_NOTA` salen de `aplicarConfig()` (fábrica en `TICKET0`/`EQUIPOS0`/`EQ_NOTA0`); bloque propio (`hojaCfgT`, `hojaCfgE`, `guardarCfg`, acciones en `ACTS32`). Etapa 4.1a: `ZONAS0`/`ZONAS`/`ZONA_D` (de `aplicarConfig`), `nz()`/`normZB()` (zonas viejas), `BUSCO` y bloque propio (`vZonas`, `buscoH`, `fijarBusco`, acciones en `ACTS41`). Etapa 4.1b: `EQ_MAX`/`EQ_NOTA_MAX`; `OCULTAS`/`orgVis` (se llenan en `cargarOtras`), `ocultarB`, `hojaOcB` (acciones en `ACTS31`). Etapa 4.1c: `ZONA_AL`/`ZALIAS`/`zk`/`nz` (alcance y nombres anteriores), `locB`/`zonaB`, `OC_AVISO`; bloque propio (`locH`, `hojaCfgZ`, `guardarCfgZ`, `hojaCfgO`, acciones en `ACTS41C`). Botón Atrás (v0.0.17): `ATRAS` (pila de pestañas, marcas de cambios), `armarAtras`, `atras`, `preguntar`/`cerrarPreg`, `salirApp` y `popstate`. v0.0.18: `formPublicar(ed)` y `publicarFecha` también editan (`V.paso = "editarF"`, `V.editF`); `cambio` (`cambioDe`, `cambioTxt`, `marcaCambio`, `vistoCambio`, `toque_cvisto`); `listaLocA`/`ADM_LQ` (Locales en Administración). v0.0.19: `genBuscoB`/`genFechas` (géneros que busca en sus fechas; `genBusco` en bandas, solo si hay alguno; chips `data-bgb`). v0.1.0: `vigente`/`compromisos`/`estadoC`/`cajaMias`/`vCalendario`/`calClick`/`cancelarF` (`CAL`, `segFL` = "cal"); fechas con `cancelada`; se cargan desde `addD(-62)`. v0.1.1 (5.1a): bloque Fotos antes de "Eventos" (`FOTOS`, `FOTO1`, `cargarFotos`, `comprimirFoto`, `subirFotos`, `borrarFoto`, `vFotos`/`pintarFotos`, `fotoUna`/`fotoH`, `ACTS51A`); subcolección `bandas/{uid}/fotos` y `fotoP` en bandas. v0.1.2 (5.1b): bloque Crear publicación antes de "Eventos" (`PUBL` —ojo, `PUB` es otra cosa—, `PUB_FMT`, `PUB_DIS`, `puedePub`, `abrirPub`/`vPub` con `V.paso = "pub"`, `dibujarPub` y los diseños `dAfiche`/`dFotos`/`dMinimal` armados con bloques y `columna`, `ACTS51B`). **Al cambiar las reglas: subir `REGLAS_VER` en `index.html` y el número de `reglasVer` en `firestore.rules`.**
- Cómo se prueba: Chrome headless + Playwright en el entorno de Claude con los módulos simulados de `pruebas/mock/` (copiar a `/tmp/pt/mock/`; ver `pruebas/prueba-publicacion.py`, `prueba-fotos.py`, `prueba-calendario.py`, `prueba-generos.py`, `prueba-editar.py`, `prueba-atras.py`, `prueba-4.1c.py`, `prueba-4.1b.py`, `prueba-4.1a.py`, `prueba-3.2.py`, `prueba-3.1.py`, `prueba-2.4.py` y `prueba-2.3b2.py`). Las reglas reales no se pueden probar en el entorno de Claude: se controlan al publicarlas y en la prueba del usuario. El ingreso real lo prueba el usuario en la URL publicada.
- Cómo se publica: push a main → GitHub Pages (rama main, raíz). Releases según `ESTANDAR-VERSIONES.md` del repo home (`[major]` / `[minor]` / `[patch]` / `[skip release]` en el commit). **Antes de subir con `[patch]` / `[minor]`, escribir la versión nueva en `<meta name="app-version">`** de `index.html`: si no, el Release falla (pasó en la v0.0.13).

## 7. Historial (resumido; completo en `DESARROLLO-TECNICO.md` → D)
- v0.1.2 2026-12-01 — Etapa 5.1b: Crear publicación para Instagram (5 formatos, 3 diseños, fotos, Compartir / Descargar / Copiar texto).
- v0.1.1 2026-12-01 — Etapa 5.1a: Fotos de la banda (hasta 4, en Firestore), foto Principal para publicaciones y foto en la ficha.
- v0.1.0 2026-12-01 — Mis fechas (número en Fechas, caja y "★ Mis fechas"), Calendario con colores por estado y Cancelar la fecha.
- v0.0.19 2026-11-30 — Géneros que busca la banda en sus fechas (por defecto en Mi banda, editables en cada fecha) y "Busca: …" en las tarjetas.
- v0.0.18 2026-11-30 — Editar una fecha (con aviso "Cambió" a las bandas anotadas) y Locales en Administración.
- v0.0.17 2026-11-30 — Botón Atrás de Android: vuelve a la pantalla anterior y pregunta antes de descartar o salir.
- v0.0.16 2026-11-30 — Etapa 4.1c: Zonas administrables con alcance, localidad de la banda y Aviso a la banda oculta configurable.
- v0.0.15 2026-11-30 — Etapa 4.1b: lista de Equipo con textos más largos; Ocultar banda y Ocultarme para administradores.
- v0.0.14 2026-11-30 — Etapa 4.1a: zonas nuevas, pantalla "¿Dónde buscás?" y "Busco en" / "Zonas [n]" en la cabecera, con filtro en toda la app.
- v0.0.13 2026-11-30 — Etapa 3.2: Configuraciones (tickets y Equipo), arreglo de Acepto de la privacidad y aviso de reglas desactualizadas.
- v0.0.12 2026-11-30 — Etapa 3.1: Administración en la app (reportadas, ocultar locales, administradores, editar precargadas) y Reportar reseñas.
- v0.0.11 2026-11-30 — Etapa 2.4: importación CSV con links para reclamar, invitaciones, privacidad, Borrar mi cuenta y arreglo de zonas en la nube.
- v0.0.10 2026-11-30 — Etapa 2.3b2: local de la lista al publicar, Ver reputación desde la fecha, Próximas fechas en el local y pasaje de fechas viejas a locales.
- v0.0.9 2026-11-30 — Etapa 2.3b1: Mejores locales real, reseñas, edición con copias e historial para administradores.
- v0.0.8 2026-11-30 — Etapa 2.3a: fechas y postulaciones reales.
- v0.0.6–v0.0.7 2026-11-30 — Etapa 2.2: Buscar, Músicos, Me interesa y Matches reales.
- v0.0.3–v0.0.5 2026-11-30 — Etapa 2.1: ingreso real y alta de la banda; Tu música, Dónde tocan y Equipo.
- v0.0.1–v0.0.2 2026-11-30 — Prototipo navegable (Propuesta C) y marcas.

---
*Al cerrar cada sesión: actualizar secciones 1, 2, 3 y 7 (y el detalle en `DESARROLLO-TECNICO.md`), y subir los archivos al repo.*
