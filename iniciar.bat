@echo off
setlocal
cd /d "%~dp0"
title Simulador coco - instalacion y arranque

if not exist ".venv\Scripts\python.exe" (
  echo [1/4] Creando entorno virtual con Python 3.13...
  py -3.13 -m venv .venv || goto :error
) else (
  echo [1/4] Entorno virtual ya existe, se reutiliza.
)

echo [2/4] Instalando dependencias...
".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet || goto :error
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :error

echo [3/4] Corriendo pruebas...
".venv\Scripts\python.exe" -m pytest -q

echo [4/4] Levantando la app en http://localhost:8501 ...
".venv\Scripts\python.exe" -m streamlit run app.py
pause
exit /b 0

:error
echo.
echo *** Fallo la instalacion. Revisa el mensaje de arriba. ***
pause
exit /b 1
