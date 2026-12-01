@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\activate.bat" (
    echo Primero ejecuta setup_entorno.bat para crear el entorno virtual.
    pause
    exit /b 1
)
if not exist "modelo.pkl" (
    echo No existe modelo.pkl. Ejecuta entrenar.bat primero.
    pause
    exit /b 1
)
call .venv\Scripts\activate.bat
streamlit run app.py
pause
