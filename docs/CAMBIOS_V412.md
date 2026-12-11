# v0.4.2 — Cierre de conexiones SQLite

La ejecución de 37 pruebas en Windows con Python 3.15 reportó 18 errores de limpieza de archivos temporales (WinError 32) y advertencias de conexiones abiertas. El gestor de contexto de sqlite3.Connection confirma o revierte transacciones, pero no cierra la conexión.

- `Repository.connect()` ahora administra la transacción y cierra la conexión explícitamente, incluso ante excepciones.
- La prueba de migración de v0.3 también cierra su conexión directa.
- Se agregan dos pruebas de regresión: persistencia, rollback, cierre efectivo y eliminación del archivo temporal.
- No se modifican los datos existentes, el esquema, el login, el Copilot ni las dependencias.

Validación del parche: 39/39 pruebas en Linux, Python 3.13.5, con `-W error::ResourceWarning`, sin advertencias de recursos en la salida. Pendiente repetir en Windows/Python 3.15; no se afirma que esa plataforma ya haya superado las pruebas.

Aplicar el parche en la raíz de v0.4.1, con el servidor detenido. Ejecutar `.venv\Scripts\python.exe -W error::ResourceWarning -m unittest discover -s tests -v` en Windows. No subir `data.sqlite3` ni sus respaldos.
