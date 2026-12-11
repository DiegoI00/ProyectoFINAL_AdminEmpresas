# DGD-FLOW · v0.5.1 — candidato a entrega

**Document workspace:** aplicación local para preparar declaraciones aéreas y marítimas de mercancías peligrosas, con autenticación, control documental, historial, exportación Word/PDF y Copilot con IA local. El producto es un prototipo de SaaS; no constituye un sistema de certificación ni autorización de transporte. Utilizar únicamente datos ficticios.

**Equipo:** Campos Archundia Vania Aline · Ximena López Monroy · Martínez Santana Diego Maximiliano. Administración de Empresas de Software.

## 1. Inicio rápido (Windows)

Requisitos: Python **3.13.x** obligatorio (3.13.5 referencia de CI; 3.13.17 confirmado por el equipo en Windows); navegador moderno; Git si vas a clonar. Internet para instalar paquetes. Para PDF se necesita LibreOffice o Microsoft Word de escritorio; LibreOffice es el conversor de referencia. Para la IA opcional se necesita Ollama, Node.js 22 LTS, espacio para modelos (reserva al menos 10 GB), y recursos suficientes para inferencia. No se requiere GPU dedicada para el modo básico.

Instala Python desde https://www.python.org/downloads/ y LibreOffice desde https://www.libreoffice.org/download/download-libreoffice/ . Marca la opción de agregar Python al PATH. Abre una terminal nueva. Comprueba `py -3.13 --version`. El instalador rechaza otras versiones y solo instala paquetes binarios (sin compilación local).

```powershell
git clone https://github.com/DiegoI00/ProyectoFINAL_AdminEmpresas.git
cd ProyectoFINAL_AdminEmpresas
.\instalar.bat
.\iniciar.bat
```

Alternativa: descargar el ZIP de GitHub y extraerlo, ejecutar `instalar.bat` desde PowerShell. `iniciar.bat` inicia en modo básico y abre http://127.0.0.1:8000. Si el entorno aún no existe, el lanzador lo crea. El modo básico no llama a Ollama ni n8n, incluso si están abiertos; el Copilot devuelve ayuda local no generativa. No hay cuenta por defecto: selecciona Crear cuenta. SQLite se crea automáticamente en la raíz. No es necesario importar datos.

## 2. Inicio completo con IA (Windows)

**Solo la primera vez:**
1. Instala [Ollama](https://ollama.com/download/windows) y [Node.js 22 LTS](https://nodejs.org/). Abre una nueva terminal. Inicia Ollama desde el menú de Windows o con `ollama serve` si la API no responde.
2. Ejecuta `.\preparar_modelos.bat` (descarga `qwen3:8b` y `nomic-embed-text`).
3. Ejecuta `powershell -ExecutionPolicy Bypass -File .\iniciar_n8n.ps1`. El script instala/arranca n8n **2.50.9** por npm. Es la versión observada en el equipo de presentación; npm 2.x tiene advertencias de obsolescencia, no es una recomendación de producción.
4. Abre http://localhost:5678. Crea una cuenta local si se solicita. Importa `n8n/DGD_Copilot.json` desde archivo, guarda y publica/activa el workflow. No uses la URL de prueba. El workflow usa un Webhook POST y HTTP Request a Ollama. No tiene nodos Python.
5. Sin cerrar n8n, inicia la aplicación:

```powershell
.\INICIAR_DGD_FLOW.bat
```

**Los siguientes días:** basta con ejecutar `INICIAR_DGD_FLOW.bat` (o `iniciar_con_n8n.bat`). Reutiliza Ollama/n8n activos; si no responden, intenta iniciarlos en consolas independientes. Comprueba modelos y webhook mediante una pregunta ficticia. Si el webhook no responde, arranca con Ollama directo si está disponible; si no, queda ayuda local. En ese caso, publica el workflow y reinicia la aplicación para reintentar n8n. No descarga automáticamente los modelos. En el primer inicio de n8n, una descarga lenta puede superar la espera; espera a que el editor esté listo y vuelve a lanzar la aplicación. Si el puerto 8000 está ocupado, detén el servidor anterior. Cierra cada servicio iniciado con Ctrl+C; Ollama de escritorio puede permanecer en segundo plano.

Comprueba Copilot preguntando «¿Cómo consulto el historial?»; el indicador esperado es `n8n + Ollama · vectorial híbrida`. Si es `Ollama directo`, el webhook no se confirmó; si es `léxica`, no se obtuvieron embeddings; si es `Ayuda local (sin LLM)`, no hay generación. La respuesta del modelo puede ser incorrecta. Las herramientas no cambian capturas ni autorizan transportes.

## 3. Diagnóstico y reparación

```powershell
.\diagnostico.bat
.\diagnostico.bat --probe-webhook
```

El segundo comando hace una inferencia real ficticia. El diagnóstico verifica versiones Python, paquetes, conversor LibreOffice, API y modelos Ollama, npx, salud n8n y puerto del servidor. Si no se detecta LibreOffice, Word puede ser alternativa pero el diagnóstico no certifica su disponibilidad. Para reinstalar dependencias ejecuta `instalar.bat`; no toca SQLite. Si `.venv` no usa Python 3.13.x, detén la aplicación, mueve `.venv` fuera del repositorio a una ruta de respaldo que no exista, instala Python 3.13.x y vuelve a ejecutar `instalar.bat`. No borres `data.sqlite3`.

Para usar otro modelo por recursos limitados, el lanzamiento manual admite `DGD_CHAT_MODEL` y `DGD_EMBED_MODEL`; el lanzador automático usa los modelos de referencia. Consulta [guía IA](docs/GUIA_IA.md).

## 4. Linux / macOS (manual)

Python 3.13.5 y LibreOffice disponible en PATH (Ubuntu: `sudo apt install libreoffice-writer`; macOS: añade `soffice` al PATH). Instalación base:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python launcher.py --basic
```

Diagnóstico: `python launcher.py --diagnose`. Con Ollama y Node/npx instalados y el workflow importado/publicado, `python launcher.py` intenta iniciar servicios locales; alternativa manual `DGD_N8N_WEBHOOK=http://127.0.0.1:5678/webhook/dgd-copilot python app.py`. Linux probado en las pruebas del backend; macOS no verificado. Para cerrar los servicios iniciados en terminales independientes, detén sus procesos de manera normal; el lanzador no mata servicios preexistentes.

## 5. Pruebas y evaluación

```powershell
.venv\Scripts\python.exe -W error::ResourceWarning -m unittest discover -s tests -v
```

Resultado de referencia v0.5.0: **49 pruebas correctas en Linux/Python 3.13.5**, con conversiones reales LibreOffice y respuestas de IA simuladas. El registro está en `evidencias/pruebas_v50.txt`. El equipo confirmó la instalación y funcionamiento de v0.5.0 en Windows con Python 3.13.17. v0.5.1 añade dos pruebas de versión (51 en total, superadas en Linux; `evidencias/pruebas_v51.txt`); falta confirmar este parche y la CI en Windows. La CI se ejecuta en Windows y Ubuntu al hacer push a main o un pull request; no instala modelos ni n8n. Ver [Actions](https://github.com/DiegoI00/ProyectoFINAL_AdminEmpresas/actions). Las pruebas de navegador son opcionales: ver scripts `tests/browser_*.py` y adendas históricas; requieren Playwright/Chromium, no incluidos en la instalación básica.

Para una evaluación rápida: crea una cuenta ficticia, carga el ejemplo de baterías aéreas, valida, revisa los campos destacados y usa «Ir al campo». Corrige exclusivamente el caso ficticio conforme al guion, guarda y descarga Word/PDF. Abre historial; registra otra cuenta para comprobar aislamiento. Consulta Copilot y verifica su indicador. [Guion de video y checklist](docs/GUIA_ENTREGA.md).

## 6. Estructura

| Ruta | Función |
|---|---|
| `app.py`, `auth.py` | API HTTP, persistencia, sesiones y control por propietario |
| `rules.py` | Catálogo de 11 referencias y controles parciales |
| `static/` | Interfaz HTML/CSS/JS y Copilot |
| `schema.sql` | Creación de tablas; `Repository.init()` migra owner_id y name |
| `air_export.py`, `word_export.py`, `pdf_export.py`, `templates/` | Word y conversión local a PDF |
| `copilot.py`, `knowledge/`, `n8n/` | Agente de solo lectura, RAG y pasarela opcional |
| `launcher.py`, `*.bat`, `iniciar_n8n.ps1` | Instalación, arranque y diagnóstico |
| `tests/`, `.github/workflows/tests.yml` | Suite y CI Windows/Linux |
| `docs/`, `evidencias/` | Informe, UML, guías, matrices y resultados |

Arquitectura: navegador → Python/SQLite, y de forma opcional Python → n8n → Ollama (chat) y Python → Ollama (embeddings); si n8n falla se intenta chat directo. El agente se implementa en Python, no en un nodo AI Agent de n8n. El RAG recupera tres fragmentos de un corpus Markdown mediante similitud coseno 70% + léxica 30%, con respaldo léxico. Las tres herramientas son de solo lectura.

## 7. Seguridad y datos

No subir `.venv`, `data.sqlite3`, respaldos, contraseñas, tokens ni configuraciones locales de n8n. Mantén servicios en loopback, sin túneles. Cada instalación tiene sus propias cuentas; no hay servidor central. Para respaldar la base, detén la aplicación y copia el archivo fuera del repositorio. Contraseñas con PBKDF2-SHA256 y sal; sesión de 8 h. No incluye HTTPS, MFA, recuperación de contraseña o límites de intentos. El webhook local no tiene autenticación propia. Los archivos son borradores sin firma, sujetos a revisión profesional. No cubre toda la reglamentación ni clasificación, cantidades, exenciones, segregación, variaciones o aceptación. No usar para embarques reales.

## 8. Documentación y entrega

- [Informe consolidado](docs/final/DGD_FLOW_Informe_v50.pdf) y [UML editable](docs/UML.md).
- [Requerimientos funcionales](docs/final/requerimientos_funcionales.csv) y [no funcionales](docs/final/requerimientos_no_funcionales.csv).
- [Guion y publicación final](docs/GUIA_ENTREGA.md).
- [Cambios v0.5.1](docs/CAMBIOS_V51.md), [v0.5.0](docs/CAMBIOS_V50.md) y adendas anteriores.
- Evidencias: `evidencias/v41_login.png`, `v41_register.png`, `v43_validacion.png`, `v43_errores_restantes.png`, `exportaciones/`, pruebas de cada versión.

Roles de trabajo propuestos para ratificación del equipo: Vania (investigación/requisitos), Ximena (UX, documentación y demo), Diego (integración, pruebas y publicación). El historial de commits refleja las aportaciones reales desde que se creó el repositorio. La etiqueta final `v1.0.0` debe publicarse después de validar en el equipo de exposición y en GitHub Actions. Si el repositorio es privado, invitar al docente.
