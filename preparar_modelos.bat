@echo off
where ollama >nul 2>&1
if errorlevel 1 (
  echo Instala Ollama desde https://ollama.com/download/windows y vuelve a abrir la terminal.
  pause
  exit /b 1
)
ollama pull qwen3:8b
if errorlevel 1 exit /b 1
ollama pull nomic-embed-text
if errorlevel 1 exit /b 1
ollama list
pause
