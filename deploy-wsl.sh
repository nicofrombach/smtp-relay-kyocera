#!/bin/bash

# Script de despliegue para servidor de producción (desde WSL)
# Uso: ./deploy-wsl.sh

set -e

SERVER_IP="150.1.100.4"
SERVER_USER="root"
REMOTE_DIR="/opt/smtp-relay"

echo "======================================"
echo "  Despliegue SMTP Relay a Producción"
echo "======================================"
echo "Servidor: $SERVER_USER@$SERVER_IP"
echo "Directorio: $REMOTE_DIR"
echo ""

# Verificar que estamos en WSL
if ! grep -q Microsoft /proc/version; then
    echo "⚠️  Este script está diseñado para ejecutarse en WSL"
    echo "   Puedes ejecutarlo desde PowerShell con: wsl ./deploy-wsl.sh"
    read -p "¿Continuar de todas formas? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Función para ejecutar comandos en el servidor remoto
remote_exec() {
    ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP "$@"
}

echo "1. Verificando conexión al servidor..."
if ! ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP "echo 'Conexión exitosa'"; then
    echo "❌ Error: No se pudo conectar al servidor $SERVER_IP"
    echo ""
    echo "Posibles soluciones:"
    echo "  1. Verificar que el servidor esté encendido"
    echo "  2. Verificar conectividad de red: ping $SERVER_IP"
    echo "  3. Configurar clave SSH: ssh-copy-id $SERVER_USER@$SERVER_IP"
    exit 1
fi
echo "✅ Conexión exitosa"

echo ""
echo "2. Creando estructura de directorios en el servidor..."
remote_exec "mkdir -p $REMOTE_DIR/logs/messages $REMOTE_DIR/config $REMOTE_DIR/src" || {
    echo "❌ Error al crear directorios"
    exit 1
}
echo "✅ Directorios creados"

echo ""
echo "3. Copiando archivos al servidor..."
echo "   (Esto puede tardar unos momentos...)"

# Usar rsync para copiar archivos eficientemente
rsync -avz --progress \
    --exclude 'venv/' \
    --exclude 'logs/*.log' \
    --exclude 'logs/messages/*.eml' \
    --exclude '__pycache__/' \
    --exclude '.git/' \
    --exclude '.env' \
    --exclude '*.pyc' \
    ./ $SERVER_USER@$SERVER_IP:$REMOTE_DIR/ || {
    echo "❌ Error al copiar archivos"
    exit 1
}
echo "✅ Archivos copiados"

echo ""
echo "4. Verificando archivo de configuración .env..."
if remote_exec "test -f $REMOTE_DIR/.env"; then
    echo "✅ Archivo .env ya existe (no se sobrescribe)"
else
    echo "⚠️  Creando .env desde .env.example"
    remote_exec "cp $REMOTE_DIR/.env.example $REMOTE_DIR/.env"
    echo ""
    echo "⚠️  IMPORTANTE: Debes editar el archivo .env en el servidor"
    echo "   Ejecuta: ssh $SERVER_USER@$SERVER_IP 'nano $REMOTE_DIR/.env'"
fi

echo ""
echo "5. Verificando Docker en el servidor..."
if ! remote_exec "command -v docker &> /dev/null"; then
    echo "❌ Docker no está instalado en el servidor"
    echo "   Instala Docker primero: https://docs.docker.com/engine/install/"
    exit 1
fi
echo "✅ Docker encontrado"

echo ""
echo "6. Construyendo imagen Docker..."
remote_exec "cd $REMOTE_DIR && docker compose build" || {
    echo "❌ Error al construir la imagen"
    exit 1
}
echo "✅ Imagen construida"

echo ""
echo "7. Deteniendo contenedores anteriores (si existen)..."
remote_exec "cd $REMOTE_DIR && docker compose down" 2>/dev/null || true
echo "✅ Contenedores detenidos"

echo ""
echo "8. Iniciando servicio SMTP..."
remote_exec "cd $REMOTE_DIR && docker compose up -d" || {
    echo "❌ Error al iniciar el servicio"
    echo "   Ver logs: ssh $SERVER_USER@$SERVER_IP 'cd $REMOTE_DIR && docker compose logs'"
    exit 1
}
echo "✅ Servicio iniciado"

echo ""
echo "9. Esperando que el servicio esté listo..."
sleep 5

echo ""
echo "10. Verificando estado del servicio..."
remote_exec "cd $REMOTE_DIR && docker compose ps"

echo ""
echo "11. Mostrando logs recientes..."
remote_exec "cd $REMOTE_DIR && docker compose logs --tail=30"

echo ""
echo "======================================"
echo "✅ ¡Despliegue completado exitosamente!"
echo "======================================"
echo ""
echo "📊 Información del servicio:"
echo "   URL SMTP: $SERVER_IP:25"
echo "   Directorio: $REMOTE_DIR"
echo "   Container: smtp-relay-kyocera"
echo ""
echo "🔧 Comandos útiles:"
echo ""
echo "  Ver logs en tiempo real:"
echo "    ssh $SERVER_USER@$SERVER_IP 'cd $REMOTE_DIR && docker compose logs -f'"
echo ""
echo "  Reiniciar servicio:"
echo "    ssh $SERVER_USER@$SERVER_IP 'cd $REMOTE_DIR && docker compose restart'"
echo ""
echo "  Ver estado:"
echo "    ssh $SERVER_USER@$SERVER_IP 'cd $REMOTE_DIR && docker compose ps'"
echo ""
echo "  Editar configuración:"
echo "    ssh $SERVER_USER@$SERVER_IP 'nano $REMOTE_DIR/.env'"
echo "    ssh $SERVER_USER@$SERVER_IP 'cd $REMOTE_DIR && docker compose restart'"
echo ""
echo "  Detener servicio:"
echo "    ssh $SERVER_USER@$SERVER_IP 'cd $REMOTE_DIR && docker compose down'"
echo ""
echo "  Conectarse al servidor:"
echo "    ssh $SERVER_USER@$SERVER_IP"
echo ""
echo "📝 Próximos pasos:"
echo "  1. Verificar/editar configuración: ssh $SERVER_USER@$SERVER_IP 'nano $REMOTE_DIR/.env'"
echo "  2. Configurar la impresora Kyocera para usar $SERVER_IP:25"
echo "  3. Probar envío desde la impresora"
echo "  4. Monitorear logs para verificar funcionamiento"
echo ""

