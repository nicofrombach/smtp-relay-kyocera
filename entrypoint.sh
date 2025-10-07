#!/bin/bash

echo "========================================"
echo "SMTP Relay Server para Kyocera"
echo "========================================"
echo ""

# Verificar si existe archivo de configuración
if [ -f /app/config/.env ]; then
    echo "Cargando configuración desde /app/config/.env"
    export $(cat /app/config/.env | grep -v '^#' | xargs)
fi

# Mostrar configuración actual
echo "Configuración actual:"
echo "  - Puerto SMTP: ${SMTP_PORT:-25}"
echo "  - Relay habilitado: ${RELAY_ENABLED:-true}"
echo "  - Nivel de log: ${LOG_LEVEL:-INFO}"
echo ""

# Crear directorios si no existen
mkdir -p /app/logs/messages

# Verificar conectividad con Office 365 si relay está habilitado
if [ "${RELAY_ENABLED}" = "true" ]; then
    echo "Verificando conectividad con Office 365..."
    timeout 5 bash -c "cat < /dev/null > /dev/tcp/${OFFICE365_HOST:-agira-com-ar.mail.protection.outlook.com}/25" 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "✓ Conectividad con Office 365 OK"
    else
        echo "⚠ No se pudo verificar conectividad con Office 365"
        echo "  El relay podría fallar"
    fi
    echo ""
fi

echo "Iniciando servidor SMTP..."
echo "========================================"
echo ""

# Iniciar el servidor Python
exec python -u src/smtp_server.py