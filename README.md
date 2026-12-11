# DGD-FLOW

**Plataforma de preparación y control documental de declaraciones de mercancías peligrosas.**

DGD-FLOW centraliza la captura de declaraciones aéreas y marítimas, identifica inconsistencias mediante reglas de referencia, mantiene un historial por usuario y genera documentos Word y PDF. Integra un asistente conversacional con IA local, recuperación de conocimiento (RAG), herramientas de consulta y una pasarela de automatización mediante n8n.

**Asignatura:** Administración de Empresas de Software · **Semestre:** 2027-1

**Equipo:** Campos Archundia Vania Aline · Ximena López Monroy · Martínez Santana Diego Maximiliano.

[Repositorio](https://github.com/DiegoI00/ProyectoFINAL_AdminEmpresas) · [Pruebas automáticas](https://github.com/DiegoI00/ProyectoFINAL_AdminEmpresas/actions) · [Guía de IA](docs/GUIA_IA.md) · [Diagramas UML](docs/UML.md)

> Alcance: prototipo funcional ejecutado localmente. Los controles son parciales y los documentos exportados son borradores sin firma; no certifican cumplimiento ni autorizan el transporte. Utilizar únicamente datos ficticios.

## Índice

1. [Funcionalidades](#1-funcionalidades)
2. [Requisitos previos](#2-requisitos-previos)
3. [Instalación base en Windows](#3-instalación-base-en-windows)
4. [Configuración completa de IA y n8n](#4-configuración-completa-de-ia-y-n8n)
5. [Arranque cotidiano y cierre](#5-arranque-cotidiano-y-cierre)
6. [Demostración del sistema](#6-demostración-del-sistema)
7. [Diagnóstico y solución de problemas](#7-diagnóstico-y-solución-de-problemas)
8. [Linux y macOS](#8-linux-y-macos)
9. [Arquitectura y configuración avanzada](#9-arquitectura-y-configuración-avanzada)
10. [Pruebas y reproducibilidad](#10-pruebas-y-reproducibilidad)
11. [Estructura del repositorio](#11-estructura-del-repositorio)
12. [Equipo, documentación y entrega](#12-equipo-documentación-y-entrega)

## 1. Funcionalidades

- Registro, inicio y cierre de sesión, con cuentas persistentes e independientes.
- Captura de declaraciones aéreas y marítimas y catálogo de 11 referencias de mercancías peligrosas.
- Validación documental, identificación del campo afectado, navegación al error y bloqueo de exportación ante inconsistencias.
- Guardado, historial de revisiones y nombres personalizados de operaciones/versiones.
- Exportación local a Word y PDF utilizando las plantillas correspondientes.
- Copilot: conversación con memoria de contexto, RAG sobre conocimiento local y herramientas de consulta de solo lectura.
- Integración opcional con Ollama y n8n; funcionamiento alternativo sin modelo generativo.
- Instalación automatizada, diagnóstico y pruebas continuas en Windows y Ubuntu.

## 2. Requisitos previos

La ruta de instalación recomendada es **Windows con Python 3.13 de 64 bits**. No es necesario instalar PyCharm ni tener una GPU dedicada para ejecutar el modo básico.

| Componente | Modo básico | Modo completo con IA | Obtención |
|---|---|---|---|
| Python 3.13.x | Obligatorio | Obligatorio | [Python para Windows](https://www.python.org/downloads/windows/) |
| Navegador moderno | Obligatorio | Obligatorio | Edge, Chrome, Firefox u otro compatible |
| Git | Para clonar | Para clonar | [Git para Windows](https://git-scm.com/download/win) |
| LibreOffice | Para exportar PDF | Para exportar PDF | [LibreOffice](https://www.libreoffice.org/download/download-libreoffice/) |
| Ollama | No | Sí | [Ollama para Windows](https://ollama.com/download/windows) |
| Node.js 22 LTS | No | Sí, para n8n | [Node.js](https://nodejs.org/) |
| n8n 2.50.9 | No | Sí, para la integración n8n | Se instala mediante el script incluido |
| Modelos Qwen3 8B y Nomic Embed Text | No | Sí | Se descargan mediante Ollama |

- Si no se desea usar Git, se puede descargar el ZIP del repositorio desde **Code → Download ZIP** y extraerlo. En un repositorio privado se requiere acceso autorizado.
- Para PDF, LibreOffice es la opción probada en CI. Microsoft Word de escritorio puede actuar como alternativa en Windows; no es necesario comprar Word si se instala LibreOffice.
- Se requiere conexión a Internet durante la instalación de paquetes, n8n y modelos. Después, el funcionamiento habitual es local.
- Para IA, reservar al menos 10 GB de disco libre para modelos y archivos asociados. El rendimiento depende de la RAM, CPU y GPU disponibles; una GPU compatible acelera la inferencia. Si el equipo no tiene recursos suficientes, consultar la opción de modelo pequeño de la sección 9.
- No se necesita una clave de OpenAI, una suscripción a un proveedor de IA ni una base de datos externa.
- Python 3.15 no es compatible con la instalación fijada: se observó un fallo al compilar `lxml`. El instalador exige Python 3.13.x.

### Modos de ejecución

| Modo | Lanzamiento | Resultado |
|---|---|---|
| Básico | `iniciar.bat` | Plataforma completa sin generación de IA; Copilot ofrece ayuda documental local. |
| Completo | `INICIAR_DGD_FLOW.bat` | Intenta integrar n8n y Ollama; si falla el webhook, recurre a Ollama directo. |
| Manual | `app.py` desde `.venv` | Permite personalizar los modelos y las variables de entorno. |

## 3. Instalación base en Windows

### Paso 1. Instalar herramientas

Instalar Python 3.13, Git (si se usará `git clone`) y LibreOffice desde los enlaces anteriores. Para Python, también se puede usar PowerShell:

```powershell
winget install --id Python.Python.3.13 -e
```

Abrir una nueva ventana de PowerShell después de instalar. Verificar:

```powershell
py -3.13 --version
git --version
```

El primero debe indicar `Python 3.13.x`. Si se usó el ZIP, Git no es indispensable. No es necesario desinstalar otras versiones de Python.

### Paso 2. Descargar el proyecto

```powershell
cd $HOME\Downloads
git clone https://github.com/DiegoI00/ProyectoFINAL_AdminEmpresas.git
cd ProyectoFINAL_AdminEmpresas
```

Si se descargó el ZIP, abrir PowerShell en la carpeta extraída que contiene `app.py`, `requirements.txt` e `instalar.bat`. Ejecutar todos los comandos posteriores desde esa carpeta, salvo cuando se indique otra cosa. Si GitHub solicita autenticación, usar una cuenta con acceso al repositorio.

### Paso 3. Instalar dependencias

```powershell
.\instalar.bat
```

El script detecta Python 3.13, crea `.venv` si no existe, instala los paquetes fijados mediante archivos binarios y comprueba las dependencias. No modifica la base de datos.

Comprobar:

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip check
```

Resultado esperado: Python 3.13.x y `No broken requirements found.`

### Paso 4. Primera ejecución sin IA

```powershell
.\iniciar.bat
```

Abrir [http://127.0.0.1:8000](http://127.0.0.1:8000) si el navegador no se abre automáticamente. Seleccionar **Crear cuenta** y registrar un usuario ficticio con contraseña de al menos ocho caracteres y confirmación. No existe una cuenta predeterminada.

SQLite crea `data.sqlite3` automáticamente en la raíz, a partir de `schema.sql` y la inicialización de `Repository`. Las cuentas y declaraciones quedan guardadas localmente; no se requiere instalar un servidor de base de datos ni importar datos.

Este modo permite comprobar la plataforma antes de instalar la IA. Si se va a continuar con el modo completo, detener la aplicación con `Ctrl+C` en su terminal para liberar el puerto 8000.

## 4. Configuración completa de IA y n8n

Los pasos 4.1–4.4 se realizan **una sola vez por computadora/perfil local de n8n**. Posteriormente se utiliza el lanzador automático.

### 4.1. Instalar y comprobar Ollama

1. Descargar e instalar [Ollama para Windows](https://ollama.com/download/windows).
2. Abrir Ollama desde el menú Inicio y abrir una nueva terminal PowerShell.
3. Comprobar su API local:

```powershell
ollama --version
Invoke-RestMethod http://127.0.0.1:11434/api/tags
```

Si la API no responde, ejecutar en una terminal aparte:

```powershell
ollama serve
```

Mantener esa terminal abierta. Si informa que el puerto está ocupado pero la API responde, normalmente ya existe una instancia de Ollama activa; no abrir una segunda.

### 4.2. Descargar los dos modelos

Desde la carpeta del proyecto, con Ollama activo:

```powershell
.\preparar_modelos.bat
```

Alternativamente:

```powershell
ollama pull qwen3:8b
ollama pull nomic-embed-text
ollama list
```

| Modelo | Función |
|---|---|
| `qwen3:8b` | Generación de respuestas y llamadas a herramientas |
| `nomic-embed-text` | Embeddings para la búsqueda semántica del RAG |

La descarga puede ocupar varios GB. No se repite cada vez que se inicia la plataforma. El nombre de embeddings puede aparecer como `nomic-embed-text:latest`.

### 4.3. Instalar Node.js e iniciar n8n

Instalar Node.js 22 LTS desde [nodejs.org](https://nodejs.org/). Abrir una terminal nueva y comprobar:

```powershell
node --version
npm.cmd --version
npx.cmd --version
```

Desde la raíz del proyecto, iniciar n8n en una terminal independiente:

```powershell
powershell -ExecutionPolicy Bypass -File .\iniciar_n8n.ps1
```

El script utiliza `npx.cmd --yes n8n@2.50.9`, configura el servicio para escuchar únicamente en loopback y no requiere instalar n8n globalmente. El parámetro de ejecución de PowerShell solo afecta al proceso invocado.

La primera ejecución puede descargar paquetes. Cuando aparezca `n8n ready` y `Editor is now accessible`, abrir [http://localhost:5678](http://localhost:5678). Mantener la terminal abierta.

Si n8n solicita crear una cuenta local, completar su configuración. Esta cuenta es independiente de la cuenta de DGD-FLOW. Las advertencias del Python Task Runner interno no impiden por sí mismas este workflow, porque no contiene nodos de código Python. Esta versión nativa por npm se conserva para reproducir el entorno del proyecto; no se recomienda como despliegue público de producción.

### 4.4. Importar y publicar el workflow de n8n

Dentro del editor de n8n:

1. Crear un workflow nuevo o abrir el menú de workflows.
2. Buscar **Import from File** (normalmente en el menú de tres puntos del editor).
3. Seleccionar el archivo `n8n/DGD_Copilot.json` incluido en el repositorio: [abrir JSON](n8n/DGD_Copilot.json).
4. Comprobar que se importaron los dos nodos conectados.
5. Guardar el workflow y pulsar **Publish** (o **Activate**, según la interfaz). El JSON se distribuye desactivado, por lo que este paso es obligatorio.
6. Abrir el nodo Webhook y verificar su **Production URL**. Debe corresponder a `http://localhost:5678/webhook/dgd-copilot` o a la variante con `127.0.0.1`.

Configuración esperada (ya incluida en el JSON; no cambiar si es correcta):

| Nodo | Configuración |
|---|---|
| DGD-FLOW Webhook | POST; path `dgd-copilot`; respuesta con el último nodo |
| Ollama Chat + Tools | POST a `http://127.0.0.1:11434/api/chat`; cuerpo JSON `={{ JSON.stringify($json.body) }}` |

No utilizar `/webhook-test/dgd-copilot`: es una URL temporal de pruebas, no el endpoint publicado que usa la aplicación.

No se necesitan credenciales en los nodos del workflow para esta configuración local. No exponer n8n ni Ollama mediante túneles, port forwarding o una interfaz pública.

### 4.5. Verificar el webhook e iniciar DGD-FLOW con IA

Con Ollama y n8n activos, abrir otra terminal en la carpeta del proyecto:

```powershell
.\diagnostico.bat --probe-webhook
```

El diagnóstico realiza una inferencia con una pregunta ficticia. Debe indicar `Ollama API: OK`, `Modelos: OK`, `n8n: OK` y `Webhook real: OK`. La primera consulta puede ser más lenta debido a la carga del modelo. Si algún componente no está disponible, consultar la sección 7.

Detener cualquier instancia anterior de DGD-FLOW y ejecutar:

```powershell
.\INICIAR_DGD_FLOW.bat
```

Abrir [http://127.0.0.1:8000](http://127.0.0.1:8000), iniciar sesión, abrir Copilot y preguntar:

> ¿Cómo consulto el historial de declaraciones?

Verificar que aparece una respuesta y el indicador de ruta y recuperación:

| Indicador | Interpretación |
|---|---|
| `n8n + Ollama · vectorial híbrida` | Integración completa: chat mediante n8n y embeddings disponibles. |
| `Ollama directo · vectorial híbrida` | IA generativa disponible sin pasar por n8n; revisar webhook y publicación. |
| `léxica` | Recuperación textual alternativa; comprobar el modelo de embeddings. |
| `Ayuda local (sin LLM)` | No se está utilizando un modelo generativo. Revisar Ollama o el modo de inicio. |

En una ejecución con rutas combinadas, el indicador puede mostrar más de una ruta. La comprobación del webhook y el indicador de respuesta son las evidencias principales de integración.

**Privacidad:** el script y workflow deshabilitan el guardado de datos de ejecución de n8n. Por ello, la pestaña Executions puede no contener registros exitosos aunque la integración funcione. Para una demostración se puede habilitar temporalmente el guardado de ejecuciones exitosas con datos ficticios y deshabilitarlo después. No mostrar credenciales ni datos reales.

## 5. Arranque cotidiano y cierre

Una vez completada la instalación inicial y publicado el workflow, abrir PowerShell en la raíz del proyecto y ejecutar:

```powershell
.\INICIAR_DGD_FLOW.bat
```

También puede abrirse el archivo por doble clic en el Explorador de Windows. El lanzador comprueba Python y dependencias, reutiliza Ollama y n8n activos o intenta iniciarlos, verifica los modelos y el webhook, inicia el servidor y abre el navegador. No descarga automáticamente los modelos ni importa/publica el workflow por sí solo.

Si el primer inicio de n8n tarda más que el tiempo de espera del lanzador, dejar que termine de iniciar, verificar la publicación del workflow, detener DGD-FLOW y ejecutar el lanzador de nuevo. Si n8n falla, el sistema puede usar Ollama directo; si el modelo tampoco está disponible, la plataforma continúa con ayuda local.

Para utilizar exclusivamente el sistema sin IA:

```powershell
.\iniciar.bat
```

Para cerrar: presionar `Ctrl+C` en la terminal de DGD-FLOW; si se desea apagar n8n, presionar `Ctrl+C` en su propia terminal. Ollama de escritorio puede permanecer activo en segundo plano. No es necesario volver a descargar modelos ni importar el workflow al día siguiente.

## 6. Demostración del sistema

Recorrido sugerido para evaluación (usar solo datos ficticios):

1. Registrar una cuenta e iniciar sesión. Intentar iniciar sesión con un usuario inexistente para comprobar los mensajes de autenticación.
2. Cargar el ejemplo de baterías aéreas y validar. Observar las inconsistencias, los campos resaltados y la opción **Ir al campo** del panel de control documental.
3. Abrir Copilot, habilitar **Compartir controles de la captura** y preguntar «¿Qué errores quedan en mi captura?». Comparar con el panel, desplegar las fuentes recuperadas y las herramientas utilizadas.
4. Para el ejemplo ficticio exclusivamente, corregir el selector de aeronave a CAO, grupo de embalaje a N/A y confirmación de evidencia UN 38.3 a sí, como indica el guion de prueba. En un envío real se requiere documentación y revisión profesional; no se debe confirmar evidencia que no existe.
5. Guardar la declaración y exportar Word y PDF. Consultar el historial y cambiar el nombre de una revisión.
6. Cargar el ejemplo marítimo y comprobar los campos y la salida correspondiente. Crear una segunda cuenta y verificar que no tiene acceso a las declaraciones de la primera.
7. Preguntar al Copilot «¿Cómo cambio el nombre de una versión?» y «¿Eso crea otra versión?». Observar el contexto conversacional. Mostrar el workflow publicado y el indicador `n8n + Ollama`.

El motor de reglas, no la IA, decide el bloqueo documental implementado. Copilot explica y consulta información, no modifica por sí mismo la captura.

Evidencias del sistema: [Login](evidencias/v41_login.png) · [Registro](evidencias/v41_register.png) · [Validación visual](evidencias/v43_validacion.png) · [Guion de entrega](docs/GUIA_ENTREGA.md).

## 7. Diagnóstico y solución de problemas

Desde la carpeta del proyecto:

```powershell
.\diagnostico.bat
.\diagnostico.bat --probe-webhook
```

El primero revisa los componentes sin realizar inferencia por el webhook; el segundo prueba la integración real. El modo básico no requiere que Ollama o n8n estén activos.

| Problema | Solución |
|---|---|
| `git` o `py` no reconocido | Instalar la herramienta correspondiente y abrir otra terminal. Si no se utiliza Git, descargar el ZIP. |
| El instalador exige Python 3.13 | Instalar 3.13.x. No usar 3.15 para este proyecto. |
| `.venv` usa otra versión | Detener la aplicación, mover el entorno virtual fuera del repositorio y ejecutar otra vez `instalar.bat`. Ver procedimiento abajo. |
| `lxml` no se instala | Comprobar Python 3.13 de 64 bits y acceso a paquetes binarios. No cambiar las versiones fijadas como primera solución. |
| No se genera PDF | Instalar LibreOffice; comprobar el diagnóstico. Word de escritorio en Windows es una alternativa. |
| Puerto 8000 ocupado | Cerrar el servidor DGD-FLOW anterior con Ctrl+C. |
| API Ollama no disponible | Abrir Ollama o ejecutar `ollama serve`; verificar `/api/tags`. |
| Faltan modelos | Ejecutar `preparar_modelos.bat` con Ollama activo. |
| `npx` no reconocido | Instalar Node.js 22 LTS y abrir una nueva terminal. |
| n8n no está listo | Iniciar `iniciar_n8n.ps1` y verificar el editor en el puerto 5678. |
| Webhook 404 o no confirmado | Importar/guardar/publicar workflow; usar `/webhook/dgd-copilot`, no `/webhook-test/`. |
| Webhook 500 o error de conexión | Verificar Ollama y la URL del HTTP Request; comprobar la disponibilidad de los modelos. |
| n8n informa que la sesión anterior falló | Si el editor y el webhook funcionan, continuar. Cerrar con Ctrl+C la próxima vez. |
| Copilot muestra Ollama directo | Revisar el webhook; una vez corregido, reiniciar DGD-FLOW con el lanzador completo. |
| Copilot muestra ayuda local | Comprobar si se ejecutó `iniciar.bat`; usar el modo completo y comprobar Ollama. |
| Inferencia lenta o insuficiente memoria | Probar una consulta corta o un modelo más pequeño con el arranque manual. |
| No aparecen ejecuciones en n8n | El guardado está deshabilitado por privacidad; comprobar webhook e indicador de ruta. |

### Reparar únicamente el entorno Python

Si `.venv` existe pero no usa Python 3.13, detener la aplicación y ejecutar desde la raíz:

```powershell
Move-Item .venv (Join-Path (Split-Path -Parent (Get-Location).Path) ("venv_dgd_backup_" + (Get-Date -Format 'yyyyMMdd_HHmmss')))
.\instalar.bat
.\.venv\Scripts\python.exe --version
```

No borrar `data.sqlite3`. Si PyCharm muestra otro intérprete, seleccionar manualmente `.venv\Scripts\python.exe` como entorno existente. El IDE es opcional; los archivos BAT utilizan el entorno propio del proyecto.

### Comprobar los servicios individualmente

```powershell
Invoke-RestMethod http://127.0.0.1:11434/api/tags
Invoke-RestMethod http://127.0.0.1:5678/healthz
Test-NetConnection 127.0.0.1 -Port 8000
```

El puerto 8000 solo debe estar ocupado cuando la aplicación esté en ejecución. El diagnóstico del webhook es más completo que comprobar únicamente que el puerto de n8n está abierto.

## 8. Linux y macOS

La instalación Windows mediante BAT es la ruta principal. El backend y las pruebas con exportación real se han comprobado también en Ubuntu mediante GitHub Actions. macOS y el arranque completo con IA en Linux/macOS no han sido verificados de extremo a extremo.

Instalar Python 3.13.x, Git y LibreOffice por los mecanismos de la distribución. En Ubuntu, con permisos adecuados, LibreOffice Writer se instala mediante:

```bash
sudo apt-get update
sudo apt-get install -y libreoffice-writer
```

Clonar y ejecutar:

```bash
git clone https://github.com/DiegoI00/ProyectoFINAL_AdminEmpresas.git
cd ProyectoFINAL_AdminEmpresas
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python -m pip check
python launcher.py --basic
```

En macOS debe estar disponible `soffice` en PATH para la conversión PDF. Para el modo IA, instalar Ollama y Node.js 22, descargar los modelos y arrancar n8n 2.50.9 siguiendo el mismo flujo de importación y publicación. El lanzador `python launcher.py` intenta iniciar los servicios locales; consultar el diagnóstico `python launcher.py --diagnose --probe-webhook`. Esta configuración supone n8n nativo, no Docker; un contenedor requeriría adaptar la conexión con Ollama.

## 9. Arquitectura y configuración avanzada

```mermaid
flowchart LR
    U[Navegador] --> P[Backend Python :8000]
    P --> DB[(SQLite)]
    P --> R[Motor de reglas]
    P --> E[Word y PDF local]
    P --> C[Copilot / agente Python]
    C --> K[Conocimiento Markdown / RAG]
    C --> N[n8n :5678]
    N --> O[Ollama :11434]
    C -. Chat alternativo .-> O
    C -->|Embeddings| O
```

El agente y las herramientas se implementan en Python. n8n actúa como pasarela de automatización mediante Webhook y HTTP Request, no como nodo AI Agent. RAG recupera tres fragmentos del corpus Markdown y combina similitud coseno (70 %) y recuperación léxica (30 %), con alternativa léxica cuando no hay embeddings. Las herramientas son de solo lectura y la generación no sustituye la validación documental.

### Variables de entorno (opcional)

No es necesario crear un `.env` para ejecutar el sistema: el código lee variables del proceso y no carga automáticamente archivos `.env`. Los siguientes son valores de ejemplo sin secretos para el lanzamiento manual desde PowerShell:

| Variable | Valor de referencia |
|---|---|
| `DGD_OLLAMA_URL` | `http://127.0.0.1:11434` |
| `DGD_N8N_WEBHOOK` | `http://127.0.0.1:5678/webhook/dgd-copilot` (opcional) |
| `DGD_CHAT_MODEL` | `qwen3:8b` |
| `DGD_EMBED_MODEL` | `nomic-embed-text` |
| `DGD_LOCAL_ONLY` | `1` desactiva IA generativa; sin definir para modo IA |

Ejemplo de inicio manual con n8n ya publicado y Ollama activo:

```powershell
Remove-Item Env:DGD_LOCAL_ONLY -ErrorAction SilentlyContinue
$env:DGD_OLLAMA_URL = 'http://127.0.0.1:11434'
$env:DGD_N8N_WEBHOOK = 'http://127.0.0.1:5678/webhook/dgd-copilot'
$env:DGD_CHAT_MODEL = 'qwen3:8b'
$env:DGD_EMBED_MODEL = 'nomic-embed-text'
.\.venv\Scripts\python.exe app.py
```

El lanzador automático utiliza los modelos y puertos de referencia y limpia estas variables heredadas; para personalizarlas se debe iniciar `app.py` directamente. Para modo directo, quitar `DGD_N8N_WEBHOOK` antes de iniciar. Si el equipo no puede ejecutar Qwen3 8B, se puede probar Qwen3 4B (alternativa no validada con la misma cobertura funcional de IA):

```powershell
ollama pull qwen3:4b
$env:DGD_CHAT_MODEL = 'qwen3:4b'
Remove-Item Env:DGD_LOCAL_ONLY -ErrorAction SilentlyContinue
.\.venv\Scripts\python.exe app.py
```

Detener previamente el servidor anterior. En la misma terminal se puede conservar el webhook para usar n8n o eliminarlo para usar Ollama directo. Verificar el indicador y comprobar las respuestas y herramientas; un modelo menor puede ofrecer resultados diferentes.

### Datos y seguridad

Cada instalación tiene su propio archivo SQLite; no hay cuentas ni datos compartidos automáticamente entre computadoras. Mantener `.venv`, bases de datos, respaldos, credenciales y configuraciones locales fuera de Git. Las contraseñas se almacenan con PBKDF2-SHA256 y sal, y la sesión tiene duración de ocho horas. No se implementan HTTPS, MFA, recuperación por correo, límites de intentos ni autenticación propia del webhook. Mantener los servicios en loopback y utilizar datos de prueba. Para respaldar SQLite, detener la aplicación y copiar la base fuera del repositorio.

## 10. Pruebas y reproducibilidad

Ejecutar en Windows:

```powershell
.\.venv\Scripts\python.exe -W error::ResourceWarning -m unittest discover -s tests -v
```

En Linux/macOS, con `.venv` activado:

```bash
python -W error::ResourceWarning -m unittest discover -s tests -v
```

Resultado esperado: `Ran 51 tests` y `OK`.

### Evidencia de GitHub Actions

Ejecución [DGD-FLOW tests #5](https://github.com/DiegoI00/ProyectoFINAL_AdminEmpresas/actions/runs/48897680453), 11 de diciembre de 2026, commit probado `e27b3ef6063afa8bb49bceec55dea2cfeda4d06e`:

| Entorno | Pruebas | Resultado | Tiempo de la suite |
|---|---:|---|---:|
| `ubuntu-latest` | 51/51 | OK | 6.666 s |
| `windows-latest` | 51/51 | OK | 19.201 s |

El workflow usa Python 3.13, instala LibreOffice y las dependencias fijadas; en Windows comprueba también `instalar.bat`. Se ejecuta con pushes a `main`, pull requests o manualmente desde Actions. La duración total registrada de la ejecución #5 fue 2 min 29 s, incluyendo instalación y preparación.

Las pruebas cubren autenticación, aislamiento, persistencia, reglas, exportación Word/PDF, versiones, Copilot y lanzador. Las conversiones PDF son reales; las llamadas a los modelos de IA se simulan en la suite, por lo que no prueban la calidad de respuestas de un modelo real. El modo completo con Ollama y n8n se comprobó localmente en Windows por el equipo. La instalación inicial de Ollama/n8n en otra computadora y la inferencia real deben verificarse siguiendo la sección 4. Las pruebas de navegador opcionales requieren Playwright/Chromium, no incluidos en el instalador básico.

## 11. Estructura del repositorio

| Ruta | Responsabilidad |
|---|---|
| `app.py`, `auth.py`, `schema.sql` | API HTTP, autenticación, sesiones, SQLite e inicialización |
| `rules.py` | Catálogo y controles de referencia |
| `static/` | Interfaz HTML, CSS, JavaScript y Copilot |
| `air_export.py`, `word_export.py`, `pdf_export.py`, `templates/` | Generación de documentos y conversión local |
| `copilot.py`, `knowledge/` | Agente, herramientas, RAG y corpus documental |
| `n8n/DGD_Copilot.json` | Workflow importable de integración |
| `requirements.txt` | Dependencias Python fijadas |
| `instalar.bat`, `INICIAR_DGD_FLOW.bat`, `launcher.py` | Instalación y arranque |
| `iniciar.bat`, `iniciar_con_n8n.bat`, `iniciar_n8n.ps1`, `preparar_modelos.bat`, `diagnostico.bat` | Scripts auxiliares |
| `tests/`, `.github/workflows/tests.yml` | Pruebas e integración continua |
| `docs/`, `evidencias/` | Guías, diagramas, matrices e informes históricos |

## 12. Equipo, documentación y entrega

| Integrante | Área de trabajo propuesta, sujeta a confirmación del equipo |
|---|---|
| Campos Archundia Vania Aline | Investigación, problemática y requerimientos |
| Ximena López Monroy | Experiencia de usuario, documentación y demostración |
| Martínez Santana Diego Maximiliano | Desarrollo, integración de IA, pruebas y control de versiones |

Recursos del repositorio:

- [Diagramas UML editables](docs/UML.md).
- [Matriz de requerimientos funcionales](docs/final/requerimientos_funcionales.csv) y [no funcionales](docs/final/requerimientos_no_funcionales.csv).
- [Guía de IA](docs/GUIA_IA.md) y [guion de entrega](docs/GUIA_ENTREGA.md). Los conteos de versiones anteriores en estas guías son históricos; la referencia actual de CI es de 51 pruebas.
- [Informe consolidado anterior v0.5.0](docs/final/DGD_FLOW_Informe_v50.pdf) y [cambios v0.5.1](docs/CAMBIOS_V51.md). El informe final de entrega se distribuye por separado hasta que el equipo lo incorpore al repositorio.

El repositorio puede ser privado siempre que se otorgue acceso al docente. La versión de entrega se identificará mediante el tag `v1.0.0` una vez publicado y verificado. Para obtener el hash del commit de la etiqueta, después de crearla:

```powershell
git rev-parse 'v1.0.0^{commit}'
```

El hash de la entrega debe registrarse fuera del propio commit que identifica; cualquier cambio posterior al README o a los documentos crea un hash diferente. El commit mencionado en la sección 10 corresponde a la ejecución comprobada de CI, no necesariamente al commit final de entrega.
