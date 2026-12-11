# v0.5.0 — Reproducibilidad y candidato a entrega

- Se conserva v0.4.3 y su esquema. Se añaden instalación y diagnóstico, lanzador con modo básico sin llamadas IA y modo completo con arranque de servicios y verificación real del webhook.
- Se fijan seis paquetes Python (incluidas dependencias transitivas), Python 3.13.5 como referencia y n8n 2.50.9 (versión observada en Windows). No se fijan los hashes de los modelos de Ollama; los tags pueden cambiar. LibreOffice y Ollama no están incluidos en el ZIP.
- GitHub Actions ejecuta la suite en Windows/Ubuntu con LibreOffice. La ejecución remota todavía no se ha realizado. El workflow de n8n requiere publicación manual inicial. No se exponen servicios fuera de loopback.
- Se actualizan README, matrices de requisitos, UML, informe y guion de cinco minutos. Las adendas y evidencias previas se conservan como historial.
- Pruebas: 49/49 en Linux/Python 3.13.5 con advertencias de recursos tratadas como error. Seis nuevas pruebas cubren tags de modelos, API, webhook correcto y no publicado, reutilización de servicios y modo básico offline. Los tests de IA simulan respuestas; no se ha probado Ollama/n8n real aquí. No se realizó instalación desde cero con red ni arranque de los .bat en Windows. Pendiente confirmación de CI y equipo real antes de v1.0.0.
