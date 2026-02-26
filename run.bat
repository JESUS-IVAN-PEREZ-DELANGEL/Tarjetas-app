@echo off
echo.
echo ====================================
echo 🎁 Sistema de Tarjetas de Regalo
echo ====================================
echo.

echo Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python no está instalado o no está en el PATH
    pause
    exit /b 1
)

echo ✅ Python detectado
echo.
echo Instalando dependencias...
pip install -r requirements.txt

echo.
echo ====================================
echo Iniciando aplicación...
echo ====================================
echo.
echo Abre tu navegador en: http://localhost:5000
echo.
echo Presiona Ctrl+C para detener el servidor
echo.

python app.py

pause
