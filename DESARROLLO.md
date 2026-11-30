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
| Estado | Etapa 2 completa (todo real en Firebase: ingreso, Mi banda, Buscar, Músicos, Matches, Fechas, Mejores locales, importación por CSV, invitaciones, privacidad). Etapa 3.1: Administración en la app y Reportar reseñas |
| Última versión (Release) | v0.0.12 — 2026-11-30 |
| Se conecta con | Firebase, proyecto propio `toque-e3b8d` (Authentication + Firestore en `southamerica-east1`) |
| Dispositivos viejos (Android 5/6) | No aplica (sin APK) |

## 2. Etapa actual
**Etapa 3.1 — Administración y reportes (cerrada en v0.0.12; falta la prueba del usuario)** · Próxima: **Etapa 3.2**
- Hecho: Tu cuenta → **Administración** (solo administradores): reseñas reportadas (Borrar reseña / Descartar reportes), locales ocultos (Volver a mostrar), sumar y quitar administradores (nunca a uno mismo) e Importar con **Editar** bandas precargadas. En el local: **Ocultar local** y **Borrar (administración)** en cada reseña. Cualquier banda: **Reportar** una reseña ajena (motivo + detalle); la marca no la ven los demás, solo quien reportó ("Ya la reportaste").
- **Para probar (usuario)**: 1) pegar el `firestore.rules` nuevo en la consola y **Publicar** (obligatorio; incluye las de la 2.4); 2) pasos 2 a 6 en `DESARROLLO-TECNICO.md` → A (3.1).
- Pendientes de prueba de antes (pasos en `DESARROLLO-TECNICO.md` → A): v0.0.11 (ojo: Importar ahora está en Administración), v0.0.10, v0.0.9 (crear `admins/{tu UID}` a mano: sigue haciendo falta para el primer administrador), v0.0.8, v0.0.7, v0.0.6 y v0.0.3–v0.0.5.

## 3. Próximos pasos
1. **Etapa 3.2** — Administración → **Configuraciones**: valores de tickets (paso, mínimo, tope) con mensajes de aviso y lista de Equipo configurables (hoy fijos en `TICKET` y `EQUIPOS`). (~15–20%)
2. Después: avisos fuera de la app (push/mail requieren Cloud Functions → plan Blaze).

## 4. Decisiones tomadas (las últimas; todas en `DESARROLLO-TECNICO.md` → B)
- 2026-11-30 v0.0.12 (3.1): completa; locales se **ocultan** (no se borran; las fechas siguen mostrando el lugar); reseñas reportadas **solo a la lista del administrador**, sin marca visible para los demás; administradores se suman eligiendo una banda y nadie se quita a sí mismo. Release Patch.
- 2026-11-30 v0.0.11 (2.4): importa solo un administrador; importadas visibles "sin reclamar" (sin Me interesa); link personal para reclamar (solo cuenta sin banda) + link general; clave del link aparte (`preClave`, solo administradores); privacidad obligatoria al crear la banda (`acepto` = `p1`). Release Patch.
- 2026-11-30 v0.0.10 (2.3b2): local de la lista o nuevo al publicar (si coincide nombre y zona, se usa el existente); la fecha guarda `loc` y ya no `lugarD`; las fechas viejas las pasa la app del organizador (el `lugarD` queda de respaldo; las pasadas no se pasan); el nombre del lugar se muestra desde el local. Release Patch.
- 2026-11-30 v0.0.8 (2.3a): solo bandas se postulan; aviso al organizador dentro de la app (número en Fechas); postulaciones en documentos aparte.
- 2026-11-30 Backend Firebase (plan Spark) con proyecto propio; una cuenta administra una banda; demo y modo real nunca se mezclan; ingreso con Google y email (con confirmación).
- 2026-11-30 Look & feel: Propuesta C (Figtree, negro cálido, naranja quemado); logo "3B2-B" con tres marcas permanentes en `marca/`.

## 5. Pendientes / dudas abiertas
- [ ] ¿El número de Matches debería sumar también "Les interesa tu banda" (hoy cuenta solo matches)? ¿La banda que recibe un interés puede descartarlo?
- [ ] Pesos del puntaje (hoy: géneros 40, zona 25, disponibilidad 15, local 10, público 5, precio 5, equipo 10).
- [ ] ¿Los links de música se muestran con reproductor embebido? (desde v0.0.3 se guardan completos; desde v0.0.4 con título).
- [ ] ¿Matches también entre banda y músico suelto?
- [ ] Fechas: ¿postulación de músicos sueltos? (hoy solo bandas). ¿Avisar a la banda que la sumaron o la descartaron? (hoy lo ve al abrir la fecha).
- [ ] Fechas cerradas que todavía tienen postulaciones: quedan en "Se postularon" para descartarlas (no suman al número).
- [ ] Reputación: si crecen mucho, guardar promedio y cantidad en el local en lugar de leer todas las reseñas.
- [ ] Reportes: ¿también de bandas, fechas o datos de locales? (hoy solo reseñas). Los locales ocultos se siguen pudiendo leer por la API (la app los esconde).
- [ ] Carta: la vista previa depende de que el sitio la permita (los PDF van por el visor de Google Docs); si no, se abre en otra pestaña.
- [ ] Privacidad (`PRIV_MAIL` ya completado por el usuario en la web): revisar el texto con alguien que sepa de la Ley 25.326 antes de abrir al público (incluye que los datos se guardan en Brasil).
- [ ] Invitación general: ¿hacer algo con `invito` (ej. sugerir Match con quien invitó)?
- [ ] Confirmar cuotas del plan Spark al crear el proyecto; avisos por ahora solo dentro de la app.
- [ ] **Módulo de reglas configurables** (Etapa 3.2): valores de tickets (paso, mínimo, tope) con mensajes de aviso, y lista de Equipo configurable, desde Administración → Configuraciones.
- [ ] Zonas: lista fija (CABA, GBA Norte/Oeste/Sur, La Plata, Interior) o por partido/localidad.

## 6. Datos técnicos clave (resumen; detalle en `DESARROLLO-TECNICO.md` → C)
- Archivos: `index.html` (todo: estilos, datos de ejemplo, lógica), `firestore.rules` (se pegan a mano en la consola), `marca/` (logos), `pruebas/` (Firebase simulado y script de prueba de Playwright).
- Firebase: SDK web 11.0.2 con `import()` dinámico; `window.TOQUE_FB_BASE` cambia la URL de los módulos (pruebas). Colecciones: `bandas` (con `acepto`, `invito`), `equipos`, `aportes`, `intereses`, `fechas` (con `loc`), `postulaciones`, `locales` (+ `versiones`), `resenas`, `admins` (se suman desde la app desde la v0.0.12; el primero, a mano), `pre` (precargadas), `preClave` (clave del link, solo admin), `reclamos`, `reportes` (de reseñas). Locales con `oculto`.
- Carga en segundo plano: `cargarOtras` (también `pre`), `cargarFechas`, `cargarLocales` (estados `OTRAS` / `FECH` / `LOC`); `migrarLugares()` pasa las fechas viejas a locales. Etapa 2.4: bloque propio en `index.html` (`tomarInv`, `vImportar`/`IMP`, `hojaPriv`, `borrarCuenta`, acciones en `ACTS24`). Etapa 3.1: bloque propio (`vAdmin`/`pintarAdmin`/`ADM`, `accRev`, reportes, `ocultarL`, `hojaPre`, acciones en `ACTS31`).
- Cómo se prueba: Chrome headless + Playwright en el entorno de Claude con los módulos simulados de `pruebas/mock/` (copiar a `/tmp/pt/mock/`; ver `pruebas/prueba-3.1.py`, `prueba-2.4.py` y `prueba-2.3b2.py`). Las reglas reales no se pueden probar en el entorno de Claude: se controlan al publicarlas y en la prueba del usuario. El ingreso real lo prueba el usuario en la URL publicada.
- Cómo se publica: push a main → GitHub Pages (rama main, raíz). Releases según `ESTANDAR-VERSIONES.md` del repo home (`[major]` / `[minor]` / `[patch]` / `[skip release]` en el commit).

## 7. Historial (resumido; completo en `DESARROLLO-TECNICO.md` → D)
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
