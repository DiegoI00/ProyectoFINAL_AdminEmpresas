# DGD-FLOW v0.4 | Copilot académico

Complemento de la documentación v0.3 y v0.3.1. La arquitectura base, el catálogo, las plantillas, las cuentas y la persistencia se mantienen. No hay migración adicional de SQLite. La IA se usa como soporte de solo lectura, no como autoridad regulatoria.

## Implementación y alcance
- Chat flotante en el panel y editor. Memoria temporal en JavaScript: últimos ocho mensajes, sin persistencia de conversaciones en SQLite; se limpia al cambiar de operación, cerrar sesión o pulsar Nueva conversación. El usuario puede activar/desactivar el envío de los controles de la captura.
- POST `/api/copilot` requiere sesión; valida la captura que el usuario envía explícitamente, no busca declaraciones en el repositorio. Envía al modelo solo modalidad, errores y advertencias de esa captura, no nombres, domicilios ni credenciales. Las preguntas escritas por el usuario se envían tal cual al servicio local: usar datos ficticios.
- RAG: tres archivos Markdown propios, 16 fragmentos por encabezado. El backend pide embeddings a Ollama (`nomic-embed-text`), conserva los vectores de documentos en memoria y combina similitud coseno (70%) con coincidencia léxica (30%). Recupera tres fragmentos. Sin embeddings utiliza recuperación léxica, identificada en pantalla. No se necesita ChromaDB para el tamaño del corpus; no se afirma haberlo instalado.
- Agente: Qwen3 8B mediante `/api/chat`. Se le ofrecen tres funciones de solo lectura: `consultar_catalogo`, `revisar_captura`, `buscar_documentacion`. Python ejecuta solo funciones permitidas, incorpora el resultado como mensaje de herramienta y limita las rondas. Para una consulta UN explícita y una captura compartida se hace además consulta determinista previa. Las fuentes recuperadas y herramientas ejecutadas se muestran en la UI (no implican que el modelo haya citado fielmente cada fuente).
- n8n: workflow `n8n/DGD_Copilot.json` con Webhook POST y HTTP Request hacia Ollama. Devuelve la respuesta del modelo; el bucle de herramientas, RAG y memoria se implementa en Python, no en un nodo AI Agent de n8n. Activación opcional por variable `DGD_N8N_WEBHOOK`. Si falla, se intenta Ollama directo; si falla el modelo, se muestran extractos y controles sin generación. El indicador muestra la ruta que realmente respondió.
- Sin llaves API ni dependencia de red externa durante la operación una vez descargados los modelos y n8n. La app y los servicios se deben limitar a localhost. No exponer el webhook ni Ollama mediante túneles, Internet o una red compartida. El webhook local no tiene autenticación propia y no es apto para producción. No usar datos confidenciales.
- La IA no tiene herramientas de escritura, exportación, firma, clasificación ni autorización. La exportación sigue condicionada por el motor determinista y el guardado. El texto generado puede contener errores; revisión profesional obligatoria. El corpus es material académico propio, no una reproducción licenciada de IATA o IMDG.

## Requerimientos añadidos
RF-19 Chat conversacional autenticado con memoria temporal y reinicio.
RF-20 Recuperación documental híbrida con identificación de fragmentos y modo léxico alternativo.
RF-21 Consultar catálogo y resultados reales del motor mediante herramientas de solo lectura, con autorización explícita para la captura.
RF-22 Integrar n8n como pasarela opcional al modelo local y mostrar ruta real de respuesta.
RF-23 Degradar a ayuda documental no generativa cuando el modelo no está disponible.
RNF-11 Minimización de datos, servicios en loopback y sin persistencia de chat por la aplicación.
RNF-12 Disponibilidad del flujo convencional independiente de IA, límites de consultas y funciones permitidas.

## Arquitectura y UML
```mermaid
flowchart LR
  U[Usuario autenticado] --> UI[Web / Copilot]
  UI -->|POST /api/copilot| A[Handler Python]
  A -->|captura autorizada| V[Validator + rules.py]
  A --> C[copilot.py]
  V --> C
  C --> K[knowledge/*.md]
  C -->|embeddings| O[Ollama local]
  C -->|chat opcional| N[n8n webhook]
  N --> O
  C -->|chat directo alternativo| O
  C -->|herramientas permitidas| V
  C -->|consulta| G[CATALOG]
  C --> UI
```
```mermaid
sequenceDiagram
  actor U as Usuario
  participant W as Web
  participant P as Backend / Copilot
  participant R as Motor / corpus
  participant N as n8n opcional
  participant O as Ollama
  U->>W: Pregunta y permiso opcional
  W->>P: Pregunta, memoria y captura opcional
  P->>R: Validar y recuperar conocimiento
  P->>O: Embeddings
  alt n8n configurado
    P->>N: Mensajes + herramientas
    N->>O: Chat
    O-->>N: Texto o llamada
    N-->>P: Resultado
  else directo
    P->>O: Chat
    O-->>P: Texto o llamada
  end
  opt llamada permitida
    P->>R: Consultar herramienta
    P->>O: Resultado vía ruta configurada
    O-->>P: Respuesta
  end
  P-->>W: Respuesta, fuentes y ruta
  W-->>U: Mostrar sin alterar DGD
```
Casos de uso nuevos: abrir Copilot, preguntar, compartir controles, consultar fuentes y reiniciar conversación. Componentes nuevos: `copilot.py`, `knowledge/`, `static/copilot.js`, `static/copilot.css`, workflow JSON. Despliegue: navegador y Python en localhost 8000, Ollama 11434, n8n opcional 5678; SQLite permanece bajo control exclusivo de Python. La secuencia y componentes complementan los cinco UML base, no cambian la entidad de declaraciones/revisiones.

## Pruebas y evidencia
33 pruebas automatizadas (24 previas + 9 nuevas) superadas, con simulación de respuestas del modelo/embeddings/webhook en las pruebas de IA. Chromium con puente HTTP y caída de modelo simulada: login, chat, permiso, revisión de errores actuales, corrección de una captura y limpieza de sesión. Evidencia `evidencias/v4_copilot_fallback.png`, `pruebas_v4.txt`, `browser_v4.txt`.
No se instalaron modelos ni n8n en el entorno de construcción. La generación real, calidad de las respuestas, importación/publicación del workflow y ruta webhook deben comprobarse en el equipo de presentación. No se reportan métricas de rendimiento del LLM ni un piloto comercial ficticio.

## Referencias técnicas
- Ollama Chat API: https://docs.ollama.com/api/chat
- Embeddings: https://docs.ollama.com/api/embed
- Tool calling: https://docs.ollama.com/capabilities/tool-calling
- n8n Webhook: https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/
- n8n npm: https://docs.n8n.io/hosting/installation/npm/
- Modelo Qwen3: https://ollama.com/library/qwen3
- Nomic: https://ollama.com/library/nomic-embed-text
