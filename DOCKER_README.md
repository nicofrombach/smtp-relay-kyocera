# Servidor SMTP Relay - Instalación con Docker

## Instalación rápida

### 1. Construir y ejecutar con Docker Compose

```bash
# Construir la imagen
docker-compose build

# Iniciar el servicio
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener el servicio
docker-compose down
```

### 2. Instalación manual con Docker

```bash
# Construir imagen
docker build -t kyocera-smtp-relay .

# Ejecutar contenedor
docker run -d \
  --name smtp-relay \
  --restart unless-stopped \
  -p 25:25 \
  -v $(pwd)/logs:/app/logs \
  -v $(pwd)/config:/app/config \
  -e RELAY_ENABLED=true \
  kyocera-smtp-relay
```

## Configuración

### Método 1: Variables de entorno (docker-compose.yml)

Edita el archivo `docker-compose.yml` y modifica las variables de entorno:

```yaml
environment:
  - RELAY_ENABLED=true
  - OFFICE365_HOST=agira-com-ar.mail.protection.outlook.com
  - OFFICE365_PORT=25
  - LOG_LEVEL=INFO
```

### Método 2: Archivo .env

Crea un archivo `config/.env` con tu configuración:

```bash
# Crear directorio de configuración
mkdir -p config

# Copiar configuración de ejemplo
cp .env.example config/.env

# Editar configuración
nano config/.env
```

## Verificar funcionamiento

### 1. Verificar que el contenedor está corriendo

```bash
docker ps
# Deberías ver: smtp-relay-kyocera

# Verificar puerto 25
netstat -an | grep :25
```

### 2. Ver logs en tiempo real

```bash
# Con docker-compose
docker-compose logs -f

# Con docker directo
docker logs -f smtp-relay
```

### 3. Probar el servidor

```bash
# Desde otra máquina
telnet IP_DEL_SERVIDOR 25

# Enviar correo de prueba
docker exec -it smtp-relay python src/test_client.py \
  --host localhost \
  --port 25 \
  --to destino@ejemplo.com
```

## Configuración de la impresora Kyocera

En el panel de la impresora:

1. **Servidor SMTP**: IP del servidor Docker (ej: 192.168.1.100)
2. **Puerto**: 25
3. **Seguridad**: Ninguna
4. **Autenticación**: Ninguna
5. **Dirección remitente**: Configurar una dirección válida

## Mantenimiento

### Ver logs guardados

```bash
# Logs del servidor
ls -la logs/

# Mensajes guardados
ls -la logs/messages/

# Ver último log
tail -f logs/smtp_debug_*.log
```

### Limpiar logs antiguos

```bash
# Eliminar logs de más de 30 días
find logs/ -name "*.log" -mtime +30 -delete
find logs/messages/ -name "*.eml" -mtime +30 -delete
```

### Actualizar el servicio

```bash
# Detener servicio
docker-compose down

# Actualizar código
git pull  # o copiar nuevos archivos

# Reconstruir y reiniciar
docker-compose build
docker-compose up -d
```

## Monitoreo

### Health check automático

El contenedor incluye un health check que verifica cada 30 segundos:

```bash
# Ver estado de salud
docker inspect smtp-relay | grep -A 5 Health

# Ver historial de health checks
docker inspect smtp-relay | jq '.[0].State.Health.Log'
```

### Reinicio automático

El contenedor está configurado con `restart: unless-stopped`, se reiniciará automáticamente si:
- El servidor falla
- El sistema se reinicia
- Docker se reinicia

### Límites de recursos

Por defecto limitado a:
- CPU: 50% de un core
- Memoria: 256MB

Ajustar en `docker-compose.yml` si es necesario.

## Solución de problemas

### El contenedor no inicia

```bash
# Ver logs de error
docker-compose logs --tail=50

# Verificar puerto 25 no está en uso
sudo lsof -i :25
```

### La impresora no puede conectar

1. Verificar firewall del host Docker:
```bash
# Linux
sudo ufw allow 25/tcp

# Windows (PowerShell como Admin)
New-NetFirewallRule -DisplayName "SMTP Docker" -Direction Inbound -Protocol TCP -LocalPort 25 -Action Allow
```

2. Verificar red Docker:
```bash
# Ver IP del contenedor
docker inspect smtp-relay | grep IPAddress

# Probar conectividad
docker exec smtp-relay ping -c 3 google.com
```

### Logs no se guardan

```bash
# Verificar permisos
ls -la logs/

# Crear directorio si no existe
mkdir -p logs/messages
chmod 777 logs logs/messages
```

## Seguridad

⚠️ **IMPORTANTE**:
- Este servidor acepta conexiones sin autenticación
- Solo usar en red interna protegida
- No exponer a internet
- Considerar usar firewall para limitar IPs de origen

### Limitar acceso por IP (opcional)

En `docker-compose.yml`:
```yaml
ports:
  - "192.168.1.100:25:25"  # Solo escuchar en IP específica
```

## Backup

### Backup de logs y configuración

```bash
# Crear backup
tar -czf smtp-relay-backup-$(date +%Y%m%d).tar.gz logs/ config/

# Restaurar backup
tar -xzf smtp-relay-backup-20250912.tar.gz
```

### Backup automático con cron

```bash
# Editar crontab
crontab -e

# Agregar línea para backup diario a las 2 AM
0 2 * * * tar -czf /backup/smtp-relay-$(date +\%Y\%m\%d).tar.gz /path/to/smtp/logs /path/to/smtp/config
```

## Integración con servicios

### Systemd (Linux)

Crear `/etc/systemd/system/smtp-relay.service`:

```ini
[Unit]
Description=SMTP Relay for Kyocera
Requires=docker.service
After=docker.service

[Service]
Type=simple
WorkingDirectory=/opt/smtp-relay
ExecStart=/usr/bin/docker-compose up
ExecStop=/usr/bin/docker-compose down
Restart=always

[Install]
WantedBy=multi-user.target
```

Habilitar:
```bash
sudo systemctl enable smtp-relay
sudo systemctl start smtp-relay
```

### Windows Service

Usar NSSM para crear servicio Windows:
```powershell
# Descargar NSSM
# https://nssm.cc/download

# Instalar servicio
nssm install SMTPRelay "C:\Program Files\Docker\Docker\resources\bin\docker.exe" "compose -f C:\Proyectos\smtp\docker-compose.yml up"

# Iniciar servicio
nssm start SMTPRelay
```