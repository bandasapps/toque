# TOQUE — BandaBuscaBanda

Web app para que bandas y artistas se anoten con pocos datos, publiquen fechas ("Se busca banda", "Grilla incompleta", "Próximo toque") y encuentren otras bandas con criterios coincidentes (géneros, zona, tipo de local, público, precio de ticket, arreglo, equipo y disponibilidad). Incluye la reputación de los locales según la experiencia de las bandas.

Logos y marcas: carpeta `marca/` (logo completo, palabra sola e ícono "q", en SVG y PNG).

**Estado:** prototipo. Ingreso con Google o email, Mi banda, Buscar, Músicos, Matches ("Me interesa") y Fechas con postulaciones (quien organiza puede editar su fecha y las bandas anotadas ven si cambió; cada banda define los géneros que busca por defecto en sus fechas y los ajusta en cada una; quien organiza puede cancelarla), **Mis fechas** (número en el ícono y caja con las fechas que la banda tiene por delante), un **Calendario** con colores según lo que la banda puede, aplicó o ya tiene confirmado, y Mejores locales (locales, reseñas e historial de cambios; cada fecha elige su local de la lista), Administración (reseñas reportadas, alta, edición y ocultamiento de locales, ocultar bandas, administradores, bandas precargadas y Configuraciones de tickets, Equipo, zonas con su alcance y aviso a la banda oculta), Reportar reseñas y el 1er filtro **Busco en** por zona (configurables; de fábrica CABA, Buenos Aires, La Plata, Rosario, Funes), con bandas reales en Firebase (proyecto propio); **Probar demo** recorre todo con datos de ejemplo que quedan en el navegador. En Android, Atrás vuelve a la pantalla anterior y pregunta antes de descartar algo o salir. Reglas de Firestore en `firestore.rules`. Ver `DESARROLLO.md`.

App: https://luchorcompartidos.github.io/toque/
