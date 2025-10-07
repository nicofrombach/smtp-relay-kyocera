#!/bin/bash

# Script de despliegue para servidor de producción
# Uso: ./deploy.sh [production|staging]

set -e

ENV=${1:-production}
SERVER_IP="150.1.100.4"
SERVER_USER="root"
REMOTE_DIR="/opt/smtp-relay"
COMPOSE_FILE="docker-compose.yml"

echo "======================================"
echo "Despliegue SMTP Relay - Entorno: $ENV"
echo "Servidor: $SERVER_USER@$SERVER_IP"
echo "======================================"

# Función para ejecutar comandos en el servidor remoto
remote_exec() {
    ssh $SERVER_USER@$SERVER_IP "$@"
}

# Función para copiar archivos al servidor
remote_copy() {
    scp -r "$1" $SERVER_USER@$SERVER_IP:"$2"
}

echo ""
echo "1. Verificando conexión al servidor..."
if ! ssh -o ConnectTimeout=5 $SERVER_USER@$SERVER_IP "echo 'Conexión exitosa'"; then
    echo "❌ Error: No se pudo conectar al servidor $SERVER_IP"
    exit 1
fi

echo ""
echo "2. Creando directorio remoto si no existe..."
remote_exec "mkdir -p $REMOTE_DIR/logs/messages $REMOTE_DIR/config"

echo ""
echo "3. Copiando archivos al servidor..."
rsync -avz --progress \
    --exclude 'venv/' \
    --exclude 'logs/*.log' \
    --exclude 'logs/messages/*.eml' \
    --exclude '__pycache__/' \
    --exclude '.git/' \
    --exclude '.env' \
    ./ $SERVER_USER@$SERVER_IP:$REMOTE_DIR/

echo ""
echo "4. Configurando variables de entorno..."
echo "⚠️  Asegúrate de configurar el archivo .env en el servidor"
remote_exec "cd $REMOTE_DIR && if [ ! -f .env ]; then cp .env.example .env; echo '⚠️  Archivo .env creado desde .env.example - EDITAR CONFIGURACIÓN'; fi"

echo ""
echo "5. Construyendo imagen Docker..."
remote_exec "cd $REMOTE_DIR && docker compose build"

echo ""
echo "6. Deteniendo contenedores antiguos..."
remote_exec "cd $REMOTE_DIR && docker compose down" || true

echo ""
echo "7. Iniciando contenedores..."
remote_exec "cd $REMOTE_DIR && docker compose up -d"

echo ""
echo "8. Esperando que el servicio esté listo..."
sleep 5

echo ""
echo "9. Verificando estado de los contenedores..."
remote_exec "cd $REMOTE_DIR && docker compose ps"

echo ""
echo "10. Mostrando logs recientes..."
remote_exec "cd $REMOTE_DIR && docker compose logs --tail=20"

echo ""
echo "======================================"
echo "✅ Despliegue completado exitosamente"
echo "======================================"
echo ""
echo "Comandos útiles:"
echo "  Ver logs:      ssh $SERVER_USER@$SERVER_IP 'cd $REMOTE_DIR && docker compose logs -f'"
echo "  Reiniciar:     ssh $SERVER_USER@$SERVER_IP 'cd $REMOTE_DIR && docker compose restart'"
echo "  Detener:       ssh $SERVER_USER@$SERVER_IP 'cd $REMOTE_DIR && docker compose down'"
echo "  Estado:        ssh $SERVER_USER@$SERVER_IP 'cd $REMOTE_DIR && docker compose ps'"
echo "  Editar config: ssh $SERVER_USER@$SERVER_IP 'nano $REMOTE_DIR/.env'"
echo ""

