@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe call instalar.bat
if errorlevel 1 goto error
.venv\Scripts\python.exe launcher.py %*
if errorlevel 1 goto error
exit /b 0
:error
pause
exit /b 1
