# UML y cronograma — DGD-FLOW v0.5.0

Diagramas de diseño correspondientes al código; las entidades de datos no son clases Python independientes. Los servicios IA son opcionales. No hay despliegue cloud ni usuarios empresariales compartidos.

## 1. Casos de uso
```mermaid
flowchart LR
 U[Operador] --> R([Registrar / iniciar sesión])
 U --> C([Capturar o duplicar])
 U --> H([Consultar / renombrar historial])
 U --> V([Validar datos])
 U --> G([Guardar revisión])
 U --> E([Exportar borrador])
 U --> P([Consultar Copilot])
 U --> L([Cerrar sesión])
 E -. incluye .-> V
 E -. requiere .-> G
 P -. extensión opcional .-> S([Compartir controles])
 S -. incluye .-> V
 P --> O[Ollama opcional]
```
## 2. Clases y entidades persistentes
```mermaid
classDiagram
 class Handler {
  +do_GET()
  +do_POST()
  +user()
 }
 class Auth {
  +register()
  +login_checked()
  +user()
  +logout()
 }
 class Repository {
  +path
  +connect()
  +init()
  +list()
  +get()
  +save()
  +rename()
 }
 class Validator {
  +validate()
 }
 class PDFService {
  +generate()
 }
 class ExportModule {
  <<module>>
  +generate_word()
  +generate_pdf()
 }
 class User {
  +id
  +username
  +salt
  +digest
 }
 class Session {
  +token_hash
  +user_id
  +expires
 }
 class Declaration {
  +id
  +owner_id
  +name
  +data
  +status
 }
 class Revision {
  +id
  +declaration_id
  +version
  +name
  +data
  +errors
 }
 Handler --> Auth
 Handler --> Repository
 Handler --> Validator
 Handler ..> ExportModule
 PDFService ..> ExportModule
 Auth --> Repository
 Repository ..> User
 Repository ..> Declaration
 User "1" --> "0..*" Session
 User "1" --> "0..*" Declaration
 Declaration "1" *-- "1..*" Revision
```
`PDFService` encapsula la conversión; Handler utiliza también las funciones exportadoras directamente. Copilot, RAG y reglas son módulos funcionales, no clases ficticias.
## 3. Secuencia: autenticación, captura y consulta IA
```mermaid
sequenceDiagram
 actor U as Operador
 participant W as Web
 participant H as Handler
 participant A as Auth / Repository
 participant C as Validator / Copilot
 participant N as n8n opcional
 participant O as Ollama
 U->>W: Registro o login
 W->>H: POST /api/register o login
 H->>A: Hash, consulta y sesión
 A-->>H: Token / error
 H-->>W: Cookie / mensaje
 U->>W: Validar captura
 W->>H: POST /api/validate
 H->>C: Validar reglas
 C-->>W: Errores y advertencias vía Handler
 U->>W: Pregunta y permiso opcional
 W->>H: POST /api/copilot
 H->>A: Verificar sesión
 H->>C: Controles autorizados y consulta
 C->>O: Embeddings
 alt n8n disponible
 C->>N: Chat y herramientas
 N->>O: POST /api/chat
 O-->>N: Resultado
 N-->>C: Respuesta
 else Ollama directo
 C->>O: Chat directo
 O-->>C: Resultado
 end
 opt Herramienta permitida
 C->>C: Consulta de solo lectura; hasta tres rondas
 end
 C-->>H: Texto, fuentes y ruta / ayuda local
 H-->>W: JSON
```
## 4. Actividades: captura y exportación
```mermaid
flowchart TD
 A((Inicio)) --> B[Registrar / iniciar sesión]
 B --> C{Sesión válida?}
 C -- No --> B
 C -- Sí --> D[Capturar / duplicar]
 D --> E[Validar]
 E --> F{Errores?}
 F -- Sí --> G[Resaltar campos / guardar incompleto opcional]
 G --> D
 F -- No --> H[Guardar revisión lista]
 H --> I{Formato}
 I -- Word --> J[Generar DOCX]
 I -- PDF --> K[Generar DOCX y convertir]
 K --> L{Conversor disponible?}
 L -- No --> J
 L -- Sí --> M[Descargar borrador PDF]
 J --> N((Fin))
 M --> N
```
## 5. Despliegue local
```mermaid
flowchart TB
 subgraph PC[Equipo local Windows / Linux]
 B[Navegador] -->|HTTP 127.0.0.1:8000| P[Python: API, Auth, Validator, Repository]
 P --> DB[(SQLite local)]
 P --> X[Generación DOCX / LibreOffice o Word]
 P --> C[Copilot + corpus Markdown]
 C -->|embeddings 11434| O[Ollama]
 C -->|chat 5678| N[n8n Webhook]
 N -->|chat 11434| O
 C -. chat directo alternativo .-> O
 end
 G[GitHub: código y Actions] -. instalación / CI .-> PC
```
## Cronograma propuesto (no registro histórico de horas)
```mermaid
gantt
 title Orden de trabajo relativo al inicio
 dateFormat YYYY-MM-DD
 axisFormat %d
 section Desarrollo
 Análisis y diseño :a, 2026-12-01, 1d
 MVP y exportación :b, after a, 2d
 section Integración
 IA, autenticación y UX :c, after b, 2d
 Reproducibilidad y pruebas :d, after c, 1d
 Cierre y video :e, after d, 1d
```
Las fechas del diagrama son ilustrativas para representar una secuencia, no fechas reales; ratificar cronograma con el equipo.
