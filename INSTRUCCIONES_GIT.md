# Instrucciones para subir el proyecto a Git

## 1. Crear repositorio en GitHub/GitLab

### Opción A: GitHub
1. Ir a https://github.com/new
2. Nombre del repositorio: `smtp-relay-kyocera` (o el nombre que prefieras)
3. Descripción: "Servidor SMTP relay para impresoras Kyocera antiguas hacia Office 365"
4. Visibilidad: Privado (recomendado) o Público
5. **NO** marcar "Initialize this repository with a README"
6. Click en "Create repository"

### Opción B: GitLab
1. Ir a https://gitlab.com/projects/new
2. Nombre del proyecto: `smtp-relay-kyocera`
3. Descripción: "Servidor SMTP relay para impresoras Kyocera antiguas hacia Office 365"
4. Visibilidad: Private (recomendado)
5. **NO** marcar "Initialize repository with a README"
6. Click en "Create project"

### Opción C: Servidor Git Privado
Si tienes tu propio servidor Git:
```bash
# En el servidor
mkdir -p /opt/git/smtp-relay.git
cd /opt/git/smtp-relay.git
git init --bare
```

## 2. Agregar el remote y subir el código

Una vez que tengas la URL del repositorio, ejecuta:

```bash
# Para GitHub
git remote add origin https://github.com/TU_USUARIO/smtp-relay-kyocera.git
git branch -M main
git push -u origin main

# Para GitLab
git remote add origin https://gitlab.com/TU_USUARIO/smtp-relay-kyocera.git
git branch -M main
git push -u origin main

# Para servidor privado
git remote add origin ssh://usuario@tu-servidor.com/opt/git/smtp-relay.git
git branch -M main
git push -u origin main
```

## 3. Estado actual de Git

El repositorio ya está inicializado y tiene el primer commit:
```
✅ Git inicializado
✅ Archivos agregados
✅ Commit inicial creado
⏳ Falta: agregar remote y hacer push
```

## 4. Verificar configuración de Git

```bash
# Ver status actual
git status

# Ver commits
git log --oneline

# Ver archivos trackeados
git ls-files

# Verificar remote (después de agregarlo)
git remote -v
```

## 5. Comandos útiles para el futuro

### Hacer cambios y subirlos
```bash
git add .
git commit -m "Descripción de los cambios"
git push
```

### Ver diferencias antes de commitear
```bash
git diff
git diff --staged
```

### Ver historial
```bash
git log --oneline --graph --all
```

### Crear una rama para desarrollo
```bash
git checkout -b desarrollo
# Hacer cambios...
git add .
git commit -m "Cambios en desarrollo"
git push -u origin desarrollo
```

### Fusionar rama de desarrollo con main
```bash
git checkout main
git merge desarrollo
git push
```

## 6. Archivo .gitignore configurado

Ya está configurado para ignorar:
- ✅ Entorno virtual (`venv/`)
- ✅ Archivos de configuración sensibles (`.env`)
- ✅ Logs (`logs/*.log`, `logs/messages/*.eml`)
- ✅ Cache de Python (`__pycache__/`, `*.pyc`)
- ✅ Archivos temporales
- ✅ Archivos del IDE

## 7. Clonar en otro equipo

Una vez subido a Git, puedes clonarlo en cualquier equipo:

```bash
git clone https://github.com/TU_USUARIO/smtp-relay-kyocera.git
cd smtp-relay-kyocera

# Crear archivo .env con la configuración
cp .env.example .env
nano .env

# Instalar y ejecutar con Docker
docker compose up -d
```

