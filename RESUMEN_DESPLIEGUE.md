# 🚀 Resumen Rápido - Despliegue a Producción

## ✅ Lo que ya está hecho

1. **Git inicializado** ✅
   - Repositorio creado
   - `.gitignore` configurado
   - Primer commit realizado

2. **Scripts de despliegue creados** ✅
   - `deploy-wsl.sh` - Script automatizado para desplegar
   - Documentación completa en `DEPLOYMENT.md`

3. **Archivos de configuración** ✅
   - `.env.example` - Plantilla de configuración
   - `docker-compose.yml` - Configuración para producción [[memory:2725897]]
   - `Dockerfile` - Imagen optimizada

## 📋 Pasos siguientes (Ejecutar en orden)

### 1️⃣ Subir el código a Git (5 minutos)

Sigue las instrucciones en `INSTRUCCIONES_GIT.md`:

```bash
# Ejemplo para GitHub:
git remote add origin https://github.com/TU_USUARIO/smtp-relay-kyocera.git
git branch -M main
git push -u origin main
```

### 2️⃣ Configurar SSH al servidor (2 minutos)

```bash
# Desde WSL, generar clave SSH si no tienes:
ssh-keygen -t ed25519 -C "tu-email@ejemplo.com"

# Copiar clave al servidor:
ssh-copy-id root@150.1.100.4

# Probar conexión:
ssh root@150.1.100.4
```

### 3️⃣ Desplegar al servidor (3 minutos)

```bash
# Desde WSL en el directorio del proyecto:
chmod +x deploy-wsl.sh
./deploy-wsl.sh
```

El script hará automáticamente:
- ✅ Verificar conexión al servidor
- ✅ Crear directorios necesarios
- ✅ Copiar archivos al servidor
- ✅ Construir imagen Docker
- ✅ Iniciar el servicio

### 4️⃣ Configurar el servidor (2 minutos)

```bash
# Editar configuración en el servidor:
ssh root@150.1.100.4 'nano /opt/smtp-relay/.env'

# Configuración mínima necesaria:
SMTP_HOST=0.0.0.0
SMTP_PORT=25
RELAY_ENABLED=true
OFFICE365_HOST=agira-com-ar.mail.protection.outlook.com
OFFICE365_PORT=25

# Reiniciar después de cambios:
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose restart'
```

### 5️⃣ Configurar la impresora Kyocera (3 minutos)

En la interfaz web o panel de la impresora:
- **Servidor SMTP**: `150.1.100.4`
- **Puerto**: `25`
- **Autenticación**: Deshabilitada
- **TLS/SSL**: Deshabilitado
- **Remitente**: `scanner@agira.com.ar`

### 6️⃣ Verificar funcionamiento (2 minutos)

```bash
# Ver logs en tiempo real:
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose logs -f'

# Hacer una prueba desde la impresora:
# Escanear un documento y enviarlo por email
```

## 🔧 Comandos Útiles

### Ver estado del servicio
```bash
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose ps'
```

### Ver logs
```bash
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose logs -f'
```

### Reiniciar servicio
```bash
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose restart'
```

### Actualizar código (después de cambios locales)
```bash
# 1. Hacer commit y push de cambios:
git add .
git commit -m "Descripción de cambios"
git push

# 2. Redesplegar:
./deploy-wsl.sh
```

### Ver logs guardados en el servidor
```bash
ssh root@150.1.100.4 'ls -lh /opt/smtp-relay/logs/'
ssh root@150.1.100.4 'tail -f /opt/smtp-relay/logs/smtp_debug_*.log'
```

## ⚠️ Problemas Comunes

### No puedo conectar por SSH
```bash
# Verificar conectividad:
ping 150.1.100.4

# Probar conexión:
telnet 150.1.100.4 22

# Verificar usuario y permisos:
ssh -v root@150.1.100.4
```

### Docker no está instalado en el servidor
```bash
# Conectarse al servidor:
ssh root@150.1.100.4

# Instalar Docker (Debian/Ubuntu):
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Instalar Docker Compose:
apt-get update
apt-get install docker-compose-plugin
```

### Puerto 25 en uso
```bash
# Ver qué está usando el puerto:
ssh root@150.1.100.4 'lsof -i :25'

# Detener servicio que lo esté usando (ej: postfix):
ssh root@150.1.100.4 'systemctl stop postfix'
ssh root@150.1.100.4 'systemctl disable postfix'
```

### La impresora no puede conectar
```bash
# Verificar firewall en el servidor:
ssh root@150.1.100.4 'iptables -L -n | grep 25'
ssh root@150.1.100.4 'ufw status'

# Permitir puerto 25:
ssh root@150.1.100.4 'ufw allow 25/tcp'

# Verificar que el servicio está escuchando:
ssh root@150.1.100.4 'netstat -tlnp | grep :25'
```

### No se reenvían los correos a Office 365
```bash
# Ver logs de errores:
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose logs | grep -i error'

# Probar conectividad a Office 365:
ssh root@150.1.100.4 'telnet agira-com-ar.mail.protection.outlook.com 25'

# Verificar configuración:
ssh root@150.1.100.4 'cat /opt/smtp-relay/.env'
```

## 📊 Estructura en el Servidor

```
/opt/smtp-relay/
├── .env                          # Configuración (EDITAR AQUÍ)
├── .env.example                  # Plantilla
├── docker-compose.yml            # Configuración Docker
├── Dockerfile                    # Imagen
├── src/
│   ├── smtp_server.py           # Servidor principal
│   ├── office365_relay.py       # Lógica de relay
│   └── test_client.py           # Cliente de pruebas
├── logs/
│   ├── smtp_debug_*.log         # Logs del servidor
│   └── messages/
│       └── msg_*.eml            # Correos guardados
├── config/                       # Configuración adicional
└── docs/                         # Documentación
```

## 🎯 Checklist Final

Antes de dar por terminado:

- [ ] Código subido a Git
- [ ] SSH configurado al servidor
- [ ] Servicio desplegado y corriendo
- [ ] Archivo .env configurado
- [ ] Impresora configurada
- [ ] Prueba de envío exitosa
- [ ] Logs verificados

## 📞 Soporte

Para más detalles, consultar:
- `DEPLOYMENT.md` - Guía completa de despliegue
- `INSTRUCCIONES_GIT.md` - Configuración de Git
- `README.md` - Documentación general del proyecto
- `DOCKER_README.md` - Información sobre Docker

---

**Tiempo estimado total**: ~15-20 minutos

**Servidor**: 150.1.100.4 (lxc-docker)

**Puerto**: 25

