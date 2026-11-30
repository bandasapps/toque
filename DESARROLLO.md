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
| Estado | Ingreso real, Mi banda, Buscar, Músicos (bandas que buscan), Me interesa/Matches, Fechas con postulaciones y Mejores locales (locales, reseñas e historial de cambios) con datos reales en Firebase; las fechas eligen un local de la lista |
| Última versión (Release) | v0.0.10 — 2026-11-30 |
| Se conecta con | Firebase, proyecto propio `toque-e3b8d` (Authentication + Firestore en `southamerica-east1`) |
| Dispositivos viejos (Android 5/6) | No aplica (sin APK) |

## 2. Etapa actual
**Etapa 2.3b2 — Local al publicar y pasaje de fechas viejas (cerrada en v0.0.10; falta la prueba del usuario)** · Próxima: **Etapa 2.4**
- Hecho: al publicar se elige un local de la lista (los de tu zona primero) o "＋ Local nuevo" (si ya hay uno con ese nombre en la zona, usa ese; si no, lo crea en el mismo lote que la fecha). La fecha guarda `loc`: desde ella, ★ y **Ver reputación**; en el local, **Próximas fechas acá** también en el modo real. Las fechas publicadas antes (lugar dentro de la fecha) pasan solas a Mejores locales cuando entra la banda que organiza.
- **Para probar (usuario)**: 1) pegar el `firestore.rules` nuevo en la consola y **Publicar** (obligatorio); 2) pasos 2 a 4 en `DESARROLLO-TECNICO.md` → A (2.3b2).
- Pendientes de prueba de antes (pasos en `DESARROLLO-TECNICO.md` → A): v0.0.9 (crear `admins/{tu UID}` a mano, locales y reseñas), v0.0.8 (fechas y postulaciones), v0.0.7 (Me interesa y Matches), v0.0.6 (Buscar y Músicos reales) y v0.0.3–v0.0.5.

## 3. Próximos pasos
1. **Etapa 2.4** — Importación de bandas por planilla (CSV), link de invitación, textos de privacidad y limpieza final. (~8–15%)
2. Después: avisos fuera de la app (push/mail requieren Cloud Functions → plan Blaze), moderación básica y módulo de Administrador.

## 4. Decisiones tomadas (las últimas; todas en `DESARROLLO-TECNICO.md` → B)
- 2026-11-30 v0.0.10 (2.3b2): local de la lista o nuevo al publicar (si coincide nombre y zona, se usa el existente); la fecha guarda `loc` y ya no `lugarD`; las fechas viejas las pasa la app del organizador (el `lugarD` queda de respaldo; las pasadas no se pasan); el nombre del lugar se muestra desde el local. Release Patch.
- 2026-11-30 v0.0.9 (2.3b1): reseñas de cualquier banda; datos del local editables por cualquier banda con copia de seguridad que un administrador (`admins/{uid}`, a mano en la consola) puede restaurar; ranking calculado en la app.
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
- [ ] Reputación: moderación (hoy un administrador solo puede borrar reseñas o locales desde la consola). Si crecen mucho, guardar promedio y cantidad en el local en lugar de leer todas las reseñas.
- [ ] Módulo de Administrador en la app (borrar reseñas/locales, sumar administradores); hoy solo "Restaurar" en el historial.
- [ ] Carta: la vista previa depende de que el sitio la permita (los PDF van por el visor de Google Docs); si no, se abre en otra pestaña.
- [ ] Privacidad: texto con consentimiento al registrarse, borrar cuenta, reportar reseñas; revisar Ley 25.326 (protección de datos personales) antes de abrir al público.
- [ ] Contactos (WhatsApp, Instagram, mail) visibles solo para usuarios ingresados.
- [ ] Confirmar cuotas del plan Spark al crear el proyecto; avisos por ahora solo dentro de la app.
- [ ] **Módulo de reglas configurables** (próximas entregas): valores de tickets (paso, mínimo, tope) con mensajes de aviso, y lista de Equipo configurable, desde un módulo de Administrador → Configuraciones.
- [ ] Zonas: lista fija (CABA, GBA Norte/Oeste/Sur, La Plata, Interior) o por partido/localidad.

## 6. Datos técnicos clave (resumen; detalle en `DESARROLLO-TECNICO.md` → C)
- Archivos: `index.html` (todo: estilos, datos de ejemplo, lógica), `firestore.rules` (se pegan a mano en la consola), `marca/` (logos), `pruebas/` (Firebase simulado y script de prueba de Playwright).
- Firebase: SDK web 11.0.2 con `import()` dinámico; `window.TOQUE_FB_BASE` cambia la URL de los módulos (pruebas). Colecciones: `bandas`, `equipos`, `aportes`, `intereses`, `fechas` (con `loc`), `postulaciones`, `locales` (+ `versiones`), `resenas`, `admins`.
- Carga en segundo plano: `cargarOtras`, `cargarFechas`, `cargarLocales` (cada una con su estado `OTRAS` / `FECH` / `LOC`); `migrarLugares()` pasa las fechas viejas del organizador a locales.
- Cómo se prueba: Chrome headless + Playwright en el entorno de Claude con los módulos simulados de `pruebas/mock/` (copiar a `/tmp/pt/mock/`; ver `pruebas/prueba-2.3b2.py`). El ingreso real lo prueba el usuario en la URL publicada.
- Cómo se publica: push a main → GitHub Pages (rama main, raíz). Releases según `ESTANDAR-VERSIONES.md` del repo home (`[major]` / `[minor]` / `[patch]` / `[skip release]` en el commit).

## 7. Historial (resumido; completo en `DESARROLLO-TECNICO.md` → D)
- v0.0.10 2026-11-30 — Etapa 2.3b2: local de la lista al publicar, Ver reputación desde la fecha, Próximas fechas en el local y pasaje de fechas viejas a locales.
- v0.0.9 2026-11-30 — Etapa 2.3b1: Mejores locales real, reseñas, edición con copias e historial para administradores.
- v0.0.8 2026-11-30 — Etapa 2.3a: fechas y postulaciones reales.
- v0.0.6–v0.0.7 2026-11-30 — Etapa 2.2: Buscar, Músicos, Me interesa y Matches reales.
- v0.0.3–v0.0.5 2026-11-30 — Etapa 2.1: ingreso real y alta de la banda; Tu música, Dónde tocan y Equipo.
- v0.0.1–v0.0.2 2026-11-30 — Prototipo navegable (Propuesta C) y marcas.

---
*Al cerrar cada sesión: actualizar secciones 1, 2, 3 y 7 (y el detalle en `DESARROLLO-TECNICO.md`), y subir los archivos al repo.*
