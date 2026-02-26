#!/bin/bash

echo ""
echo "===================================="
echo "🎁 Sistema de Tarjetas de Regalo"
echo "===================================="
echo ""

echo "Verificando Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no está instalado"
    exit 1
fi

echo "✅ Python detectado"
echo ""
echo "Instalando dependencias..."
pip3 install -r requirements.txt

echo ""
echo "===================================="
echo "Iniciando aplicación..."
echo "===================================="
echo ""
echo "Abre tu navegador en: http://localhost:5000"
echo ""
echo "Presiona Ctrl+C para detener el servidor"
echo ""

python3 app.py
