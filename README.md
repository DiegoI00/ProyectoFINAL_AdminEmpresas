# DGD-FLOW v0.4.3 — Control documental y Copilot

Administración de Empresas | Campos Archundia Vania Aline, Ximena López Monroy, Martínez Santana Diego Maximiliano.

Aplicación web local para captura, control documental y generación de borradores de declaraciones aéreas y marítimas. No es software certificado, no clasifica mercancías ni autoriza embarques. Usar solo datos ficticios.

## Novedades v0.4.1 — Autenticación
- Inicio de sesión y registro como vistas independientes; el registro exige confirmar la contraseña y abre la sesión al completarse.
- Mensajes explícitos: cuenta inexistente, contraseña incorrecta, usuario duplicado y contraseñas diferentes. Iniciar sesión nunca crea cuentas.
- Mostrar/ocultar contraseña, prevención de envíos dobles e iniciales del usuario activo.
- Las cuentas y sus declaraciones siguen en `data.sqlite3`, con hash PBKDF2 y aislamiento por propietario. No se requiere migración ni reinstalar dependencias. Cada instalación local tiene su propia base.
- 37 pruebas automatizadas superadas; prueba Chromium mediante puente HTTP: `tests/browser_auth.py`.
- La distinción entre cuenta inexistente y contraseña incorrecta es deliberada para el MVP local. En producción se necesitarían mensajes genéricos, limitación de intentos, HTTPS y un flujo de recuperación de cuenta.
- [Adenda de autenticación](docs/CAMBIOS_V41.md).

## Instalación en Windows
1. Detén la versión anterior (`Ctrl+C`). Extrae este ZIP en una carpeta nueva.
2. Abre PowerShell en `DGD-FLOW-v4`. Ejecuta:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

O ejecuta `iniciar.bat`. Abre http://127.0.0.1:8000. Python 3.10+; internet solo para instalación de dependencias.

## Novedades v0.4 — Copilot IA
- Chat de soporte contextual, recuperación documental híbrida, memoria temporal y tres herramientas de solo lectura. Modelo local Qwen3 8B, embeddings Nomic, workflow n8n opcional y modo local no generativo cuando no hay modelo.
- No es necesario instalar paquetes Python nuevos. Copia `data.sqlite3` con ambos servidores detenidos y respaldo previo. Para activar IA real sigue [GUIA_IA.md](docs/GUIA_IA.md). El workflow importable está en `n8n/DGD_Copilot.json`.
- Documentación complementaria: [CAMBIOS_V4.md](docs/CAMBIOS_V4.md). Los PDF base v0.3 se complementan con adendas v0.3.1 y v0.4, no son una reescritura completa.
- 33 pruebas automatizadas, con modelo/webhook simulado; prueba de navegador en modo local. Ollama y n8n reales deben probarse en el equipo de exposición. No se ha auditado el modelo para casos reales.

## Novedades v0.3.1
- Después de pulsar Validar datos, cada modificación vuelve a ejecutar el motor en el servidor automáticamente tras 250 ms sin editar. Los errores anteriores permanecen visibles hasta recibir el resultado nuevo; los resueltos desaparecen y los restantes continúan visibles. Cuando no quedan errores, el usuario puede validar manualmente otra vez y guardar. La exportación sigue bloqueada mientras haya cambios sin guardar.
- Cambiar nombre: disponible en el historial de operaciones, en el encabezado de una declaración guardada y en cada versión. Los nombres son etiquetas internas de 1 a 100 caracteres; no cambian el contenido, el identificador, la fecha ni el número de versión. La búsqueda del panel admite el nombre de la declaración. Los archivos exportados conservan su nombre de archivo por referencia DGD.
- Actualización desde v0.3: detener ambos servidores, respaldar `data.sqlite3` y copiarlo a la carpeta nueva antes de arrancar. La migración añade columnas `name` a declaraciones y revisiones sin borrar datos ni cuentas. Las etiquetas antiguas aparecen vacías hasta renombrarlas. También es posible instalar el parche sobre la carpeta v0.3 existente (sin reemplazar la base).
- Véase [adenda de documentación](docs/CAMBIOS_V31.md); complementa los PDF de v0.3 sin modificar su paginación.

## Exportación de documentos (v0.3)
- Ambas modalidades ofrecen Word y PDF tras validar y guardar sin errores. El PDF se convierte a partir del mismo Word, localmente, con LibreOffice instalado o Microsoft Word de escritorio en Windows. No se suben documentos a la nube. Word no necesita tener Office instalado para generar el archivo; PDF sí necesita uno de los conversores indicados. Si no hay conversor, la interfaz explica el error y permite seguir descargando Word.
- LibreOffice: https://www.libreoffice.org/download/download-libreoffice/ . El motor de conversión se probó con LibreOffice en Linux; el respaldo de Word COM para Windows requiere prueba en la computadora de presentación. Cierra archivos de prueba abiertos si la automatización de Word encuentra problemas.
- Aéreo: recreación académica del diseño por columnas publicado por IATA (https://www.iata.org/en/programs/cargo/dangerous-goods/shippers-declaration/), no una copia oficial ni aprobada. Franjas rojas, siete columnas, datos de expedidor/consignatario, AWB, aeropuertos, aeronave, notas y firma pendiente. Hasta 20 líneas, tres por página; no admite clase 7. Se aplican límites de captura para proteger la distribución.
- Marítimo: conserva la plantilla editable `templates/multimodal.docx` de la versión anterior. Hasta tres líneas; certificado sin firma.
- Reutilización: en Operaciones pulsa Duplicar, cambia la modalidad, completa los campos específicos y vuelve a validar. No convierte automáticamente una declaración aérea en una marítima válida.
- Puedes conservar tus cuentas de v0.2 copiando `data.sqlite3` (servidor detenido y copia de seguridad previa) a la carpeta nueva; v0.3 no cambia el esquema de v0.2.

## Demostración
- Selecciona «Crear cuenta», confirma la contraseña y registra una cuenta local, por ejemplo `diego.demo` con una contraseña ficticia de al menos 8 caracteres. No existe contraseña predeterminada. El registro inicia sesión. Después puedes salir y volver a entrar.
- Nueva declaración > selecciona «Baterías aéreo» > Cargar ejemplo > Validar datos. Los datos son deliberadamente incorrectos. Observa DG-02, BAT-02 y BAT-03. En el caso ficticio cambia aeronave a CAO, grupo a N/A y evidencia de UN 38.3 a yes (solo simulación). Guarda y descarga Word o PDF aéreo. Las advertencias permanecen.
- Selecciona «Amortiguador marítimo» y carga. Se detectan DG-01 y SHOCK-01; corrige clase del ejemplo a 2.2 y agrega referencia ficticia FICHA-DEMO-01. La advertencia de no exención automática permanece.
- «Químico marítimo»: se detectan grupo, referencia SDS y masa bruta menor que la neta. En el ejemplo cambia grupo a II, referencia a SDS-DEMO, masa bruta a 5. Guarda y descarga Word o PDF basado en la plantilla. No firmar ni usar en transporte.
- Crea otra cuenta y demuestra que no ve las operaciones de la anterior.
- Reinicia el servidor y verifica que se conservan usuarios y operaciones.

## Arquitectura
- `app.py`: API HTTP, validación general, persistencia y API de exportación.
- `auth.py`: registro, hash PBKDF2-SHA256 con sal aleatoria, sesiones de ocho horas; token aleatorio en cookie HttpOnly/SameSite y hash en base. SQLite filtra cada lectura/escritura por propietario.
- `rules.py`: catálogo de 11 referencias y reglas parciales versionadas; devuelve errores bloqueantes y advertencias.
- `word_export.py` / `templates/multimodal.docx`: relleno de primera página del formulario adjunto, con marcas, descripción, masa bruta, neta y volumen en columnas. No firma ni completa el certificado de arrumazón. Máximo tres líneas y límites de longitud; inspeccionar el documento antes de presentar. Las páginas auxiliares originales fueron omitidas y la firma/datos anteriores eliminados.
- `air_export.py` / `templates/red_stripe.png`: generador Word aéreo por columnas; `pdf_export.py`: selección de modalidad y conversión local del mismo Word a PDF.
- `static/`: interfaz HTML/CSS/JS. `schema.sql`: creación de tablas; `Repository.init()` añade columna owner_id y columnas name para bases antiguas.
- `tests/`: 37 pruebas de unittest, prueba de interfaz opcional. `evidencias/`: capturas reales y registros de prueba.
- `docs/final/`: documentación base v0.3, complementada por `docs/CAMBIOS_V31.md`, UML, matrices y guion. `docs/CAMBIOS_V3.md` y `docs/CAMBIOS_V2.md` conservan el resumen de evolución.

## Pruebas
```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```
Prueba opcional de interfaz: instalar playwright y Chromium; ejecutar desde raíz `python -m tests.browser_smoke` (o `python tests/browser_smoke.py` con PYTHONPATH=.); se probó aquí con puente HTTP y navegador Chromium. La prueba HTTP verifica también el contenido de Word y el bloqueo de descargas y accesos cruzados.

## Base de datos y seguridad
Se genera `data.sqlite3` automáticamente. Recomendada una carpeta nueva. Las operaciones antiguas v0.1 no tienen propietario; no se asignan automáticamente y no aparecen en cuentas v0.2. Mantén copia de tu antigua base. Solo escucha en loopback. No incluye HTTPS, recuperación de contraseña, MFA, limitación de intentos, auditoría de seguridad ni roles empresariales. No desplegar públicamente sin rediseño de seguridad.

## Fuentes y límites del motor
- IATA, Battery Guidance Document 2026: https://www.iata.org/contentassets/05e6d8742b0047259bf3a700bc9d42b9/lithium-battery-guidance-document.pdf
- BAM DGG-Info, referencia UN 3480: https://dgg.bam.de/dgginfo/detailinfo/icao/2jk48rcn?lang=en
- BAM DGG-Info, acetona: https://www.dgg.bam.de/dgginfo/detailinfo/imdg/capcoaywogra?lang=en
- IMO, IMDG Code: https://www.imo.org/en/publications/pages/imdg%20code.aspx (42-24 obligatorio desde 1 enero 2026).
- Las reglas de químicos y artículos presurizados son ejemplos de consistencia y requisitos internos de captura; no se ha auditado el listado completo ni las disposiciones especiales contra DGR/IMDG licenciados. La declaración de evidencia disponible no equivale a verificación de su autenticidad. No cubre casos especiales, clasificación SDS automática, variaciones, límites, segregación, exenciones, ni aceptación.

No se incluye licencia del contenido reglamentario ni se pretende reproducir una base completa. Los datos fuera del catálogo generan advertencia, no una aprobación. El prototipo siempre exporta borradores académicos sin firma.

## Documentación académica y responsabilidades
- [Informe base + adenda final v0.4](docs/final/DGD_FLOW_Documentacion_v4.pdf)
- [Diagramas UML y Gantt](docs/final/DGD_FLOW_UML_v3.pdf)
- [Guía IA y guion actualizado](docs/GUIA_IA.md)
- Matrices de requerimientos en CSV dentro de `docs/final/`.
- Roles propuestos (pendientes de confirmación): Vania, investigación y requisitos; Ximena, UX, documentación y demostración; Diego, integración, pruebas y publicación.
- Objetivo: demostrar un flujo de captura, control parcial, persistencia y exportación de borradores con separación por cuenta. No se requieren variables de entorno para ejecución; parámetros opcionales `--port` y `--db`.
- Evidencias: `evidencias/v2_login.png`, `evidencias/v2_baterias.png` (capturas históricas de funciones conservadas), `evidencias/exportaciones/` (salidas v0.3), `evidencias/pruebas_v3_repetidas.txt` (20 pruebas repetidas).

## Control documental v0.4.3
Los errores incluyen el campo afectado y, cuando aplica, el número de mercancía. Pulsa «Ir al campo» para ubicarlo. Las advertencias permanecen diferenciadas. Consulta `docs/CAMBIOS_V43.md` para el alcance y las pruebas. Los archivos exportados son borradores sin firma sujetos a revisión profesional.
