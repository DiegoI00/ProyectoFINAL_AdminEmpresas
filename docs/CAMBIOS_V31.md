# DGD-FLOW v0.3.1 — Adenda de documentación

Esta actualización puntual complementa el informe y los cinco UML de v0.3. No modifica el catálogo, motor regulatorio, plantillas, autenticación, flujo de guardado ni modalidad de despliegue. Los PDF principales mantienen la versión base; aplicar esta adenda al describir la versión final.

## Requerimientos adicionales
| ID | Requisito | Criterio de aceptación |
|---|---|---|
| RF-16 | Revalidar automáticamente las capturas después de la primera validación o guardado. | Al corregir un error, desaparece únicamente si el servidor deja de reportarlo. Los demás permanecen. La exportación se mantiene bloqueada hasta guardar los cambios. |
| RF-17 | Renombrar declaraciones guardadas. | Nombre interno persistente, visible en el panel y encabezado, localizable mediante búsqueda; no altera el número de declaración. |
| RF-18 | Renombrar versiones guardadas. | Cada versión tiene etiqueta editable; no genera otra versión, ni altera su contenido histórico. Solo el propietario puede modificarla. |

## Cambios de arquitectura y UML
- Casos de uso: ampliar Validar datos con revalidación automática; agregar Renombrar declaración y Renombrar versión como acciones del usuario autenticado propietario.
- Clases: `Repository.rename(ident, name, owner, version=None)` y atributo `name: str` en los registros de declaraciones y revisiones. `clean_name` valida etiquetas de 1 a 100 caracteres. `Repository.init` migra bases previas.
- Secuencia de validación: `input` → `changed()` → temporizador de 250 ms → `refreshValidation(false)` → `POST /api/validate` → `Validator.validate` y `demo_rules` → actualizar errores y advertencias. Se descartan respuestas obsoletas por secuencia y contexto del editor.
- Secuencia de renombrado: usuario → diálogo de nombre → `POST /api/declarations/{id}/name` o `POST /api/declarations/{id}/revisions/{version}/name` → comprobación de sesión y propietario → `Repository.rename` → SQLite → actualización de pantalla. No llama a `Repository.save`.
- Actividades: al corregir datos, regresar automáticamente a validación; una vez sin errores, confirmar manualmente y guardar. Renombrar es independiente del estado de la captura.
- Despliegue: sin cambios.

## Pruebas
24/24 pruebas automatizadas superadas en el entorno de desarrollo, incluidas persistencia de nombres, separación por propietario, entradas inválidas y migración de una base sin las columnas nuevas. Prueba de navegador Chromium mediante puente HTTP: revalidación de batería, permanencia de los errores no corregidos, confirmación manual, guardado, renombrado de operación y dos versiones, búsqueda, reapertura, caso marítimo y salida Word. No se comprobó directamente en el equipo Windows del usuario.

## Demostración
Tras cargar baterías aéreas, validar y cambiar a CAO; mostrar que permanecen DG-02 y BAT-02. Corregir evidencia y grupo; confirmar manualmente, guardar. Renombrar la operación y las versiones desde sus controles. Buscar por nombre en el panel. Utilizar etiquetas ficticias y no interpretar los resultados como conformidad regulatoria.
