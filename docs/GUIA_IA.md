# Guía rápida de instalación y demostración IA

Para v0.5.0 consulta primero el README y `INICIAR_DGD_FLOW.bat`. Esta guía describe también el procedimiento manual para diagnosticar o usar otros modelos.

## 1. Ejecutar DGD-FLOW sin IA
Detén la versión anterior, respalda `data.sqlite3` y copia ese archivo a la nueva carpeta si deseas conservar tus cuentas/operaciones. Instala dependencias como antes y ejecuta `iniciar.bat` o `python app.py` desde el entorno virtual. Abre http://127.0.0.1:8000. Pulsa Copilot AI. Sin Ollama, se verá Ayuda local (sin LLM), no cuenta como demostración de IA generativa.

## 2. Ollama directo (prueba primero este camino)
1. Instala Ollama para Windows desde https://ollama.com/download/windows. Ábrelo; si el servicio no está ejecutándose, inicia `ollama serve` en otra terminal. No lo expongas a la red.
2. Ejecuta `preparar_modelos.bat` o en PowerShell:
   ```powershell
   ollama pull qwen3:8b
   ollama pull nomic-embed-text
   ollama list
   ```
   El modelo conversacional publicado ocupa ~5.2 GB y el de embeddings ~274 MB; reserva espacio adicional. Descarga una vez con internet. Opcional si falta memoria: `ollama pull qwen3:4b` y `$env:DGD_CHAT_MODEL = 'qwen3:4b'` en la terminal donde iniciarás la app.
3. Comprueba Ollama:
   ```powershell
   Invoke-RestMethod http://127.0.0.1:11434/api/tags
   ```
4. Ejecuta `python app.py` desde el entorno virtual (sin `DGD_N8N_WEBHOOK` ni `DGD_LOCAL_ONLY`; `iniciar.bat` ahora desactiva IA). Abre el chat y pregunta «¿Qué diferencia hay entre masa bruta y neta?». Debe aparecer `Ollama directo · vectorial híbrida`. Si aparece `léxica`, falta el modelo de embeddings o su API falló; revisa `ollama list`. Si aparece `Ayuda local (sin LLM)`, revisa que Ollama esté iniciado y que `qwen3:8b` exista. El primer turno puede ser más lento por la carga de modelos.

## 3. n8n (automatización visual)
Usa Node.js 22 LTS (https://nodejs.org/); n8n 2.50.9 por npm. Ejecuta desde PowerShell en la carpeta del proyecto:
```powershell
$env:N8N_LISTEN_ADDRESS = '127.0.0.1'
$env:N8N_HOST = 'localhost'
$env:N8N_PORT = '5678'
$env:N8N_SECURE_COOKIE = 'false'
$env:N8N_DIAGNOSTICS_ENABLED = 'false'
npx.cmd --yes n8n@2.50.9
```
El script `iniciar_n8n.ps1` hace lo mismo y desactiva el guardado de ejecuciones correctas/fallidas por configuración. No uses túneles. Abre http://localhost:5678, completa la creación de cuenta local de n8n si te la pide, crea un workflow e importa desde archivo `n8n/DGD_Copilot.json`. Comprueba que el Webhook sea POST, path `dgd-copilot`, responda con el último nodo, y HTTP Request apunte a `http://127.0.0.1:11434/api/chat`, con JSON `={{ JSON.stringify($json.body) }}`. Mantén n8n y Ollama corriendo.

Guarda y publica/activa el workflow. Copia la Production URL del Webhook, que debe ser `http://localhost:5678/webhook/dgd-copilot` o equivalente loopback. No uses la URL de prueba para la exposición; solo funciona mientras el nodo escucha. El workflow no usa un nodo AI Agent; orquesta el transporte de peticiones al modelo. El agente de herramientas corre en Python. Para evitar retener preguntas, mantén deshabilitado el guardado de datos de ejecución; puedes habilitarlo temporalmente para una prueba con datos ficticios y deshabilitarlo después.

Detén DGD-FLOW (Ctrl+C) e inicia `iniciar_con_n8n.bat` o ejecuta en PowerShell:
```powershell
$env:DGD_N8N_WEBHOOK = 'http://127.0.0.1:5678/webhook/dgd-copilot'
.venv\Scripts\python.exe app.py
```
La etiqueta debe indicar `n8n + Ollama`. Si indica `Ollama directo`, el webhook falló y se usó el modelo directamente: comprueba URL, publicación del workflow, Ollama y el nodo HTTP Request. No presentes n8n como probado si la etiqueta no lo confirma. El modo alternativo directo no necesita n8n. La configuración propuesta es n8n nativo en Windows; si usas Docker la dirección de Ollama debe adaptarse y verificarse por separado.

## 4. Prueba de exposición
- En una captura de prueba de baterías, pulsa Validar datos y abre Copilot. Activa Compartir controles de la captura. Pregunta «¿Qué errores quedan en mi captura?». Compara los códigos reales con Control documental. Abre Fuentes recuperadas y herramientas. El asistente solo explica, no corrige datos técnicos.
- Corrige un dato del caso ficticio según el guion de la versión anterior. Pregunta de nuevo y compara el número de errores; los extractos del manual pueden mencionar códigos que no son errores actuales. Muestra que la descarga permanece controlada por el motor y requiere guardar.
- Pregunta «¿Cómo cambio el nombre de una versión?» y luego «¿Y eso crea una nueva versión?». Comprueba memoria y fuente.
- Pregunta «¿Qué información de referencia tiene el catálogo para UN3164?». Muestra `consultar_catalogo`. No afirmes que determina exenciones ni que clasifica un artículo real.
- Muestra la ruta `n8n + Ollama` y el workflow publicado. Cierra Copilot, guarda y exporta una declaración de demostración. Si falla Ollama, el sistema sigue disponible, pero explica que el modo local es no generativo.

## 5. Video (máximo 5 min)
0:00–0:30 problema y modelo SaaS (Vania); 0:30–1:00 login y captura (Diego); 1:00–2:10 errores, Copilot, RAG, fuentes y herramientas (Diego); 2:10–3:00 corrección, guardado, historial y exportación aérea (Ximena); 3:00–3:40 marítimo y Word/PDF (Ximena); 3:40–4:25 workflow n8n, arquitectura híbrida y límites (Diego); 4:25–4:50 conclusiones (Vania). Reparto propuesto; adaptar a participantes reales. Captura evidencia de Ollama y n8n funcionando en tu equipo.
