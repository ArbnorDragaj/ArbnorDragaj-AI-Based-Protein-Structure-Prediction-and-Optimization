@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv
    if errorlevel 1 goto gabim
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto gabim
)
start "Proteina 3D" ".venv\Scripts\pythonw.exe" -B main.py
exit /b 0
:gabim
echo Instalimi deshtoi. Kontrollo Python-in dhe lidhjen e internetit.
pause
exit /b 1
