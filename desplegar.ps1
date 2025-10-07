# Script de despliegue para PowerShell
# Ejecutar: .\desplegar.ps1

$SERVER_IP = "150.1.100.4"
$SERVER_USER = "root"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Despliegue SMTP Relay - Producción" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Servidor: $SERVER_USER@$SERVER_IP" -ForegroundColor Yellow
Write-Host ""

# Verificar que WSL está disponible
Write-Host "Verificando WSL..." -ForegroundColor Green
if (!(Get-Command wsl -ErrorAction SilentlyContinue)) {
    Write-Host "❌ WSL no está instalado o no está en el PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "Necesitas WSL para ejecutar el script de despliegue." -ForegroundColor Yellow
    Write-Host "Instálalo con: wsl --install" -ForegroundColor Yellow
    exit 1
}
Write-Host "✅ WSL encontrado" -ForegroundColor Green
Write-Host ""

# Verificar que el script de despliegue existe
if (!(Test-Path "deploy-wsl.sh")) {
    Write-Host "❌ No se encontró el script deploy-wsl.sh" -ForegroundColor Red
    exit 1
}

Write-Host "¿Qué deseas hacer?" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Desplegar al servidor (Recomendado)" -ForegroundColor White
Write-Host "2. Ver estado del servidor" -ForegroundColor White
Write-Host "3. Ver logs del servidor" -ForegroundColor White
Write-Host "4. Reiniciar servicio en el servidor" -ForegroundColor White
Write-Host "5. Conectarse por SSH al servidor" -ForegroundColor White
Write-Host "6. Configurar SSH (copiar clave pública)" -ForegroundColor White
Write-Host "7. Salir" -ForegroundColor White
Write-Host ""

$opcion = Read-Host "Selecciona una opción (1-7)"

switch ($opcion) {
    "1" {
        Write-Host ""
        Write-Host "Iniciando despliegue..." -ForegroundColor Green
        Write-Host ""
        
        # Dar permisos y ejecutar el script desde WSL
        wsl bash -c "cd /mnt/c/Proyectos/smtp && chmod +x deploy-wsl.sh && ./deploy-wsl.sh"
        
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "  Despliegue completado" -ForegroundColor Cyan
        Write-Host "========================================" -ForegroundColor Cyan
    }
    "2" {
        Write-Host ""
        Write-Host "Estado del servicio:" -ForegroundColor Green
        wsl bash -c "ssh $SERVER_USER@$SERVER_IP 'cd /opt/smtp-relay && docker compose ps'"
    }
    "3" {
        Write-Host ""
        Write-Host "Logs del servicio (Ctrl+C para salir):" -ForegroundColor Green
        wsl bash -c "ssh $SERVER_USER@$SERVER_IP 'cd /opt/smtp-relay && docker compose logs -f'"
    }
    "4" {
        Write-Host ""
        Write-Host "Reiniciando servicio..." -ForegroundColor Green
        wsl bash -c "ssh $SERVER_USER@$SERVER_IP 'cd /opt/smtp-relay && docker compose restart'"
        Write-Host "✅ Servicio reiniciado" -ForegroundColor Green
    }
    "5" {
        Write-Host ""
        Write-Host "Conectando al servidor..." -ForegroundColor Green
        wsl bash -c "ssh $SERVER_USER@$SERVER_IP"
    }
    "6" {
        Write-Host ""
        Write-Host "Configurando SSH..." -ForegroundColor Green
        Write-Host ""
        Write-Host "Se generará una clave SSH y se copiará al servidor." -ForegroundColor Yellow
        Write-Host "Presiona Enter para continuar o Ctrl+C para cancelar"
        Read-Host
        
        wsl bash -c @"
# Verificar si ya existe una clave
if [ ! -f ~/.ssh/id_ed25519 ]; then
    echo 'Generando nueva clave SSH...'
    ssh-keygen -t ed25519 -C 'smtp-relay-deploy' -N '' -f ~/.ssh/id_ed25519
fi

echo 'Copiando clave al servidor...'
ssh-copy-id $SERVER_USER@$SERVER_IP

echo '✅ Clave SSH configurada correctamente'
"@
    }
    "7" {
        Write-Host "Saliendo..." -ForegroundColor Yellow
        exit 0
    }
    default {
        Write-Host "Opción inválida" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "Presiona Enter para continuar..." -ForegroundColor Gray
Read-Host

