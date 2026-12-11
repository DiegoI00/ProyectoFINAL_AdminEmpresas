# Anexo técnico · versión 0.2

Actualiza el alcance inicial aéreo de v0.1. La documentación previa queda como antecedente, no como descripción íntegra del software actual.

| ID | Requerimiento añadido | Implementación | Evidencia |
|---|---|---|---|
| RF12 | Registrar e iniciar sesión | auth.py, /api/register, /api/login | test_full_flow, v2_login.png |
| RF13 | Aislar las operaciones por usuario | Repository, owner_id | test_full_flow |
| RF14 | Cerrar sesión | /api/logout | test_full_flow |
| RF15 | Seleccionar modalidad y referencia del catálogo | /api/catalog, static/app.js | browser_smoke |
| RF16 | Aplicar reglas específicas por familia | rules.py, Validator | RulesTests |
| RF17 | Exportar Word marítimo desde plantilla | word_export.py | test_full_flow, v2_maritimo.png |

### Modelo de datos
`users(id, username, salt, digest)` 1:N `sessions(token,user_id,expires)`; `users` 1:N `declarations(owner_id)`; `declarations` 1:N `revisions`. Declaraciones preexistentes sin propietario se mantienen fuera de las consultas de usuarios.

### UML actualizado (fuente Mermaid)
```mermaid
flowchart LR
 U[Operador] --> A[Registro / login]
 A --> B[Panel privado]
 B --> C[Captura aérea o marítima]
 C --> D[Reglas generales y por familia]
 D --> E{Errores?}
 E -->|Sí| F[Guardar incompleta / corregir]
 F --> C
 E -->|No| G[Guardar versión]
 G --> H[PDF aéreo / Word marítimo]
```
```mermaid
classDiagram
 Handler --> Auth
 Handler --> Validator
 Handler --> Repository
 Handler --> PDFService
 Handler --> WordExporter
 Validator --> Rules
 Auth --> Repository
 Repository --> SQLite
```
```mermaid
sequenceDiagram
 actor U as Operador
 participant H as Handler
 participant A as Auth
 participant V as Validator
 participant R as Repository
 participant W as WordExporter
 U->>H: POST login
 H->>A: verificar credenciales
 A-->>H: token
 H-->>U: cookie
 U->>H: POST declaración
 H->>A: verificar sesión
 H->>V: validaciones generales y específicas
 V-->>H: errores y advertencias
 H->>R: guardar versión con propietario
 H-->>U: estado e historial
 U->>H: GET docx
 H->>R: recuperar declaración propia
 H->>V: revalidar
 H->>W: completar plantilla si no hay errores
 W-->>U: borrador Word
```
Despliegue: navegador local -> HTTP loopback -> servidor Python -> SQLite y plantilla DOCX local. No hay servicio cloud.

### Plan de actualización académica
Confirmar roles/horas reales de integrantes, integrar cambios anteriores al informe final (especialmente UML, requisitos y recursos); ejecutar prueba directa Windows, grabar nuevo video y publicar repositorio y hash. No afirmar cumplimiento normativo certificado.
