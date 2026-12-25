# TOQUE (BandaBuscaBanda) — Documentación funcional en historias de usuario

> Versión de la app relevada: **v0.6.8** · Documento: 25/12/2026 · App: https://bandasapps.github.io/toque
>
> Cada historia se contrastó con el código (`index.html`) y con las reglas de la base de datos (`firestore.rules`). Es la foto de lo que la app hace hoy, no de lo que está pendiente.

## 1. Cómo leer este documento

- **Alcance**: todo lo que está implementado y visible para quien usa la app. Lo técnico va en `DESARROLLO-TECNICO.md`. La v0.6.9 sólo suma este documento: no cambia la app.
- **Historia**: *Como* (rol) *quiero* (acción) *para* (beneficio), con un ID fijo por épica (ej. FEC-03).
- **Criterios de aceptación**: lo que se tiene que cumplir para dar la historia por buena. Sirven como lista de prueba.
- **Reglas de negocio**: límites, permisos y condiciones que valen siempre para esa historia.
- **Desde**: versión en la que apareció y, si cambió de forma importante, la última que la modificó.
- **Observaciones**: las diferencias encontradas al relevar están en la sección 14, con ID OBS.
- **Estado**: todas están implementadas. Varias tienen pendiente la prueba del usuario; la lista vigente está en `DESARROLLO.md`, sección 3.

| Épica | Código | Historias |
|---|---|---|
| Ingreso y cuenta | ING | 11 |
| Navegación y zonas de búsqueda | NAV | 5 |
| Mi banda | MIB | 11 |
| Buscar bandas | BUS | 3 |
| Matches y músicos | MAT | 3 |
| Fechas | FEC | 12 |
| Agenda: Mis fechas, Calendario y Radar | AGE | 5 |
| Difusión | DIF | 4 |
| Mejores locales | LOC | 8 |
| Administración | ADM | 14 |
| App instalada y versiones | APP | 3 |
| **Total** | | **79** |

## 2. Visión del producto

TOQUE es una web app instalable para que las bandas encuentren con quién compartir fecha, armen la grilla, elijan el lugar y difundan el toque. El foco está en las bandas: cada cuenta administra una sola banda.

### 2.1 Roles

| Rol | Quién es | Cómo se obtiene |
|---|---|---|
| Invitad@ | Persona de visita, sin registro. Sólo ve. | Entrar como Invitad@ en la pantalla de ingreso |
| Banda | Cuenta registrada que administra una banda | Ingreso con Google o con email confirmado, y alta de la banda |
| Organizador | La banda que publicó una fecha (rol sobre esa fecha) | Al publicar la fecha |
| Banda en grilla | Banda sumada a una fecha de otra banda (rol sobre esa fecha) | El organizador la suma desde su postulación |
| Administrador | Banda con permisos de moderación y configuración | Lo suma otro administrador; el primero se crea en la consola de Firebase |

### 2.2 Qué puede hacer cada rol

| Función | Invitad@ | Banda | Administrador |
|---|---|---|---|
| Ver bandas y su música | Sí | Sí | Sí, también las ocultas |
| Ver afinidad, WhatsApp, email y equipo | No | Sí (el equipo, según la zona) | Sí (el equipo, según la zona) |
| Me interesa y Matches | No | Sí | Sí |
| Ver fechas, Calendario y Radar | Sí | Sí | Sí |
| Publicar fechas y postularse | No | Sí | Sí |
| Editar o cancelar una fecha | No | Sólo las que organiza | Sólo las que organiza |
| Quitar una publicación | No | Sólo la propia, sin bandas confirmadas | Cualquiera |
| Crear publicación para Instagram | No | Fechas donde está en la grilla | Cualquier fecha |
| Ver locales y experiencias | Sí | Sí | Sí, también los ocultos |
| Sumar y editar locales, contar su experiencia | No | Sí | Sí |
| Configurar, moderar, reportes y planillas | No | No | Sí |

### 2.3 Glosario

| Término | Significado |
|---|---|
| Fecha | Publicación de un show. Tiene tres tipos: Se busca banda, Grilla incompleta y Próximo toque |
| Grilla | Bandas que tocan en una fecha. La primera es siempre la que organiza |
| Busco en | Zonas elegidas por cada cuenta; es el primer filtro de toda la app |
| Viendo | Interruptor entre "misma Zona de Búsqueda" y TODO (todas las zonas) |
| Sólo ver | Fecha de una zona fuera de Busco en: se mira, pero no se puede postular |
| Encaja | Fecha abierta que coincide con la banda en género, zona y disponibilidad |
| Afinidad | Porcentaje de coincidencia entre la banda propia y otra |
| Match | Dos bandas que se marcaron "Me interesa" mutuamente |
| BACKLINE/Técnica | Equipos que ofrece el local o la producción |
| Sub-zona | Barrio o zona más específica de una banda |
| Banda precargada | Banda cargada por la administración que todavía no reclamó su perfil ("sin reclamar") |

### 2.4 Estados de una fecha

| Estado | Condición | Qué permite |
|---|---|---|
| Se busca banda / Grilla incompleta | Vigente, con lugares libres | Postularse, sumar o descartar bandas, editar, cancelar |
| Próximo toque | Vigente, grilla completa | Compartir, editar, cancelar |
| Pasada | Ya pasó su día y hora | Volver a Activar o Reutilizar. Se ve en el Calendario hasta 2 meses atrás |
| Cancelada | La canceló quien organiza | Queda publicada y apagada; no recibe postulaciones. Volver a Activar o Reutilizar |

- Al ocuparse el último lugar libre, la fecha pasa sola a **Próximo toque**.
- Crear publicación para Instagram está disponible en Grilla incompleta y Próximo toque vigentes.

## 3. Ingreso y cuenta (ING)

### ING-01 · Entrar con Google

**Como** banda **quiero** entrar con mi cuenta de Google **para** no tener que crear otra contraseña.

**Criterios de aceptación**

- El botón "Entrar con Cuenta de Google" abre la ventana de Google y deja elegir la cuenta.
- Si la cuenta ya tiene banda, abre la app; si no, empieza el alta (ING-05).
- Si cierro la ventana de Google, vuelvo al ingreso sin mensaje de error.
- Si el navegador bloquea la ventana, la app lo avisa y explica qué hacer.

*Desde: v0.0.3*

### ING-02 · Crear cuenta y entrar con email

**Como** banda **quiero** registrarme con email y contraseña **para** usar TOQUE sin depender de Google.

**Criterios de aceptación**

- Puedo elegir entre Ingresar y Crear cuenta.
- Al crear la cuenta escribo la contraseña dos veces; si no coinciden, avisa.
- Me llega un correo para confirmar la cuenta. Hasta confirmarla no entro a la app.
- En la pantalla de confirmación puedo tocar "Ya lo confirmé", reenviar el correo o usar otra cuenta.

**Reglas de negocio**

- La contraseña tiene al menos 6 caracteres.
- Sin email confirmado no se puede leer ni escribir ningún dato.

*Desde: v0.0.3*

### ING-03 · Recuperar la contraseña

**Como** banda **quiero** pedir una contraseña nueva **para** volver a entrar si me la olvidé.

**Criterios de aceptación**

- Con el email escrito, "Olvidé mi contraseña" envía un correo para elegir otra.
- Sin email escrito, pide completarlo.
- El mensaje no confirma si la cuenta existe: "Si hay una cuenta con ese email, te llega un correo…".

*Desde: v0.0.3*

### ING-04 · Entrar como Invitad@

**Como** Invitad@ **quiero** mirar la app sin registrarme **para** decidir si me sirve.

**Criterios de aceptación**

- "Entrar como Invitad@" entra sin pedir datos.
- Veo sólo Radar, Buscar y Fechas (con Calendario y Mejores locales).
- En la ficha de una banda no veo WhatsApp, email, equipo ni afinidad.
- No aparecen los botones para publicar, postularse, editar u opinar; abajo está siempre "Ingresar con tu banda".

**Reglas de negocio**

- Invitad@ no puede escribir nada en la base de datos; lo impiden también las reglas.
- Busco en, Viendo y las preferencias del Radar quedan guardadas en el dispositivo.
- Al tocar Salir se borra la cuenta anónima.

*Desde: v0.2.1*

### ING-05 · Dar de alta mi banda

**Como** banda nueva **quiero** cargar lo mínimo en dos pasos **para** empezar rápido.

**Criterios de aceptación**

- Paso 1: Estado. Paso 2: Lo básico. Puedo volver del segundo al primero sin perder lo cargado.
- "Crear mi banda" avisa qué falta: nombre, un género, la zona o un contacto.
- Tengo que tildar que acepto la Política de privacidad, y puedo leerla ahí mismo.
- Al terminar, abre Mi banda con el mensaje de confirmación.

**Reglas de negocio**

- Obligatorio: nombre (hasta 60 caracteres), al menos un género, zona y al menos un contacto (WhatsApp, Instagram o email).
- Una cuenta administra una sola banda.

*Desde: v0.0.3 · Privacidad: v0.0.11*

### ING-06 · Reclamar una banda precargada

**Como** banda que recibió su link personal **quiero** reclamar el perfil que cargó la administración **para** no empezar de cero.

**Criterios de aceptación**

- Al abrir el link, el ingreso avisa "Tu banda ya está en TOQUE".
- El alta arranca con los datos precargados, que puedo corregir.
- Al crear la banda, la precargada desaparece y queda la mía.
- Si el link ya se usó o no es válido, la app lo avisa y puedo crear la banda como nueva.

**Reglas de negocio**

- El link lleva una clave única y sirve una sola vez.
- Sólo puede reclamar una cuenta que todavía no tiene banda.

*Desde: v0.0.11*

### ING-07 · Invitar bandas a TOQUE

**Como** banda **quiero** compartir un link de invitación **para** que se sumen bandas amigas.

**Criterios de aceptación**

- "Invitar bandas a TOQUE" está en Tu cuenta y en el menú del ícono.
- En el celular abre el menú de compartir; donde no existe, copia el texto con el link.
- Quien abre el link ve "Te invitaron a TOQUE" en el ingreso.

**Reglas de negocio**

- Queda registrado qué banda invitó, sin ningún efecto visible por ahora.

*Desde: v0.0.11*

### ING-08 · Tener varias cuentas en el mismo dispositivo

**Como** persona que maneja más de una banda **quiero** cambiar de cuenta sin cerrar sesión **para** pasar de una a otra en dos toques.

**Criterios de aceptación**

- En Tu cuenta puedo agregar otra cuenta, cambiar a una guardada o quitarla del dispositivo.
- Al cambiar no se pide la contraseña de nuevo.
- Quitar una cuenta pide confirmación y no borra ni la cuenta ni la banda.
- Si agrego una que ya estaba guardada, se abre esa.

**Reglas de negocio**

- Hasta 4 cuentas por dispositivo.
- Cerrar sesión saca la cuenta de la lista.

*Desde: v0.3.7*

### ING-09 · Leer y aceptar la Política de privacidad

**Como** banda **quiero** saber qué datos se guardan y quién los ve **para** decidir si acepto.

**Criterios de aceptación**

- Puedo leerla desde el ingreso, el alta y Tu cuenta.
- Si cambia la versión, Mi banda muestra un aviso con Leer y Acepto.
- Para aceptar tengo que tener completo Lo básico.

**Reglas de negocio**

- La versión aceptada queda guardada en la banda. La vigente es p2, del 02/12/2026.
- Mientras falte aceptarla, la app no abre con el Radar sino en Mi banda.

*Desde: v0.0.11 · Última: v0.2.1*

### ING-10 · Borrar mi cuenta

**Como** banda **quiero** borrar mi cuenta y mis datos **para** dejar TOQUE por completo.

**Criterios de aceptación**

- Antes de borrar, la app detalla qué se elimina y pide tocar dos veces.
- Se borran la banda, sus fotos, el equipo, los "Me interesa" dados y recibidos, las fechas, las postulaciones, las reseñas, los reportes hechos y la cuenta de ingreso.
- Los datos de locales que cargué quedan, porque son de todos.

**Reglas de negocio**

- Por seguridad pide haber ingresado hace pocos minutos; si no, indica cerrar sesión y volver a entrar.
- Ver la observación OBS-01: hoy falla si la banda organizó una fecha con más bandas en la grilla.

*Desde: v0.0.11*

### ING-11 · Probar la demo

**Como** persona interesada **quiero** recorrer la app con datos de ejemplo **para** conocerla sin cargar nada.

**Criterios de aceptación**

- "Probar demo" abre la app con bandas, fechas y locales de ejemplo, y muestra la marca "demo".
- Puedo usarla como cualquiera de las bandas de ejemplo.
- Puedo restablecer los datos y salir de la demo.

**Reglas de negocio**

- Todo queda en el navegador: la demo nunca sube datos ni se mezcla con el modo real.

*Desde: v0.0.1*

## 4. Navegación y zonas de búsqueda (NAV)

### NAV-01 · Elegir en qué zonas busco

**Como** banda o Invitad@ **quiero** elegir una o varias zonas **para** ver sólo lo que me queda cómodo.

**Criterios de aceptación**

- La primera vez, la app pregunta "¿Dónde buscás?" antes de mostrar nada.
- Puedo marcar varias zonas o Todas; con ninguna marcada no se puede seguir.
- La cabecera muestra "Busco en:" con la zona o la cantidad, y desde ahí se cambia.
- La elección filtra Buscar, Músicos, Fechas y Mejores locales.

**Reglas de negocio**

- Se guarda por cuenta y vale en cualquier dispositivo.
- Mis propias fechas y los Matches se ven siempre, sin importar la zona.
- De fábrica hay cinco zonas: CABA, Buenos Aires, La Plata, Rosario y Funes. La administración las configura.

*Desde: v0.0.14*

### NAV-02 · Ver todas las zonas

**Como** banda o Invitad@ **quiero** pasar "Viendo" a TODO **para** conocer bandas y fechas de otros lugares.

**Criterios de aceptación**

- Un toque alterna entre "misma Zona de Búsqueda" y TODO.
- Con TODO, cada banda muestra su zona entre corchetes.
- Las fechas fuera de Busco en llevan la marca "Sólo ver", sin el botón de postularse y con acceso a "Cambiar Busco en".

**Reglas de negocio**

- TODO no afecta a Mejores locales ni a los locales que se ofrecen al publicar, que siguen con Busco en.
- Se recuerda en el dispositivo.

*Desde: v0.1.11 · Última: v0.2.3*

### NAV-03 · Usar el menú del ícono de TOQUE

**Como** banda **quiero** elegir qué hace el ícono de arriba a la izquierda **para** llegar más rápido a lo que más uso.

**Criterios de aceptación**

- De fábrica abre un menú: Ir a Fechas, Ir a Mi banda, Invitar bandas y Fijar comportamiento.
- En Ajustes puedo dejar fija una sola acción, que se hace directo.

**Reglas de negocio**

- Se guarda por cuenta. Para Invitad@ el ícono no es un botón.

*Desde: v0.2.2*

### NAV-04 · Volver con el botón Atrás

**Como** persona que usa Android **quiero** que Atrás vuelva a la pantalla anterior **para** no salir de la app sin querer.

**Criterios de aceptación**

- Atrás cierra lo que esté abierto o vuelve un nivel.
- Si hay algo escrito sin guardar, pregunta antes de descartarlo.
- En la pantalla principal pregunta "¿Salir de TOQUE?".

*Desde: v0.0.17*

### NAV-05 · Abrir y compartir links directos

**Como** banda **quiero** compartir el link de una fecha, una banda o una vista **para** que la otra persona caiga justo ahí.

**Criterios de aceptación**

- Hay link propio para cada fecha, cada banda y las vistas Fechas, Calendario y Mejores locales.
- En el celular se comparte con el menú del sistema; en la PC se copia.
- Si quien lo abre no ingresó, el link se abre después de entrar, también como Invitad@.
- Si la fecha o la banda ya no existe o está oculta, la app lo avisa.

**Reglas de negocio**

- El link pendiente se recuerda 30 minutos y siempre abre el modo real, no la demo.

*Desde: v0.4.2 · Última: v0.6.1*

## 5. Mi banda (MIB)

### MIB-01 · Ver el avance de mi perfil

**Como** banda **quiero** ver qué pasos me faltan **para** completar el perfil y aparecer mejor en las búsquedas.

**Criterios de aceptación**

- Mi banda muestra cinco pasos (Estado, Lo básico, Tu música, Preferencias Lugares para tocar y Equipo) con su resumen y una barra de avance.
- Los cambios se guardan solos y la pantalla indica "Guardando…", "Guardado en la nube" o el error, con opción de reintentar.

**Reglas de negocio**

- Si Lo básico queda incompleto, no se guarda ningún cambio hasta completarlo.

*Desde: v0.0.3*

### MIB-02 · Indicar mi estado y mis pausas

**Como** banda **quiero** decir si estoy disponible y programar pausas **para** que no me propongan fechas que no puedo tomar.

**Criterios de aceptación**

- Elijo uno: Disponible, De vacaciones, Grabando disco, Inactiva o Buscando músico (con el instrumento).
- Puedo programar períodos con desde, hasta y motivo, y quitarlos.
- La ficha muestra el estado de hoy y las pausas que vienen.

**Reglas de negocio**

- En una fecha determinada, la pausa programada manda sobre el estado elegido a mano.
- "Disponible" y "Buscando músico" cuentan como disponibles para tocar.

*Desde: v0.0.3*

### MIB-03 · Cargar lo básico

**Como** banda **quiero** cargar nombre, géneros, zona y contacto **para** que me encuentren.

**Criterios de aceptación**

- Puedo marcar varios géneros de la lista.
- Con zona de la Provincia de Buenos Aires puedo elegir Partido y Localidad de una nómina; al elegir la Localidad se completa o corrige el Partido.
- Puedo sumar una Bio con saltos de renglón y contador.

**Reglas de negocio**

- Géneros: hasta 16. Bio: hasta 1500 caracteres.
- Partido, Localidad y Bio son opcionales y se ven en la ficha.

*Desde: v0.0.3 · Bio: v0.4.4 · Partido y Localidad: v0.5.2*

### MIB-04 · Aclarar tributo, homenaje o covers

**Como** banda de tributo o de covers **quiero** decir de quién es el repertorio **para** que quede claro en mi ficha y en las fechas.

**Criterios de aceptación**

- Con el género [Tributo] / [Homenaje] elijo "Tributo a" u "Homenaje a" y escribo la banda o artista.
- Con [Covers] escribo de qué artistas o géneros.
- "Tributo a X" u "Homenaje a X" aparece al lado del nombre en las tarjetas y la grilla de las fechas.

**Reglas de negocio**

- Hasta 120 caracteres cada uno.

*Desde: v0.1.11 · Última: v0.4.4*

### MIB-05 · Definir qué géneros busco para mis fechas

**Como** banda que organiza **quiero** dejar elegidos los géneros que busco **para** no marcarlos en cada fecha.

**Criterios de aceptación**

- Vienen marcados al publicar una fecha, donde se pueden cambiar.
- Si no elijo ninguno, se usan los géneros de mi banda.

*Desde: v0.0.19*

### MIB-06 · Sumar mis barrios

**Como** banda **quiero** indicar hasta tres barrios **para** dar un dato más preciso que la zona.

**Criterios de aceptación**

- Con zona CABA los elijo de la lista de 48 barrios oficiales; en el resto escribo con sugerencias.
- Puedo dejarlos visibles u ocultos (sólo los veo yo).
- Si la administración descarta uno que usé, la app me avisa para cambiarlo.

**Reglas de negocio**

- No intervienen en la afinidad ni en los filtros de Buscar. Sí los usa el Radar por defecto (AGE-05).

*Desde: v0.1.3 · Última: v0.5.2*

### MIB-07 · Cargar mi música

**Como** banda **quiero** sumar links de YouTube o Spotify **para** que me escuchen antes de escribirme.

**Criterios de aceptación**

- El título se trae solo y lo puedo cambiar.
- Puedo ordenar los temas, quitarlos y cambiar el link de uno, partiendo del actual.
- Avisa si el link no es de YouTube o Spotify, o si ya estaba cargado.

**Reglas de negocio**

- Hasta 5 links.

*Desde: v0.0.3 · Última: v0.6.6*

### MIB-08 · Decir dónde y en qué condiciones toco

**Como** banda **quiero** cargar mis preferencias por zona y tipo de local **para** recibir propuestas que me sirvan.

**Criterios de aceptación**

- Cada fila tiene zona, tipo de local, público aproximado, porcentaje de la puerta y ticket desde / hasta.
- Puedo usar "Cualquier Zona" o "Cualquier Local", pero no los dos en la misma fila.
- El ticket se ajusta con − y +, y "hasta" nunca queda por debajo de "desde".

**Reglas de negocio**

- De fábrica el ticket va de $0 (Entrada libre) a $90.000, de a $100; lo configura la administración.
- "Cualquier Zona" cuenta como tocar en todas las zonas.
- Hasta 30 filas.

*Desde: v0.0.3 · Última: v0.2.7*

### MIB-09 · Cargar el equipo que puedo aportar

**Como** banda **quiero** cargar mi equipo y dónde lo presto **para** compartirlo sólo con quien corresponde.

**Criterios de aceptación**

- Cada equipo lleva tipo (del catálogo), marca o modelo, y potencia opcional.
- Marco cuáles presto y en qué zonas.
- Otra banda lo ve sólo si busca en una de esas zonas y además toca ahí; si no, ve un candado con las zonas.

**Reglas de negocio**

- El equipo que no presto es siempre privado.
- Hasta 20 equipos.

*Desde: v0.0.3 · Última: v0.2.5*

### MIB-10 · Subir fotos de la banda

**Como** banda **quiero** subir fotos y elegir la Principal **para** mostrar mi ficha y armar publicaciones.

**Criterios de aceptación**

- Puedo subir varias a la vez; la primera queda como Principal.
- Cada foto se puede marcar Visible u Oculta, ver en grande, elegir como Principal o borrar.
- La app aconseja cómo sacarlas y avisa si una es chica o muy alargada.

**Reglas de negocio**

- Hasta 4 fotos. Se achican antes de subir (lado mayor de 1080 px).
- Una foto Oculta no se ve en la ficha. Si es la Principal, igual se usa en las publicaciones.

*Desde: v0.1.1 · Última: v0.6.7*

### MIB-11 · Ver cómo me ven las demás

**Como** banda **quiero** una vista previa de mi ficha **para** controlar qué se muestra y qué no.

**Criterios de aceptación**

- "Así nos ven" muestra la ficha tal como la ve otra banda.
- Puedo simular ser una banda de cada zona para ver si mi equipo aparece.
- Lista lo que no se ve, con acceso para editarlo.

*Desde: v0.1.4*

## 6. Buscar bandas (BUS)

### BUS-01 · Ver bandas ordenadas por afinidad

**Como** banda **quiero** ver primero las más parecidas a la mía **para** encontrar rápido con quién tocar.

**Criterios de aceptación**

- La lista muestra nombre, estado, géneros, zona y porcentaje de afinidad, de mayor a menor.
- De entrada se ven sólo las bandas disponibles; se puede desactivar.
- Las precargadas llevan la marca "sin reclamar".
- Invitad@ las ve por orden alfabético y sin afinidad.

**Reglas de negocio**

- El puntaje siempre considera géneros (40), zona (25) y disponibilidad (15).
- Suma, sólo si se filtra por eso: tipo de local (10), público (5), ticket (5) y equipo (10).
- El porcentaje es lo obtenido sobre el máximo posible con los filtros usados.

*Desde: v0.0.6 · Última: v0.2.3*

### BUS-02 · Filtrar la búsqueda

**Como** banda **quiero** filtrar por lo que necesito **para** ver sólo las que cumplen.

**Criterios de aceptación**

- Filtros: zona, fecha, género, tipo de local, público mínimo, ticket hasta, equipo que aportan y sólo disponibles.
- Cada filtro elegido deja únicamente las bandas que lo cumplen; el orden sigue siendo por afinidad.
- Con una fecha elegida se descartan las bandas en pausa ese día.
- Si no queda ninguna, ofrece Limpiar filtros.

**Reglas de negocio**

- Géneros: alcanza con que la banda tenga uno de los marcados. Equipo: tiene que aportar todos los pedidos.
- Invitad@ usa sólo zona, fecha y género.

*Desde: v0.0.6 · Última: v0.2.3*

### BUS-03 · Ver la ficha de una banda

**Como** banda **quiero** ver todo sobre otra en una sola página **para** decidir si le escribo.

**Criterios de aceptación**

- Muestra foto, estado, zona, afinidad con su explicación, géneros, Bio, música, preferencias, equipo, disponibilidad, contacto y más fotos.
- "Escribir" abre WhatsApp o, si no tiene, Instagram.
- Puedo copiar o compartir el link de la banda.

**Reglas de negocio**

- En una banda "sin reclamar" no se puede marcar "Me interesa", pero sí ver sus contactos.

*Desde: v0.0.6 · Última: v0.6.1*

## 7. Matches y músicos (MAT)

### MAT-01 · Marcar "Me interesa"

**Como** banda **quiero** marcar que otra me interesa **para** que lo sepa sin tener que escribirle.

**Criterios de aceptación**

- El botón está en la ficha y se puede deshacer.
- Si la otra ya me había marcado, la app avisa que hay match.
- A la otra banda le aparece en su pestaña Matches.

*Desde: v0.0.7*

### MAT-02 · Ver mis matches

**Como** banda **quiero** ver con quién coincidí **para** avanzar con una fecha en común.

**Criterios de aceptación**

- La pantalla separa Matches, "Les interesa tu banda" y "Esperando respuesta".
- La pestaña muestra la cantidad de matches.

**Reglas de negocio**

- El número cuenta sólo los matches mutuos.
- No hay avisos fuera de la app.

*Desde: v0.0.7*

### MAT-03 · Ver bandas que buscan músico

**Como** banda **quiero** ver qué bandas buscan integrante **para** recomendar a alguien o cubrir el lugar.

**Criterios de aceptación**

- "Bandas que buscan" lista las que tienen estado "Buscando músico", con el instrumento y la zona.
- Tocar una abre su ficha.

**Reglas de negocio**

- La pestaña "Músicos libres" funciona sólo en la demo; en el modo real avisa que llega más adelante.
- Invitad@ no ve esta sección.

*Desde: v0.0.6*

## 8. Fechas (FEC)

### FEC-01 · Ver las fechas publicadas

**Como** banda o Invitad@ **quiero** ver las fechas que están armando las bandas **para** saber qué hay y dónde puedo sumarme.

**Criterios de aceptación**

- Cada tarjeta muestra día, tipo, lugar con barrio y zona, quién organiza, cuántas bandas faltan y qué géneros buscan. En un Próximo toque muestra la grilla completa.
- Puedo filtrar por Todas, Se busca banda, Grilla incompleta, Próximo toque y mis fechas.
- "✓ Encaja con tu banda" marca las que coinciden conmigo.

**Reglas de negocio**

- La lista muestra las fechas de hoy en adelante; las canceladas siguen, marcadas.
- Encaja: fecha abierta de Busco en, con un género en común, en una zona donde toco y estando disponible ese día.

*Desde: v0.0.8 · Última: v0.3.8*

### FEC-02 · Ver el detalle de una fecha

**Como** banda o Invitad@ **quiero** ver todos los datos de una fecha **para** decidir si me conviene.

**Criterios de aceptación**

- Muestra grilla con los géneros de cada banda, lugares libres, qué buscan, público esperado, ticket, arreglo, equipos en el lugar, datos y reputación del local, menores y nota.
- Desde la grilla abro la ficha de cada banda de TOQUE.
- Si está cancelada, ya pasó o cambió, hay un aviso arriba.

*Desde: v0.0.8 · Última: v0.4.5*

### FEC-03 · Publicar una fecha

**Como** banda **quiero** publicar una fecha **para** conseguir bandas o difundir el toque.

**Criterios de aceptación**

- Elijo el tipo: Se busca banda, Grilla incompleta o Próximo toque.
- Cargo día, hora, lugar, ingreso de menores, otras bandas confirmadas, cuántas faltan, géneros buscados, público, ticket, arreglo, equipos en el lugar y nota.
- El lugar puede ser "A definir", un local de la lista o uno nuevo que se crea junto con la fecha.
- Si el local nuevo ya existía en esa zona, se usa el existente y se avisa.
- En Próximo toque no se piden bandas faltantes ni arreglo.

**Reglas de negocio**

- El día tiene que ser hoy o posterior. Hace falta al menos un género buscado.
- Bandas faltantes: de 1 a 6. Bandas escritas a mano: hasta 6. Grilla: hasta 14 en total.
- Equipos en el lugar: hasta 20. Nota: hasta 200 caracteres, con saltos de renglón.
- Sólo se ofrecen zonas y locales de Busco en.
- La zona de la fecha es siempre la de su local.

*Desde: v0.0.8 · Última: v0.4.5*

### FEC-04 · Marcar los equipos que hay en el lugar

**Como** organizador **quiero** que los equipos vengan marcados según el backline del local **para** no cargarlos de nuevo ni prometer algo que no hay.

**Criterios de aceptación**

- Al elegir un local con backline cargado, sus equipos vienen marcados.
- La lista se separa en "Hay en el lugar" y "No hay en el lugar".
- Marcar uno que no figura en el backline pide confirmación y queda en otro color.
- Un botón vuelve a marcar según el backline.

**Reglas de negocio**

- El ajuste vale sólo para esa fecha; no cambia el backline del local.

*Desde: v0.1.6 · Última: v0.2.11*

### FEC-05 · Omitir géneros propios en una fecha

**Como** organizador o banda en grilla **quiero** quitar géneros de mi banda en una fecha puntual **para** reflejar el repertorio de esa noche.

**Criterios de aceptación**

- Toco un género para omitirlo o volver a sumarlo, y la grilla se actualiza.
- Si omito Tributo / Homenaje, deja de aparecer "Tributo a X" en esa fecha.

**Reglas de negocio**

- Tiene que quedar al menos un género. El perfil no cambia.
- Cada banda modifica sólo lo suyo; el organizador no puede cambiar lo de otra.

*Desde: v0.3.8 · Última: v0.4.5*

### FEC-06 · Postularme a una fecha

**Como** banda **quiero** postularme con un toque **para** que el organizador me tenga en cuenta.

**Criterios de aceptación**

- "Me postulo" pasa a "✓ Te postulaste"; tocándolo de nuevo, retiro la postulación.
- Puedo escribirle al organizador por WhatsApp o Instagram.
- En una fecha "Sólo ver" el botón no está disponible.

**Reglas de negocio**

- Sólo se postulan bandas, no músicos sueltos.
- La fecha tiene que tener lugares libres y no estar cancelada ni cerrada.
- No hace falta que la fecha "encaje" con mi banda.

*Desde: v0.0.8 · Última: v0.2.0*

### FEC-07 · Responder las postulaciones

**Como** organizador **quiero** sumar o descartar a quienes se postularon **para** completar la grilla.

**Criterios de aceptación**

- Veo quiénes se postularon y puedo abrir su ficha.
- Sumar ocupa un lugar libre. Con el último, la fecha pasa a Próximo toque.
- Descartar quita la postulación.

**Reglas de negocio**

- La banda sumada o descartada lo ve al entrar a la app; no recibe un aviso aparte.
- Una banda sumada desde TOQUE no se puede quitar después de la grilla (OBS-05).

*Desde: v0.0.8*

### FEC-08 · Editar mi fecha

**Como** organizador **quiero** corregir una fecha publicada **para** mantenerla al día.

**Criterios de aceptación**

- Puedo cambiar todos los datos con el mismo formulario.
- Si cambio día, hora o lugar, las bandas anotadas ven la marca "Cambió" y qué fue lo que cambió.
- La marca desaparece de la lista de cada banda cuando abre la fecha.

**Reglas de negocio**

- Las bandas en la grilla y las postuladas siguen igual.
- Sólo se editan fechas vigentes.

*Desde: v0.0.18*

### FEC-09 · Cancelar mi fecha

**Como** organizador **quiero** cancelar una fecha **para** que las bandas anotadas se enteren.

**Criterios de aceptación**

- Pide tocar dos veces.
- Queda publicada como Cancelada, con el día en que se canceló, y apagada en el Calendario.
- Se descartan las postulaciones pendientes.

*Desde: v0.1.0*

### FEC-10 · Quitar una publicación

**Como** organizador **quiero** borrar una fecha publicada por error **para** que no confunda a nadie.

**Criterios de aceptación**

- Si en la grilla está sólo mi banda, la borro del todo junto con sus postulaciones.
- Si hay otras bandas confirmadas, la app explica por qué no se puede y propone cancelarla.

**Reglas de negocio**

- Cuentan como confirmadas las bandas de TOQUE y las escritas a mano. Estas últimas se pueden sacar con Editar.
- Un administrador puede quitar cualquier fecha (ADM-03).

*Desde: v0.0.8 · Última: v0.1.3*

### FEC-11 · Volver a activar una fecha

**Como** organizador o banda en grilla **quiero** reactivar una fecha pasada o cancelada **para** reprogramarla con la misma grilla.

**Criterios de aceptación**

- Elijo día y hora, que tienen que ser futuros.
- La grilla queda igual y, si había lugares libres, vuelve a recibir postulaciones.
- Si cambió el día o la hora, las bandas ven "Cambió".

**Reglas de negocio**

- También puede hacerlo un administrador.

*Desde: v0.3.1*

### FEC-12 · Reutilizar una fecha

**Como** organizador o banda en grilla **quiero** copiar una fecha anterior **para** armar otra parecida sin cargar todo.

**Criterios de aceptación**

- Abre Publicar con los datos copiados y el día vacío.
- La fecha nueva la organiza mi banda; las demás de la grilla se copian.
- La fecha original no cambia.

*Desde: v0.3.1*

## 9. Agenda: Mis fechas, Calendario y Radar (AGE)

### AGE-01 · Ver mis próximas fechas

**Como** banda **quiero** ver mis compromisos arriba de todo **para** no olvidarme de ninguno.

**Criterios de aceptación**

- La caja muestra las tres más cercanas, cuánto falta y si están "En construcción" o "Confirmada".
- La pestaña Fechas lleva el número de fechas que tengo por delante.
- El número cambia de color si hay postulaciones por responder.

*Desde: v0.1.0*

### AGE-02 · Ver el calendario

**Como** banda o Invitad@ **quiero** ver las fechas por mes **para** ubicar los días libres y ocupados.

**Criterios de aceptación**

- Cada día se pinta según lo que significa para mi banda: podés postularte, te postulaste, en construcción, confirmada, o cerrada / no encaja.
- Las pasadas y canceladas se ven apagadas.
- Al tocar un día aparecen sus fechas debajo; puedo cambiar de mes y volver a hoy.
- Sin día elegido se ven las de hoy o, si no hay, los "Eventos Próximos".

**Reglas de negocio**

- Muestra hasta 2 meses hacia atrás.
- Si un día tiene varias fechas, el color es el de la más comprometida.

*Desde: v0.1.0 · Última: v0.3.1*

### AGE-03 · Abrir la app con el Radar

**Como** banda o Invitad@ **quiero** ver al entrar lo que se viene cerca mío **para** enterarme sin buscar.

**Criterios de aceptación**

- El Radar agrupa por Hoy, Mañana, Esta semana, Semana que viene y Próximas semanas, con la cantidad de cada una.
- Paso de una a otra deslizando o, en la PC, con flechas.
- En Ajustes puedo desactivar que la app abra con el Radar.

**Reglas de negocio**

- Llega hasta 2 meses. Las semanas van de lunes a domingo.
- No se abre solo si se entró por un link o un atajo, durante el alta o si falta aceptar la Política de privacidad.

*Desde: v0.5.0*

### AGE-04 · Elegir la vista del Radar

**Como** banda o Invitad@ **quiero** ver el Radar por barrio, por localidad o por banda **para** acercar o ampliar la mirada.

**Criterios de aceptación**

- En "tus Barrios": fechas cuyo local está en mis barrios.
- En "Tu Localidad": fechas de mis localidades, partidos o zonas.
- Por Bandas: fechas de todas las zonas, con un buscador por nombre de banda.
- Las fechas donde estoy se marcan "Organizás" o "Tocás".

*Desde: v0.5.0 · Última: v0.5.1*

### AGE-05 · Personalizar el Radar

**Como** banda o Invitad@ **quiero** elegir barrios, localidades y bandas a excluir **para** que muestre sólo lo que me interesa.

**Criterios de aceptación**

- Busco y elijo barrios, y localidades, partidos o zonas.
- Elijo bandas a excluir, y una casilla del Radar aplica o no la exclusión.
- "Volver a lo de mi banda" restablece barrios y localidades, sin tocar las bandas excluidas.

**Reglas de negocio**

- Sin personalizar: los barrios de Mi banda y las zonas de Busco en.
- Hasta 40 barrios, 40 localidades y 100 bandas excluidas.
- Las fechas de mi banda se ven siempre, aunque toque una banda excluida.

*Desde: v0.5.0 · Última: v0.5.1*

## 10. Difusión (DIF)

### DIF-01 · Compartir una fecha por WhatsApp

**Como** banda o Invitad@ **quiero** un texto listo de un Próximo toque **para** difundirlo sin redactarlo.

**Criterios de aceptación**

- La hoja muestra el texto como se ve en WhatsApp, con día, hora, lugar, bandas, dirección y mapa.
- Puedo editarlo, deshacer, rehacer, guardar los cambios o volver al texto inicial.
- Puedo copiarlo o abrir WhatsApp.

**Reglas de negocio**

- Sólo en fechas vigentes de tipo Próximo toque.
- Lo editado se conserva mientras la app está abierta; no se guarda en la nube.
- La dirección va normalizada si el mapa la ubica dentro de la zona del local; si no, como está cargada, con un aviso.

*Desde: v0.3.0 · Última: v0.3.4*

### DIF-02 · Crear una publicación para Instagram

**Como** banda en grilla u organizador **quiero** generar la imagen de la fecha **para** publicarla sin usar otro programa.

**Criterios de aceptación**

- Elijo formato (Historia / Reel, Feed, Perfil, Cuadrado u Horizontal) y diseño (Afiche, Fotos o Minimal), con vista previa.
- Puedo compartirla desde el celular o descargarla en JPG.
- El texto del posteo viene armado; lo puedo editar, copiar o volver al original.
- Puedo mostrar u ocultar la dirección de TOQUE en la imagen.

**Reglas de negocio**

- Sólo en fechas vigentes de Próximo toque o Grilla incompleta, para las bandas de la grilla.
- TOQUE no publica directo en Instagram. Al compartir, el texto se copia para pegarlo como descripción.
- Formato, diseño y ajuste de fotos se recuerdan en el dispositivo.

*Desde: v0.1.2 · Última: v0.6.8*

### DIF-03 · Elegir bandas y fotos de la publicación

**Como** banda en grilla u organizador **quiero** decidir qué bandas y fotos van **para** que la pieza quede como quiero.

**Criterios de aceptación**

- Una casilla por banda la incluye o la saca de la imagen, del texto y de los tags.
- Por banda uso la foto Principal, otra de su perfil, una del dispositivo o ninguna.
- El ajuste puede ser Completa (sin recorte), Auto o Rellenar; en Auto y Rellenar elijo el encuadre.
- Al lado del nombre va "Tributo a X", "Homenaje a X" o "Covers de X", si corresponde.

**Reglas de negocio**

- Las fotos se ven sólo en el diseño Fotos.
- La banda propia no se puede sacar y siempre queda al menos una.
- De otras bandas nunca se ofrecen las fotos Ocultas, salvo que sea la Principal.
- La foto del dispositivo no se sube: queda sólo en esa pieza.
- Si el texto ya se editó a mano, no cambia al sacar una banda.

*Desde: v0.1.2 · Última: v0.6.8*

### DIF-04 · Promocionar mi banda

**Como** banda **quiero** compartir una presentación con fotos y texto **para** darme a conocer en WhatsApp o Instagram.

**Criterios de aceptación**

- "Promocionar Banda" está arriba en Mi banda y en Así nos ven.
- Elijo la red y las fotos, edito el texto y veo la vista previa al instante.
- PROMOCIONAR abre el menú de compartir; Copiar texto lo deja en el portapapeles.
- Puedo volver al texto de la plantilla.

**Reglas de negocio**

- La edición vale sólo para esa vez y es independiente en cada red.
- Las fotos Ocultas vienen sin marcar. Las fotos se comparten como archivos separados.
- En Instagram el texto no viaja con las fotos: se copia solo para pegarlo.
- Un administrador puede promocionar cualquier banda registrada.

*Desde: v0.6.1 · Última: v0.6.5*

## 11. Mejores locales (LOC)

### LOC-01 · Ver el ranking de locales

**Como** banda o Invitad@ **quiero** ver los locales mejor puntuados **para** elegir dónde tocar.

**Criterios de aceptación**

- Los locales se ordenan por puntaje dentro de cada tipo, y puedo filtrar por tipo.
- Cada uno muestra puntaje, cantidad de experiencias, zona, barrio y si tiene backline.

**Reglas de negocio**

- El puntaje compara sólo locales del mismo tipo: 5 estrellas en un bar es "excelente como bar".
- Muestra los locales de Busco en; los ocultos no aparecen.

*Desde: v0.0.9 · Última: v0.1.3*

### LOC-02 · Ver la ficha de un local

**Como** banda o Invitad@ **quiero** conocer las características de un local **para** saber si me sirve antes de armar la fecha.

**Criterios de aceptación**

- Muestra puntaje y puesto, dirección con link al mapa, comida, acceso para movilidad reducida, baño apto, Instagram, carta, backline, próximas fechas y experiencias.
- La carta se ve dentro de la app si el sitio lo permite; si no, se abre aparte.

*Desde: v0.0.9 · Última: v0.4.0*

### LOC-03 · Sumar o corregir un local

**Como** banda **quiero** cargar o corregir los datos de un local **para** que la información sirva a todas.

**Criterios de aceptación**

- Cargo nombre, zona, tipo, barrio, partido, localidad, dirección, link de Google Maps, Instagram, carta, comida, accesibilidad y backline.
- Si el local ya existe en esa zona, la app me lleva al existente.
- Si otra banda lo cambió mientras yo editaba, me avisa para actualizar y probar de nuevo.

**Reglas de negocio**

- Cualquier banda edita cualquier local, y cada edición guarda una copia de cómo estaba.
- Obligatorio sólo el nombre; zona y tipo vienen elegidos.
- Con zona CABA, el barrio se elige de la lista oficial. En la Provincia de Buenos Aires, partido y localidad salen de la nómina.

*Desde: v0.0.9 · Última: v0.5.2*

### LOC-04 · Validar la dirección en el mapa

**Como** banda **quiero** comprobar la dirección de un local **para** que al compartir la fecha nadie se pierda.

**Criterios de aceptación**

- "Verificar" busca la dirección en OpenStreetMap y muestra cómo queda normalizada.
- Si cae fuera de la zona, avisa y pide confirmar con "Guardar igual".
- Si es válida, el local muestra "✓ Dirección validada" con la fecha.
- Completa partido, localidad o barrio si estaban vacíos.

**Reglas de negocio**

- La validación se pierde si cambian la dirección, el barrio o la zona. Se puede repetir siempre.

*Desde: v0.3.1 · Última: v0.5.2*

### LOC-05 · Cargar el BACKLINE/Técnica

**Como** banda **quiero** registrar qué equipos ofrece un local **para** saber qué llevar.

**Criterios de aceptación**

- Agrego equipos del catálogo con cantidad y detalle, y escribo aclaraciones.
- Sin equipos, indico Sin datos, No ofrece u Ofrece (ver aclaraciones).
- El local muestra quién lo actualizó y cuándo.

**Reglas de negocio**

- Hasta 20 equipos. Aclaraciones hasta 300 caracteres.
- Si una banda cambia lo que cargó la administración, se guardan los originales (ADM-05).

*Desde: v0.1.6 · Última: v0.2.5*

### LOC-06 · Contar mi experiencia

**Como** banda **quiero** puntuar y comentar un local **para** ayudar a las demás a elegir.

**Criterios de aceptación**

- Elijo de 1 a 5 estrellas y puedo sumar un comentario.
- Puedo editar o borrar la mía.
- La experiencia muestra el nombre de mi banda y como qué tipo de local lo puntué.

**Reglas de negocio**

- Una experiencia por banda y por local. Comentario hasta 500 caracteres.
- Si el local cambia de tipo, las experiencias anteriores se ven pero no cuentan para el puntaje.
- La app no comprueba que la banda haya tocado ahí.

*Desde: v0.0.9 · Última: v0.1.3*

### LOC-07 · Reportar una experiencia

**Como** banda **quiero** reportar una experiencia inapropiada **para** que la administración la revise.

**Criterios de aceptación**

- Elijo un motivo (ofensiva, falsa, spam, datos personales u otro) y puedo sumar un detalle.
- Después veo "Ya la reportaste".

**Reglas de negocio**

- Un reporte por banda y experiencia, nunca sobre la propia. Detalle hasta 200 caracteres.
- Las demás bandas no ven que fue reportada.

*Desde: v0.0.12*

### LOC-08 · Ver el historial de cambios

**Como** banda **quiero** ver quién cambió qué en un local **para** detectar errores.

**Criterios de aceptación**

- Muestra los últimos 20 cambios con banda, fecha, dato y valor anterior.
- Un administrador puede restaurar cualquier versión.

**Reglas de negocio**

- Restaurar es una edición más: también guarda su copia.

*Desde: v0.0.9*

## 12. Administración (ADM)

### ADM-01 · Gestionar administradores

**Como** administrador **quiero** sumar o quitar administradores **para** repartir la tarea.

**Criterios de aceptación**

- Busco una banda por nombre y la hago administradora, con confirmación.
- Quitar a otro pide confirmación.

**Reglas de negocio**

- Nadie puede quitarse a sí mismo, así siempre queda uno.

*Desde: v0.0.12*

### ADM-02 · Moderar experiencias reportadas

**Como** administrador **quiero** revisar los reportes **para** borrar lo que corresponda.

**Criterios de aceptación**

- Veo la experiencia, los motivos, los detalles y quién la reportó.
- Puedo borrarla (con advertencia) o descartar los reportes y dejarla.

*Desde: v0.0.12*

### ADM-03 · Quitar cualquier fecha

**Como** administrador **quiero** quitar una publicación indebida **para** mantener limpia la agenda.

**Criterios de aceptación**

- Antes de confirmar, la app muestra a qué bandas confirmadas afecta.
- La fecha se borra junto con sus postulaciones, sin aviso a las bandas.

*Desde: v0.1.3*

### ADM-04 · Ocultar bandas y locales

**Como** administrador **quiero** ocultar una banda o un local **para** sacarlos de circulación sin borrar datos.

**Criterios de aceptación**

- Una banda oculta no aparece en Buscar, Músicos ni Matches, y tampoco se ven las fechas que organiza.
- Un local oculto no sale en el ranking ni al publicar; las fechas que lo usan conservan sus datos.
- Los dos se pueden volver a mostrar.
- Configuro si la banda oculta ve o no un aviso en Mi banda.

**Reglas de negocio**

- La banda oculta sigue pudiendo entrar y usar la app. Sus experiencias en locales se siguen viendo.
- Un administrador puede ocultar su propia banda.

*Desde: v0.0.12 (locales) y v0.0.15 (bandas) · Aviso: v0.0.16*

### ADM-05 · Administrar locales

**Como** administrador **quiero** buscar, sumar y editar locales **para** mantener confiable la información.

**Criterios de aceptación**

- Busco por nombre, zona, barrio, dirección o tipo, incluidos los ocultos.
- Si una banda cambió un backline cargado por la administración, puedo ver los originales y restaurarlos.

**Reglas de negocio**

- Lo cargado por un administrador se muestra como "[Admin]".

*Desde: v0.0.18 · Originales: v0.2.0*

### ADM-06 · Importar bandas precargadas

**Como** administrador **quiero** importar bandas desde una planilla **para** poblar la app antes de que se registren.

**Criterios de aceptación**

- Descargo un modelo, subo un CSV o pego el contenido, y reviso fila por fila antes de importar.
- Las filas con errores no se importan y las repetidas se saltean, con el motivo.
- Obtengo el link personal de cada banda, o todos juntos.
- Puedo editar o borrar una banda precargada.

**Reglas de negocio**

- Hasta 300 bandas y 1 MB por vez. Obligatorio: nombre, un género de la lista y una zona válida.

*Desde: v0.0.11 · Edición: v0.0.12*

### ADM-07 · Configurar los tickets

**Como** administrador **quiero** definir mínimo, tope y paso del ticket **para** adaptarlos a los precios del momento.

**Criterios de aceptación**

- Edito los tres valores y los textos de aviso.
- Rigen en Preferencias, Publicar fecha y Buscar.

**Reglas de negocio**

- Lo ya cargado no cambia hasta que la banda lo vuelve a guardar.
- Ver OBS-02 si el tope supera $90.000.

*Desde: v0.0.13*

### ADM-08 · Configurar zonas

**Como** administrador **quiero** administrar las zonas y su alcance **para** acompañar el crecimiento de la app.

**Criterios de aceptación**

- Edito nombre, nombre corto, detalle y localidades incluidas, y cambio el orden.
- Si renombro una zona, lo cargado con el nombre anterior sigue en ella.
- Si la quito, lo cargado con ella queda fuera de los filtros y la banda tiene que elegir otra.

**Reglas de negocio**

- Hasta 30 zonas, con hasta 30 localidades cada una. Una localidad no puede estar en dos zonas.

*Desde: v0.0.16 · Última: v0.1.11*

### ADM-09 · Configurar el catálogo de equipos y los tipos de local

**Como** administrador **quiero** administrar esas listas **para** que las bandas elijan opciones claras.

**Criterios de aceptación**

- En equipos defino nombre, grupo, aclaración, si se cuenta por cantidad y si se ofrece a bandas, a locales o a ambos.
- En tipos de local defino nombre y detalle de capacidad.
- Cambio el orden, oculto y vuelvo a mostrar.

**Reglas de negocio**

- Lo que ya se guardó no se borra: se oculta. Quien lo tenía cargado lo conserva.
- Hasta 40 equipos y 20 tipos, contando los ocultos.

*Desde: v0.1.7 (tipos) y v0.2.5 (catálogo único)*

### ADM-10 · Normalizar sub-zonas y localidades

**Como** administrador **quiero** unificar cómo se escriben los barrios y las localidades **para** que coincidan en toda la app.

**Criterios de aceptación**

- Apruebo, unifico, renombro, descarto o restauro los barrios que cargaron las bandas.
- Veo qué bandas y fechas usan cada barrio, con su link.
- Traigo el catálogo de localidades de Georef o lo cargo a mano.

**Reglas de negocio**

- Hasta 300 sub-zonas y 2500 localidades. Los barrios que una banda ocultó no se ven acá.

*Desde: v0.1.3 · Uso: v0.4.2 · Localidades: v0.5.0*

### ADM-11 · Editar las plantillas de texto

**Como** administrador **quiero** cambiar los textos que arma la app **para** ajustar la comunicación sin tocar el código.

**Criterios de aceptación**

- Hay cuatro plantillas: Compartir (WhatsApp), posteo (Instagram) y Promocionar Banda para cada red.
- El editor ofrece un diccionario de variables, vista previa con datos reales y Valores de fábrica.
- Un bloque entre [[ ]] se quita si falta el dato que contiene.
- En el posteo defino también de qué se arman los hashtags.

**Reglas de negocio**

- Rigen para todas las bandas como texto inicial; cada una lo puede editar después.
- Hasta 3000 caracteres por plantilla y 300 para los hashtags.

*Desde: v0.4.1 · Última: v0.6.4*

### ADM-12 · Consultar reportes

**Como** administrador **quiero** tablas con el estado de los datos **para** saber qué completar o corregir.

**Criterios de aceptación**

- Hay siete reportes: resumen por zona, sub-zonas, bandas con sub-zonas a mano, direcciones de locales, Instagram de bandas, y datos faltantes de bandas y de locales.
- Puedo filtrarlos, descargarlos en CSV o copiarlos a una planilla.

**Reglas de negocio**

- Los reportes no modifican datos.

*Desde: v0.4.0*

### ADM-13 · Importar y exportar planillas

**Como** administrador **quiero** editar catálogos y locales en una planilla **para** hacer cambios masivos.

**Criterios de aceptación**

- Exporto e importo zonas, sub-zonas, equipos, tipos de local y locales.
- Antes de aplicar veo qué es nuevo, qué cambia y qué filas tienen error.
- Los catálogos se abren en su editor y se guardan recién al tocar Guardar; los locales se aplican con confirmación.
- Puedo completar partido, localidad o barrio de los locales consultando el mapa.

**Reglas de negocio**

- Celda vacía: conserva lo que hay. Un guion (-): vacía el dato. Lo que no está en la planilla no se borra.
- Hasta 400 filas y 1 MB por vez.

*Desde: v0.4.0 · Completar desde el mapa: v0.5.0*

### ADM-14 · Respaldar y restaurar

**Como** administrador **quiero** volver atrás un cambio **para** recuperarme de un error.

**Criterios de aceptación**

- Antes de cada cambio de Configuraciones o importación de locales se guarda un respaldo solo.
- Puedo descargarlo, restaurarlo o borrarlo, con confirmación.

**Reglas de negocio**

- Se ven los últimos 30. Si no se pudo guardar el respaldo de una importación, no se cambia nada.
- El catálogo de localidades no genera respaldo.

*Desde: v0.4.0*

## 13. App instalada y versiones (APP)

### APP-01 · Instalar TOQUE

**Como** persona que usa TOQUE **quiero** instalarla como app **para** abrirla desde el inicio del celular o la PC.

**Criterios de aceptación**

- La opción está en el ingreso, en Tu cuenta y en un aviso que se puede cerrar.
- En iPhone, o si el navegador no la ofrece, muestra los pasos.
- El ícono instalado trae atajos a Fechas y Buscar.

**Reglas de negocio**

- "Ahora no" oculta el aviso por 30 días.

*Desde: v0.1.5*

### APP-02 · Usar siempre la última versión

**Como** persona que usa TOQUE **quiero** enterarme de las versiones nuevas **para** no quedarme con una vieja.

**Criterios de aceptación**

- Si hay una versión nueva, aparece un aviso con Recargar.
- Al abrir con una copia vieja, se recarga sola si todavía no toqué nada.
- Tocando el número de versión veo la fecha y el Changelog.

**Reglas de negocio**

- Se consulta al abrir, al volver a la app y cada 30 minutos.

*Desde: v0.0.1 · Última: v0.6.0*

### APP-03 · Abrir sin conexión

**Como** persona que usa TOQUE **quiero** que la app abra sin internet **para** no ver un error del navegador.

**Criterios de aceptación**

- Sin red abre la copia guardada y avisa "Sin conexión".

**Reglas de negocio**

- Los datos (bandas, fechas y locales) necesitan conexión: no hay modo sin conexión completo.

*Desde: v0.1.5 · Última: v0.6.0*

## 14. Observaciones del relevamiento

Diferencias encontradas al leer el código y las reglas. **No se corrigió nada**: quedan para decidir. Salieron de la lectura; no se reprodujeron en la app publicada.

| ID | Qué pasa hoy | Historia | Prioridad sugerida |
|---|---|---|---|
| OBS-01 | **Borrar mi cuenta puede fallar.** Las reglas no dejan borrar una fecha propia que tiene otras bandas en la grilla, y la app intenta borrar todo junto. Si la banda organizó una fecha así (aunque ya haya pasado), se rechaza el borrado completo. | ING-10 | Alta |
| OBS-02 | **Tope de ticket.** La administración puede subirlo hasta $10.000.000, pero las reglas rechazan una fecha con ticket mayor a $90.000. | ADM-07, FEC-03 | Alta si se sube el tope |
| OBS-03 | **Zonas del equipo.** Las reglas aceptan hasta 6 zonas donde se presta el equipo. Con más de 6 zonas configuradas, una banda que marque 7 no podría guardar su perfil. Con las 5 de fábrica no ocurre. | MIB-09, ADM-08 | Media |
| OBS-04 | **Política de privacidad.** El texto dice que Invitad@ ve "la foto principal". La app también le muestra la Bio, el partido y la localidad, y las demás fotos Visibles. | ING-04, ING-09 | Media |
| OBS-05 | **Salir de la grilla.** Una banda sumada no puede bajarse y el organizador no puede quitarla; sólo queda cancelar la fecha (o que un administrador la quite). | FEC-07 | Media |
| OBS-06 | **Postularse fuera de Busco en.** Lo impide la app, pero no las reglas (ya anotado en `DESARROLLO-TECNICO.md`, F.1). | FEC-06 | Baja |

## 15. Fuera de alcance hoy

- Músicos libres en el modo real, y postulación de músicos a fechas.
- Avisos fuera de la app (push, email o WhatsApp automático).
- Mensajería interna: el contacto sigue por WhatsApp, Instagram o email.
- Publicación directa en Instagram.
- Más de una banda por cuenta, o más de una cuenta por banda.
