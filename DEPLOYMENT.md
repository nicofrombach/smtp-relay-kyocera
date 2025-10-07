# Guía de Despliegue en Producción

## Servidor de Producción
- **IP**: 150.1.100.4
- **Host**: lxc-docker
- **Directorio de instalación**: /opt/smtp-relay

## Pre-requisitos

### En tu máquina local
1. Git instalado
2. Acceso SSH al servidor de producción
3. rsync instalado (viene con WSL)

### En el servidor de producción (150.1.100.4)
1. Docker instalado
2. Docker Compose instalado
3. Puerto 25 disponible

## 1. Configurar Git (Primera vez)

```bash
# Inicializar repositorio
git init

# Agregar archivos
git add .

# Primer commit
git commit -m "Initial commit - SMTP Relay Server for Kyocera"

# Agregar remote (reemplaza con tu repositorio)
git remote add origin https://github.com/tu-usuario/smtp-relay.git

# Subir a GitHub/GitLab
git push -u origin main
```

## 2. Configurar SSH al servidor

```bash
# Probar conexión SSH
ssh root@150.1.100.4

# Si no tienes clave SSH configurada:
ssh-keygen -t ed25519 -C "tu-email@ejemplo.com"
ssh-copy-id root@150.1.100.4
```

## 3. Desplegar al servidor

### Opción A: Usando el script automatizado (Recomendado)

```bash
# Dar permisos de ejecución
chmod +x deploy.sh

# Desplegar a producción
./deploy.sh production
```

### Opción B: Despliegue manual

```bash
# 1. Conectarse al servidor
ssh root@150.1.100.4

# 2. Clonar o actualizar el repositorio
cd /opt
git clone https://github.com/tu-usuario/smtp-relay.git
# O si ya existe:
cd /opt/smtp-relay
git pull

# 3. Configurar variables de entorno
cp .env.example .env
nano .env
# Editar con la configuración de producción

# 4. Construir y ejecutar
docker compose build
docker compose up -d

# 5. Verificar estado
docker compose ps
docker compose logs -f
```

## 4. Configuración del archivo .env en producción

```bash
# Conectarse al servidor
ssh root@150.1.100.4

# Editar configuración
cd /opt/smtp-relay
nano .env
```

Ejemplo de configuración:

```ini
SMTP_HOST=0.0.0.0
SMTP_PORT=25
RELAY_ENABLED=true
OFFICE365_HOST=agira-com-ar.mail.protection.outlook.com
OFFICE365_PORT=25
OFFICE365_USER=
OFFICE365_PASSWORD=
USE_OAUTH2=false
LOG_LEVEL=INFO
```

## 5. Configurar la impresora Kyocera

En la configuración de la impresora:
- **Servidor SMTP**: 150.1.100.4
- **Puerto**: 25
- **Autenticación**: Deshabilitada
- **TLS/SSL**: Deshabilitado
- **Remitente**: scanner@agira.com.ar (o el que uses)

## 6. Comandos útiles

### Ver logs en tiempo real
```bash
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose logs -f'
```

### Reiniciar el servicio
```bash
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose restart'
```

### Detener el servicio
```bash
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose down'
```

### Ver estado del servicio
```bash
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose ps'
```

### Actualizar a nueva versión
```bash
# En local, después de hacer cambios:
git add .
git commit -m "Descripción de cambios"
git push

# Luego desplegar:
./deploy.sh production
```

### Ver logs guardados en el servidor
```bash
ssh root@150.1.100.4 'ls -lh /opt/smtp-relay/logs/'
```

### Limpiar logs antiguos
```bash
ssh root@150.1.100.4 'rm -f /opt/smtp-relay/logs/*.log /opt/smtp-relay/logs/messages/*.eml'
```

## 7. Monitoreo y troubleshooting

### Verificar que el puerto esté abierto
```bash
# Desde el servidor
netstat -tlnp | grep :25

# Desde otro equipo
telnet 150.1.100.4 25
```

### Ver uso de recursos
```bash
ssh root@150.1.100.4 'docker stats --no-stream smtp-relay-kyocera'
```

### Inspeccionar contenedor
```bash
ssh root@150.1.100.4 'docker exec -it smtp-relay-kyocera /bin/bash'
```

### Probar el servicio manualmente
```bash
# Conectarse al servidor
telnet 150.1.100.4 25

# Enviar comandos SMTP:
EHLO test.com
MAIL FROM:<scanner@kyocera.local>
RCPT TO:<destino@ejemplo.com>
DATA
Subject: Test desde producción
Esto es una prueba.
.
QUIT
```

## 8. Backup y Restauración

### Backup de configuración
```bash
ssh root@150.1.100.4 'tar czf /tmp/smtp-relay-backup.tar.gz /opt/smtp-relay/.env /opt/smtp-relay/logs/'
scp root@150.1.100.4:/tmp/smtp-relay-backup.tar.gz ./
```

### Restaurar configuración
```bash
scp smtp-relay-backup.tar.gz root@150.1.100.4:/tmp/
ssh root@150.1.100.4 'cd /opt/smtp-relay && tar xzf /tmp/smtp-relay-backup.tar.gz --strip-components=3'
```

## 9. Seguridad

### Firewall (si es necesario)
```bash
# En el servidor, permitir solo IPs específicas
ufw allow from 192.168.1.0/24 to any port 25
# O permitir todo en la red local
ufw allow 25/tcp
```

### Logs de seguridad
```bash
# Ver intentos de conexión
ssh root@150.1.100.4 'docker compose logs | grep "Connection from"'
```

## 10. Rollback (Volver a versión anterior)

```bash
# En el servidor
ssh root@150.1.100.4
cd /opt/smtp-relay
git log --oneline  # Ver commits
git checkout <commit-hash>  # Volver a versión anterior
docker compose down
docker compose up -d --build
```

## Solución de Problemas Comunes

### El contenedor no inicia
```bash
# Ver logs detallados
ssh root@150.1.100.4 'docker compose logs'

# Verificar configuración
ssh root@150.1.100.4 'docker compose config'
```

### Puerto 25 en uso
```bash
# Ver qué está usando el puerto
ssh root@150.1.100.4 'lsof -i :25'

# Cambiar a otro puerto (ej: 2525) en docker-compose.yml y .env
```

### No se reenvían los correos
```bash
# Verificar configuración de relay
ssh root@150.1.100.4 'cat /opt/smtp-relay/.env'

# Ver logs de errores
ssh root@150.1.100.4 'docker compose logs | grep -i error'

# Probar conectividad a Office 365
ssh root@150.1.100.4 'telnet agira-com-ar.mail.protection.outlook.com 25'
```

