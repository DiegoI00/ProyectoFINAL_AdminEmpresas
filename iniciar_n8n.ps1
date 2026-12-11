# Ejecutar en PowerShell con Node.js 22 LTS instalado. Mantener abierto.
$env:N8N_LISTEN_ADDRESS = '127.0.0.1'
$env:N8N_HOST = 'localhost'
$env:N8N_PORT = '5678'
$env:N8N_DIAGNOSTICS_ENABLED = 'false'
$env:N8N_SECURE_COOKIE = 'false' # Solo entorno localhost HTTP de demostración.
$env:EXECUTIONS_DATA_SAVE_ON_SUCCESS = 'none'
$env:EXECUTIONS_DATA_SAVE_ON_ERROR = 'none'
npx.cmd --yes n8n@2.50.9
