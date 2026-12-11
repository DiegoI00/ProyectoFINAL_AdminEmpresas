# Guion de demostración y entrega final

## Preparación (antes de grabar)
- Ejecutar `instalar.bat` y `INICIAR_DGD_FLOW.bat`. Comprobar Copilot con una pregunta ficticia, indicador n8n + Ollama y recuperación híbrida. Preparar dos cuentas ficticias (sin mostrar contraseñas) y un PDF marítimo ficticio guardado. Dejar LibreOffice disponible. No usar datos reales ni documentos firmados.
- Ejecutar las 49 pruebas; comprobar Actions de Windows y Ubuntu tras subir el código. No presentar los tests simulados como verificación de la calidad del modelo.

## Guion máximo 5:00 (objetivo 4:50)
| Tiempo | Participante propuesto | Acción y frase sugerida |
|---|---|---|
| 0:00–0:30 | Vania | «DGD-FLOW centraliza la preparación de declaraciones para agentes de carga y PyMEs. Nuestra propuesta busca disminuir recapturas y facilitar la revisión documental». Mostrar portada/dashboard. |
| 0:30–0:55 | Diego | «Cada operador se registra e inicia sesión en un espacio independiente». Mostrar registro/login y lista; no mostrar contraseña. |
| 0:55–1:40 | Diego | Cargar ejemplo aéreo de baterías, pulsar Validar, señalar los tres errores. Pulsar BAT-03, mostrar que el selector se resalta. «El motor identifica el campo y las advertencias son distintas de los bloqueos». |
| 1:40–2:25 | Diego | Abrir Copilot, habilitar Compartir controles de la captura, preguntar «¿Qué errores quedan en mi captura?». Mostrar fuentes y herramientas e indicador de ruta. «El agente usa RAG, recupera el manual y consulta controles sin editar los datos». |
| 2:25–3:05 | Ximena | Solo para el caso ficticio de prueba, cambiar PAX→CAO, grupo→N/A y evidencia→yes. Explicar que en operación real los datos requerirían documentación. Guardar, renombrar operación y mostrar Word/PDF. |
| 3:05–3:35 | Ximena | Abrir ejemplo marítimo previamente guardado; mostrar campos específicos, historial y PDF/Word. «La salida usa la plantilla de la modalidad». |
| 3:35–4:15 | Diego | Mostrar n8n con Webhook y HTTP Request, explicar que Python implementa agente/RAG y Ollama hace inferencia. Mostrar Actions (solo si los resultados existen). |
| 4:15–4:50 | Vania | «El prototipo opera localmente; el SaaS comercial, las reglas integrales y la seguridad de producción quedan fuera del alcance. Los documentos son borradores sin firma». Cerrar con propuesta de valor. |

Reparto propuesto: ajustarlo a las aportaciones reales. Si la inferencia demora, graba segmentos y edita los tiempos sin simular una respuesta. Si n8n falla, identifica honestamente la ruta directa o la ayuda local y repite la prueba con el workflow publicado. El video previo no sustituye la grabación final de esta versión.

## Publicar la versión final (después de aprobar las pruebas)
1. Revisar `git status` y `git diff --stat`, ejecutar pruebas, comprobar que no se incluyan bases, backups o datos personales. Subir el candidato v0.5.0 mediante commit real. Si se cambia código o documentación, ejecutar pruebas nuevamente.
2. En GitHub → Actions, comprobar ambos trabajos. Un fallo de CI requiere corrección y nuevo commit, no ignorarlo. En repositorio privado, invitar docente y equipo.
3. Una vez verificado, cambiar etiquetas de versión en README e interfaz de v0.5.0 a v1.0.0 (el informe describe el candidato validado; añadir una nota de cierre con resultados reales), guardar los cambios, commit y push. Comprobar Actions de ese commit. Ejecutar `git tag -a v1.0.0 -m "DGD-FLOW Academic Release"` y `git push origin v1.0.0`.
4. GitHub → Releases → Draft a new release → seleccionar tag v1.0.0 → título DGD-FLOW v1.0.0 → descripción de funciones, requisitos y pruebas → publicar. GitHub adjunta automáticamente el código fuente. No mover la etiqueta si se descubre un error; publicar una nueva versión.
5. Ejecutar `git rev-parse HEAD` y `git rev-parse v1.0.0^{commit}` (PowerShell: `git rev-parse 'v1.0.0^{commit}'`); deben identificar el mismo commit si no hay modificaciones posteriores. Registrar hash en la entrega académica, no dentro del commit que se identifica (cambiar el archivo cambiaría el hash).

## Datos para entregar
Repositorio: https://github.com/DiegoI00/ProyectoFINAL_AdminEmpresas
Etiqueta final: v1.0.0 (pendiente de publicación)
Hash: obtener del tag final con el comando anterior
PDF: docs/final/DGD_FLOW_Informe_v50.pdf (completar grupo/fecha, verificar datos y actualizar estado antes de entrega)
Video: grabación final de máximo cinco minutos; subir por el canal indicado por el docente.

Para editar la portada de forma reproducible instala Graphviz (solo para generar el informe, no para ejecutar DGD-FLOW), comprueba que `dot` esté en PATH y ejecuta:

```powershell
.venv\Scripts\python.exe docs/generar_informe.py --grupo "GRUPO_REAL" --fecha "FECHA_REAL" --nota-cierre "Resultados de las verificaciones reales del equipo"
```

El generador utiliza el mismo ReportLab instalado para la aplicación. Revisa visualmente el PDF regenerado. La nota de cierre no modifica el hash del tag; registra el hash por separado después del commit final.
