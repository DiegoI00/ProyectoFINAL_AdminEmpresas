@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  python -m venv .venv
  if errorlevel 1 goto error
)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
echo Abre http://127.0.0.1:8000 en Chrome o Edge.
.venv\Scripts\python.exe app.py
exit /b
:error
echo No se pudo preparar el entorno. Verifica Python 3.10+ e internet para instalar dependencias.
pause
