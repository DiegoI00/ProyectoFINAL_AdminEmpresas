# DGD-FLOW v0.4.1 — Autenticación y experiencia de usuario

## Alcance
Se refina RF de registro e inicio de sesión existente. No se modifica el modelo de negocio ni se agrega un proveedor externo de identidad. Los formularios de inicio de sesión y registro son dos vistas mutuamente excluyentes del mismo componente web.

| Comportamiento | Implementación / verificación |
|---|---|
| Iniciar sesión con usuario inexistente | `Auth.login_checked` → HTTP 401 `ACCOUNT_NOT_FOUND`; no crea fila de usuario |
| Contraseña incorrecta | HTTP 401 `WRONG_PASSWORD`; no crea sesión |
| Registro duplicado | Restricción UNIQUE de SQLite; HTTP 409 `ACCOUNT_EXISTS` |
| Confirmación de contraseña | Interfaz obligatoria; el API rechaza discrepancias cuando recibe `confirm_password` (compatibilidad con clientes anteriores) |
| Registro correcto | Hash PBKDF2 con sal, creación de sesión, acceso inmediato al panel |
| Cuentas independientes | Filtro por propietario existente; se conserva el esquema y las cuentas previas |
| Cerrar sesión | Revoca token; vuelve a la vista de acceso |

## Secuencia actualizada
```mermaid
sequenceDiagram
 actor U as Usuario
 participant UI as Interfaz
 participant A as API/Auth
 participant DB as SQLite
 U->>UI: Introducir usuario y contraseña
 UI->>A: POST /api/login
 A->>DB: Buscar usuario y verificar hash
 alt Cuenta inexistente
 A-->>UI: 401 ACCOUNT_NOT_FOUND
 UI-->>U: Invitar a crear cuenta
 else Contraseña incorrecta
 A-->>UI: 401 WRONG_PASSWORD
 else Correcta
 A->>DB: Crear sesión
 A-->>UI: Cookie de sesión
 UI-->>U: Panel de operaciones privadas
 end
 U->>UI: Crear cuenta (vista de registro)
 UI->>A: POST /api/register con confirmación
 A->>DB: INSERT usuario con hash
 alt Duplicado
 A-->>UI: 409 ACCOUNT_EXISTS
 else Nuevo usuario
 A->>DB: Crear sesión
 A-->>UI: Cookie de sesión
 end
```

## Pruebas
`python -m unittest discover -s tests -v`: 37 pruebas superadas en el entorno de desarrollo. Incluye cuatro pruebas nuevas HTTP sobre cuentas, duplicados, confirmación y persistencia/aislamiento. Prueba Chromium mediante puente HTTP: `tests/browser_auth.py`; registros en `evidencias/pruebas_v41.txt` y `evidencias/browser_auth_v41.txt`. No implica prueba de instalación en Windows ni de Ollama/n8n reales. Los PDF académicos v0.4 se complementan con esta adenda.

## Actualización y límites
Detener servidor, respaldar `data.sqlite3`, extraer el parche en la raíz del proyecto y reiniciar mediante el script habitual (con n8n si se utiliza). No se reemplaza la base de datos ni se modifican dependencias. El registro admite usuarios locales, no correo verificado ni recuperación de contraseña. En una instalación nueva no existen las cuentas de otra instalación. Los mensajes específicos permiten enumerar usuarios: apropiados para la demostración local solicitada, no para un servicio público; en producción deben emplearse respuestas genéricas y protección contra intentos repetidos, HTTPS y recuperación segura.
