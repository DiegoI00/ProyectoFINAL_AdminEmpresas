# DGD-FLOW v0.4.3 — Control documental

- Los errores se identifican por campo, mercancía (cuando aplica) y código de regla. Al seleccionar una tarjeta del panel, se desplaza el formulario y se enfoca el control correspondiente. Los campos con errores tienen borde rojo, mensaje local y atributos de accesibilidad; las advertencias no se convierten en errores.
- BAT-03 apunta al selector global `aircraft` y conserva `item_index` para identificar la mercancía que origina la incompatibilidad. DG-02 y BAT-02 apuntan a grupo de embalaje y evidencia UN 38.3 de la fila correspondiente. La Clase 7 en riesgo subsidiario apunta a ese campo.
- Los controles se actualizan después de la primera validación. Las exportaciones siguen exigiendo una captura guardada sin errores; no se modificaron las condiciones de las reglas ni el aislamiento de las cuentas.
- Se retiraron las leyendas de entorno académico y se ajustó el lenguaje del panel y Copilot. Los ejemplos siguen identificados como datos ficticios. Se mantiene una nota discreta de revisión profesional y los documentos siguen siendo borradores sin firma. El alcance no incluye verificación completa de límites de cantidad, embalaje real, excepciones, segregación, variaciones, aceptación ni clasificación de productos reales. No es una autorización de transporte.
- No cambia la base de datos ni la configuración de Ollama o n8n. Aplicar sobre v0.4.2.

## Pruebas

`python -m unittest discover -s tests -v`: 43 pruebas (39 anteriores + 4 regresiones). Verificación en Linux/Python 3.13.5. Prueba Chromium mediante puente HTTP con el servidor real: navegación a BAT-03, resaltado de los tres campos, eliminación incremental de errores, guardado, bloqueo/desbloqueo de exportación, historial y descarga Word. El modelo generativo y Windows no se volvieron a probar en este entorno.
