@echo off
setlocal
cd /d "%~dp0"
if exist .venv\Scripts\python.exe goto check_env
if exist .venv goto invalid_env
py -3.13 -c "import sys; sys.exit(sys.version_info[:2] != (3, 13))" >nul 2>&1
if not errorlevel 1 goto create_py
python -c "import sys; sys.exit(sys.version_info[:2] != (3, 13))" >nul 2>&1
if errorlevel 1 goto missing_python
python -m venv .venv
if errorlevel 1 goto error
goto check_env
:create_py
py -3.13 -m venv .venv
if errorlevel 1 goto error
:check_env
.venv\Scripts\python.exe -c "import sys; print(sys.version.split()[0]); sys.exit(sys.version_info[:2] != (3, 13))"
if errorlevel 1 goto invalid_env
.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
if errorlevel 1 goto error
.venv\Scripts\python.exe -m pip check
if errorlevel 1 goto error
echo Instalacion base lista. Para IA instala Ollama y Node.js por separado.
exit /b 0
:missing_python
echo Se requiere Python 3.13.x. Instala desde https://www.python.org/downloads/windows/
echo O ejecuta: winget install --id Python.Python.3.13 -e
echo Abre una terminal nueva y vuelve a ejecutar instalar.bat.
exit /b 1
:invalid_env
echo El entorno .venv existente no es valido o no usa Python 3.13.x.
echo Deten la aplicacion y mueve .venv fuera del repositorio a una ruta de respaldo libre.
echo No se borro ningun archivo. Vuelve a ejecutar instalar.bat.
exit /b 1
:error
echo Fallo la instalacion. Revisa el mensaje anterior. No se modifico tu base de datos.
exit /b 1
