# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Servidor SMTP de debugging diseñado para resolver problemas de envío de correos desde impresoras Kyocera antiguas (KM2050) que no son compatibles con servidores SMTP modernos. Actúa como proxy/relay hacia Office 365.

## Development Commands

### Iniciar servidor
```bash
python src/smtp_server.py
```

### Ejecutar cliente de prueba
```bash
python src/test_client.py --to destino@ejemplo.com
```

### Instalar dependencias
```bash
pip install -r requirements.txt
```

## Architecture Notes

### Estructura principal
- `src/smtp_server.py`: Servidor SMTP con aiosmtpd, logging extensivo y relay opcional a Office 365
- `src/test_client.py`: Cliente de prueba para simular envíos desde la impresora
- `.env`: Configuración de credenciales y parámetros (NO commitear)
- `logs/`: Directorio con logs detallados y mensajes guardados en formato .eml

### Características clave
- Acepta cualquier autenticación para debugging
- Logging detallado de todos los comandos SMTP
- Guarda todos los mensajes en formato .eml
- Relay opcional a Office 365 con autenticación moderna
- Sin TLS/SSL en el servidor local (para compatibilidad con impresoras viejas)

### Flujo de datos
1. Impresora envía correo al servidor local (puerto 2525)
2. Servidor registra todo el tráfico SMTP
3. Guarda mensaje en `logs/messages/`
4. Si relay está habilitado, reenvía a Office 365

## Important Notes

- Puerto por defecto: 2525 (evita conflictos con servicios existentes)
- Acepta conexiones desde cualquier IP (0.0.0.0)
- NO usar en producción - solo para debugging interno
- Verificar firewall de Windows para permitir conexiones entrantes