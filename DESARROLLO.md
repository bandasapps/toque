# DESARROLLO — TOQUE (BandaBuscaBanda)

> Se carga solo en cada chat (lo importa `CLAUDE.md`). Solo lo vigente. Historial: `CHANGELOG.md`. Detalle largo (pruebas paso a paso, decisiones completas, datos técnicos, dudas abiertas): `DESARROLLO-TECNICO.md`, por secciones (**no leerlo entero**).

---

## 1. Ficha rápida
| Campo | Valor |
|---|---|
| App | TOQUE — BandaBuscaBanda |
| Repo | bandasapps/toque (antes luchorcompartidos/toque; GitHub redirige el nombre viejo) |
| URL publicada | https://bandasapps.github.io/toque (anda también sin la barra final: GitHub redirige a `/toque/`) |
| Tipo | Web HTML (un solo `index.html`), **PWA instalable** desde la v0.1.5 (`manifest.webmanifest` + `sw.js`) |
| Estado | Prototipo completo en Firebase: ingreso (Google, email, Invitad@), Mi banda (con Promocionar Banda), Buscar, Músicos, Matches, Fechas (Calendario, Radar, Mis fechas, Compartir, publicaciones para Instagram), Mejores locales (backline, dirección validada, Partido / Localidad / Barrio normalizados), Administración (configuraciones, reportes, planillas, respaldos, plantillas), PWA instalable. Qué trajo cada versión: sección 7 y `DESARROLLO-TECNICO.md` → D |
| Última versión (Release) | v0.6.7 — 2026-12-14 (Patch) |
| Se conecta con | Firebase, proyecto propio `toque-e3b8d` (Authentication con Google, email y **Anónimo** para Invitad@ + Firestore en `southamerica-east1`) |
| Dispositivos viejos (Android 5/6) | No aplica (sin APK; la PWA usa el Chrome del dispositivo) |
| Guías del repo home que aplican | ESTANDAR-VERSIONES.md; GUIA-TECNICA.md: Entorno de Claude para probar, Firebase: reglas publicadas solas, Web instalable (PWA), Fechas "hoy" en JavaScript, Datos públicos de referencia |

## 2. Etapa actual
**v0.6.7 — Foto completa en la publicación (cerrada, falta la prueba del usuario)**
- Hecho: en Crear publicación (diseño **Fotos**), **Ajuste de las fotos**: **Completa (sin recorte)** (de fábrica: la foto entra entera y lo que sobra se rellena con la misma foto difuminada y oscurecida), **Auto** (rellena solo si recorta 12% o menos; si no, entera) y **Rellenar (recorta)** con botón **Encuadre** por foto (Centro → Arriba / izq. → Abajo / der.). Se recuerda en el dispositivo (`toque_pub.aj`). Por banda, **Otra del perfil**: miniaturas de sus fotos (de mi banda todas; de otra banda las Visibles y la Principal, nunca las Ocultas). En **Fotos** (Mi banda): guía de cómo sacar la foto para las publicaciones y aviso por foto si es chica (lado mayor < 800 px) o muy alargada. Sin cambios de reglas. Prueba automática: `pruebas/prueba-0.6.7.py` (14/14 OK); `prueba-fotos.py` 25/25 y `prueba-publicacion.py` 29/30 (el control que falla ya fallaba antes: espera el texto viejo del posteo).
- v0.6.6: en Tu música, "Reemplazar link" pasa a **Cambiar link**: el campo trae el link actual para editarlo y tiene una **✕** a la derecha que lo borra; botón **Cambiar**. Prueba automática: `pruebas/prueba-0.6.6.py` (7/7 OK).
- v0.6.5: cuadro **Texto** editable en la hoja de Promocionar (solo para esta vez; una edición por red; Vista previa al instante; "Volver al texto de la plantilla"). Pasos de prueba: `DESARROLLO-TECNICO.md` → A (v0.6.5).
- v0.6.4: variables {musica_1}…{musica_5} (link), {tema_1}…{tema_5} (título) y {musica} (todos, uno por renglón) en las 4 plantillas, con diccionario y ejemplos. Pasos de prueba: `DESARROLLO-TECNICO.md` → A (v0.6.4).
- v0.6.3: botón naranja **Promocionar Banda** arriba de todo al entrar a Mi banda (debajo de la barra de pasos); sigue en Así nos ven. Pasos de prueba: `DESARROLLO-TECNICO.md` → A (v0.6.3).
- v0.6.2: plantillas **Promocionar Banda (WhatsApp)** y **(Instagram)**, solo Administración (Configuraciones, o "✎ Plantilla de este texto (Admin)" en la hoja de Promocionar), con diccionario de variables, vista previa con una banda y Valores de fábrica (= texto de la v0.6.1). Reglas: reglasVer 43. Pasos de prueba: `DESARROLLO-TECNICO.md` → A (v0.6.2).
- Antes (v0.6.1 y anteriores): en `CHANGELOG.md` y pasos de prueba en `DESARROLLO-TECNICO.md` → A.

## 3. Pendientes (en orden: el primero es la próxima tarea)
- Probar la v0.6.7 — listo cuando: en una fecha → Crear publicación → diseño Fotos, con **Completa** la foto Principal se ve entera (sin cortar cabezas ni bordes); **Otra del perfil** deja elegir otra foto de la banda; con **Rellenar**, Encuadre mueve la parte que queda; en Mi banda → Fotos se ve la guía y el aviso en una foto muy alargada.
- Probar la v0.6.6 — listo cuando: en Mi banda → Tu música, Cambiar link muestra el link actual editable, la ✕ lo borra y Cambiar guarda el link nuevo (el título se vuelve a buscar solo).
- Probar la v0.6.5 — listo cuando: en Promocionar Banda se edita el texto, la Vista previa lo muestra y Copiar texto / PROMOCIONAR comparten lo editado; "Volver al texto de la plantilla" lo restaura.
- Probar la v0.6.4 — listo cuando: en Administración → Configuraciones, una plantilla con `{tema_1}: {musica_1}` muestra en la Vista previa el link de la banda (en Compartir / posteo, de la organizadora) y sin link el bloque [[ ]] desaparece.
- Probar la v0.6.3 — listo cuando: al entrar a Mi banda se ve arriba Promocionar Banda y abre la hoja con tu banda.
- Probar la v0.6.2 — listo cuando: la corrida de **Publicar reglas de Firestore** (reglasVer 43) está en verde; en Administración → Configuraciones se editan y guardan las plantillas de Promocionar Banda (WhatsApp / Instagram) y Promocionar Banda usa el texto nuevo; una banda común no ve el link de la plantilla. Si se quiere vista previa en vivo dentro de la hoja de Promocionar mientras se edita, queda como pedido aparte.
- Probar la v0.6.1 — listo cuando: en el perfil de la banda (Así nos ven, o cualquier ficha con Administración) se ve Promocionar Banda, muestra la Vista previa con las fotos elegidas y PROMOCIONAR abre Compartir con fotos y texto (WhatsApp) o fotos con el texto copiado (Instagram); el link de la banda se copia y se comparte. Si se quiere el collage (una sola imagen con las fotos), queda como pedido aparte.
- Probar la v0.6.0 — listo cuando: con TOQUE abierta (pestaña e instalada), al salir una Release nueva aparece el aviso (al volver a la app o a los 30 min); al abrirla después carga sola la última; sin conexión abre la copia guardada.
**v0.5.2 subida** (Partido / Localidad normalizados, Barrios de CABA, "Partido"). Retomar con *"Seguimos con TOQUE. Leé DESARROLLO.md del repo bandasapps/toque"* y el pedido nuevo.
0. Que la corrida de **Publicar reglas de Firestore** (reglasVer 42) esté en verde.
1. Probar la v0.5.2 (pasos en `DESARROLLO-TECNICO.md` → A) y, si hay locales viejos, correr **Administración → Planillas → Completar Partido y Localidad de los locales** (Revisar → Aplicar).
2. Pruebas pendientes de antes: v0.5.1, v0.5.0 y anteriores (lista en `DESARROLLO-TECNICO.md` → E, "Próximos pasos"; pasos de cada una en A).
3. Elegir el próximo pedido (sección 5). Al cerrar una etapa que agregue algo visible para las bandas: sumar una línea en `DIFUSION.md`.
4. La nómina se actualiza corriendo a mano el flujo **Localidades de la Prov. de Buenos Aires (Georef)** (Actions → Run workflow); sube el JSON con `[skip release]`.
- Dudas abiertas / bugs conocidos: `DESARROLLO-TECNICO.md` → F.1 (buscar solo el tema).

## 4. Decisiones vigentes (las últimas; todas en `DESARROLLO-TECNICO.md` → B)
- 2026-12-14 v0.6.7 (Release **Patch**, todo junto): foto sin recorte, opciones de ajuste, otra foto del perfil y guía al subir (pedido). Claude: Completa de fábrica con fondo difuminado (achicar y agrandar en canvas, anda en todos los navegadores); Auto con tope de 12% de recorte; Encuadre solo con Rellenar / Auto; de otras bandas no se ofrecen sus fotos Ocultas; la foto del dispositivo sigue igual. Link del chat en el mensaje de cierre: Claude no puede leer la dirección del chat en curso → pone el nombre sin link de relleno, y el chat siguiente busca el anterior y muestra su link.
- 2026-12-14 v0.6.6 (Release **Patch**): Cambiar link (pedido). Claude: rótulo "Link del tema N", botón Cambiar; si se confirma el mismo link no se toca el título.
- 2026-12-13 v0.6.5 (Release **Patch**): texto de Promocionar editable (pedido). Claude: solo para esta vez (no toca la plantilla), una edición por red, cuadro arriba de la Vista previa. (Detalle en `DESARROLLO-TECNICO.md` → B.)
- 2026-12-13 v0.6.4 (Release **Patch**): variables de los 5 links de música en todas las plantillas (pedido). Claude: {musica_N} / {tema_N} / {musica}; en Compartir y posteo = banda que organiza; fábrica sin cambios. (Detalle en `DESARROLLO-TECNICO.md` → B.)
- 2026-12-13 v0.6.3 (Release **Patch**): Promocionar Banda arriba al entrar a Mi banda (pedido del usuario). Claude: debajo de la barra de pasos, antes de avisos y pasos; también sigue en Así nos ven.
- 2026-12-13 v0.6.2 (Release **Patch**, opción B: más liviana): plantillas `pw` / `pi` en config/general.tpl, en el editor de plantillas existente; de fábrica = texto de la v0.6.1; en Instagram `*texto*` → negrita Unicode; {hashtags} fijo (géneros + #toque #toqueok). (Detalle en `DESARROLLO-TECNICO.md` → B.)
- 2026-12-13 v0.6.1 (Release **Patch**, opción 1: sin collage, fotos como archivos aparte): lo pedido. Claude: la propia banda lo ve en **Así nos ven**; link solo modo real y no Invitad@; texto con géneros, zona y Bio; Instagram con negrita Unicode + hashtags, comparte solo fotos y copia el texto; fotos Ocultas sin marcar. (Detalle en `DESARROLLO-TECNICO.md` → B.)
- 2026-12-12 v0.6.0 (Release **Minor**, opción A: cambios y verificación leyendo el código; la prueba la hace el usuario): `sw.js` pasa a la regla de la plantilla; también los íconos, logos y `datos/localidades-pba.json` van primero a la red (antes: copia guardada y actualización por detrás). Migración a `CLAUDE.md` (historial a `CHANGELOG.md`; dudas abiertas y datos técnicos por versión a `DESARROLLO-TECNICO.md` → F).
- 2026-12-07 v0.5.2 (Release **Patch**, opción A: todo en un chat): lo pedido. Además (de Claude, avisado): nómina guardada en el repo (no se consulta en vivo; la API Georef estaba caída y así anda sin conexión); localidades de Georef (base BAHRA) por partido; Localidad de la lista en zonas de la provincia y libre en las de otras provincias; tipo de Zona por nombre / nombre corto / descripción / alcance; Barrio de CABA estricto con Zona CABA (local y Barrios de Mi banda), en el resto libre con sugerencias; Partido y Localidad de la banda aparte de la "Localidad" del alcance de la Zona; local de CABA sin Partido ni Localidad; datos viejos no se reescriben (se leen bien y se guardan al editar); el catálogo de Administración queda como **Localidades / Partidos**. (Detalle en `DESARROLLO-TECNICO.md` → B.)
- 2026-12-05 v0.5.1 (Release **Patch**, opción A: todo junto): lo pedido. Claude: "Preferencias de Radar" = la hoja **Personalizar Radar** (sección Excluir bandas); casilla marcada por defecto y guardada con la cuenta; excluye si la banda **organiza o está en la grilla**, salvo fechas de tu banda; Por Bandas usa las mismas pestañas de tiempo (hasta 2 meses) y nunca se elige sola al abrir; "Volver a lo de mi banda" no borra las excluidas.
- 2026-12-05 v0.5.0 Radar: los dos accesos, semanas de lunes a domingo, Tu Localidad sin elegir = Busco en + aviso, R1 + R2 en una Minor (usuario). Claude: Tu Barrio sin elegir = sub-zonas de Mi banda; Tu Localidad coincide por Zona, Localidad / Municipio **o Barrio** del local; `loca` fuera de la copia de cada edición (como `dirV`); catálogo = **municipios** de Georef (partidos en Buenos Aires); no abre el Radar si falta aceptar la Política de privacidad; `hoy()` pasa al día local.
- 2026-11-30 Backend Firebase (plan Spark) con proyecto propio; una cuenta administra una banda; demo y modo real nunca se mezclan; ingreso con Google y email (con confirmación).
- 2026-11-30 Look & feel: Propuesta C (Figtree, negro cálido, naranja quemado); logo "3B2-B" con tres marcas permanentes en `marca/`.
- Las anteriores: resumen en `DESARROLLO-TECNICO.md` → E y completas en B.

## 5. Datos técnicos de esta app
- Por versión y por tema (funciones, colecciones, cómo se prueba): `DESARROLLO-TECNICO.md` → F.2 y C.
- **Retomar en un chat nuevo con el repo `bandasapps/toque`** (no luchorcompartidos/toque: con el nombre viejo Claude sube igual, pero no puede consultar Actions ni Releases). Las reglas se publican solas al subir `firestore.rules` (flujo **Publicar reglas de Firestore**, v0.1.9, con el secreto `FIREBASE_REGLAS_SA`); verificar la corrida en Actions. Si falla o falta el secreto: a mano en la consola, o Claude desde el navegador integrado. (resumen; detalle en `DESARROLLO-TECNICO.md` → C)
- Archivos: `index.html` (todo: estilos, datos de ejemplo, lógica), `manifest.webmanifest` + `sw.js` + `icons/` (PWA, v0.1.5), `firestore.rules` (se publican solas con `.github/workflows/publicar-reglas.yml`; a mano solo si falta el secreto), `marca/` (logos), `pruebas/` (Firebase simulado y script de prueba de Playwright), `DIFUSION.md` (texto para invitar a bandas). `datos/localidades-pba.json` (nómina de partidos y localidades de la Prov. de Buenos Aires, v0.5.2; la arma `.github/workflows/localidades-pba.yml`).
- Cómo se publica: push a main → GitHub Pages (rama main, raíz). Releases según `ESTANDAR-VERSIONES.md` del repo home (`[major]` / `[minor]` / `[patch]` / `[skip release]` en el commit). **Antes de subir con `[patch]` / `[minor]`, escribir la versión nueva en `<meta name="app-version">`** de `index.html`: si no, el Release falla (pasó en la v0.0.13).
- Versiones anteriores a la v0.5.0: resumen en `DESARROLLO-TECNICO.md` → E y completo en C.
