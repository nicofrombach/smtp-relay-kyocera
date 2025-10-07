# 🎯 SIGUIENTE PASO: Subir a Git y Desplegar

## Estado Actual: ✅ LISTO PARA DESPLEGAR

Tu proyecto está completamente configurado y commiteado en Git local. Ahora necesitas:

### 📤 PASO 1: Subir a GitHub/GitLab (5 minutos)

#### Opción A: GitHub (Recomendado)

1. **Crear repositorio en GitHub:**
   - Ir a: https://github.com/new
   - Nombre: `smtp-relay-kyocera`
   - Marcar como **Privado**
   - NO marcar "Initialize with README"
   - Click en "Create repository"

2. **Ejecutar desde PowerShell:**
   ```powershell
   # Reemplaza TU_USUARIO con tu usuario de GitHub
   git remote add origin https://github.com/TU_USUARIO/smtp-relay-kyocera.git
   git branch -M main
   git push -u origin main
   ```

3. **Autenticación:**
   - GitHub te pedirá autenticación
   - Usa tu token de acceso personal (no password)
   - Crear token en: https://github.com/settings/tokens

#### Opción B: GitLab

```powershell
git remote add origin https://gitlab.com/TU_USUARIO/smtp-relay-kyocera.git
git branch -M main
git push -u origin main
```

#### Opción C: No usar Git remoto (solo local)

Si prefieres no usar un repositorio remoto, puedes saltar directamente al despliegue.

---

### 🚀 PASO 2: Desplegar al servidor (10 minutos)

Tienes **DOS opciones** para desplegar:

#### Opción A: Usando el script automatizado (Recomendado) ⭐

Desde **WSL** (abre Ubuntu o tu distro de Linux):

```bash
# 1. Navegar al proyecto (desde WSL)
cd /mnt/c/Proyectos/smtp

# 2. Dar permisos al script
chmod +x deploy-wsl.sh

# 3. Ejecutar despliegue
./deploy-wsl.sh
```

El script hace TODO automáticamente:
- ✅ Verifica conexión
- ✅ Copia archivos
- ✅ Construye imagen Docker
- ✅ Inicia el servicio
- ✅ Muestra logs

#### Opción B: Despliegue manual paso a paso

```bash
# 1. Copiar archivos al servidor (desde WSL)
rsync -avz --exclude 'venv/' --exclude 'logs/*.log' --exclude '.git/' \
  /mnt/c/Proyectos/smtp/ root@150.1.100.4:/opt/smtp-relay/

# 2. Conectarse al servidor
ssh root@150.1.100.4

# 3. En el servidor, construir y ejecutar
cd /opt/smtp-relay
cp .env.example .env
nano .env  # Editar configuración
docker compose build
docker compose up -d

# 4. Ver logs
docker compose logs -f
```

---

### ⚙️ PASO 3: Configurar el servicio (3 minutos)

```bash
# Editar configuración en el servidor
ssh root@150.1.100.4 'nano /opt/smtp-relay/.env'
```

**Configuración mínima necesaria:**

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

**Después de editar, reiniciar:**

```bash
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose restart'
```

---

### 🖨️ PASO 4: Configurar la impresora Kyocera (3 minutos)

En la interfaz web de la impresora (o panel):

| Campo | Valor |
|-------|-------|
| **Servidor SMTP** | `150.1.100.4` |
| **Puerto** | `25` |
| **Autenticación** | Deshabilitada |
| **TLS/SSL** | Deshabilitado |
| **Dirección remitente** | `scanner@agira.com.ar` |

---

### ✅ PASO 5: Probar (2 minutos)

```bash
# Ver logs en tiempo real
ssh root@150.1.100.4 'cd /opt/smtp-relay && docker compose logs -f'

# Hacer prueba desde la impresora:
# 1. Escanear un documento
# 2. Enviarlo por email
# 3. Verificar en los logs que llegó y se reenviló
```

---

## 📋 RESUMEN EJECUTIVO

### ¿Qué ya está hecho?
✅ Repositorio Git inicializado con 2 commits  
✅ `.gitignore` configurado  
✅ Scripts de despliegue creados  
✅ Documentación completa  
✅ Docker configurado  

### ¿Qué falta?
⏳ Subir código a GitHub/GitLab (opcional)  
⏳ Ejecutar `./deploy-wsl.sh` desde WSL  
⏳ Configurar `.env` en el servidor  
⏳ Configurar la impresora  

### Archivos importantes creados:

| Archivo | Descripción |
|---------|-------------|
| `RESUMEN_DESPLIEGUE.md` | Guía rápida y comandos útiles |
| `DEPLOYMENT.md` | Guía completa de despliegue |
| `INSTRUCCIONES_GIT.md` | Cómo subir a Git |
| `deploy-wsl.sh` | Script automatizado (WSL) ⭐ |
| `deploy.sh` | Script para Linux nativo |
| `.env.example` | Plantilla de configuración |
| `.gitignore` | Archivos ignorados por Git |

---

## 🎬 INICIO RÁPIDO (Comando único)

Si tienes SSH configurado y quieres ir directo al grano:

```bash
# Desde WSL:
cd /mnt/c/Proyectos/smtp
chmod +x deploy-wsl.sh
./deploy-wsl.sh
```

¡Y listo! El script se encarga de todo.

---

## 🆘 ¿Problemas?

### No tengo SSH configurado al servidor

```bash
# Desde WSL, generar clave
ssh-keygen -t ed25519

# Copiar al servidor
ssh-copy-id root@150.1.100.4
```

### No puedo conectar por SSH

```bash
# Probar conectividad
ping 150.1.100.4

# Probar SSH con verbose
ssh -v root@150.1.100.4
```

### Docker no está en el servidor

```bash
ssh root@150.1.100.4
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
```

### Puerto 25 ocupado en el servidor

```bash
ssh root@150.1.100.4 'lsof -i :25'
# Detener el servicio que lo use (ej: postfix)
```

---

## 📞 Documentación Adicional

- **Guía rápida**: `RESUMEN_DESPLIEGUE.md`
- **Despliegue completo**: `DEPLOYMENT.md`
- **Configuración Git**: `INSTRUCCIONES_GIT.md`
- **Uso general**: `README.md`
- **Docker**: `DOCKER_README.md`

---

## ✨ PRÓXIMO COMANDO A EJECUTAR

```bash
# Opción 1: Desde WSL (recomendado)
wsl
cd /mnt/c/Proyectos/smtp
chmod +x deploy-wsl.sh
./deploy-wsl.sh

# Opción 2: O si prefieres subir primero a Git
# Ve a https://github.com/new y crea el repositorio
# Luego:
git remote add origin https://github.com/TU_USUARIO/smtp-relay-kyocera.git
git push -u origin main
```

---

**Tiempo total estimado**: 20 minutos  
**Dificultad**: ⭐⭐☆☆☆ (Fácil con el script)

**¿Listo para comenzar?** 🚀

