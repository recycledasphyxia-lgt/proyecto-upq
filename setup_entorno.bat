@echo off
rem crea el .venv e instala todo
cd /d "%~dp0"

echo Creando .venv...
python -m venv .venv
if errorlevel 1 (
    echo.
    echo No se pudo crear el entorno, revisa que tengas Python instalado.
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat

echo Instalando dependencias...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo Error al instalar, revisa el internet.
    pause
    exit /b 1
)

echo Registrando kernel...
python -m ipykernel install --user --name upq-venv --display-name "Python (upq-venv)"

echo.
echo Listo. Ahora corre entrenar.bat y luego iniciar_app.bat
pause
