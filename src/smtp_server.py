#!/usr/bin/env python3
"""
Servidor SMTP de debugging para impresora Kyocera KM2050
Recibe correos y hace relay hacia Office 365
"""

import asyncio
import logging
import sys
import os
import smtplib
import email
import email.utils
from datetime import datetime
from pathlib import Path
from aiosmtpd.controller import Controller
from aiosmtpd.smtp import SMTP as SMTPProtocol
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.message import EmailMessage
import colorlog
from dotenv import load_dotenv
# Importar módulo OAuth2 si está disponible
try:
    from office365_relay import Office365OAuth2Relay
    oauth2_available = True
except ImportError:
    oauth2_available = False

# Configurar logging con colores
def setup_logging():
    """Configura logging detallado con colores para mejor debugging"""
    
    # Crear directorio de logs si no existe
    log_dir = Path(__file__).parent.parent / 'logs'
    log_dir.mkdir(exist_ok=True)
    
    # Obtener nivel de log desde variable de entorno
    log_level_name = os.getenv('LOG_LEVEL', 'INFO').upper()
    log_level = getattr(logging, log_level_name, logging.INFO)
    
    # Formato para archivo
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Formato con colores para consola
    console_formatter = colorlog.ColoredFormatter(
        '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        }
    )
    
    # Handler para archivo
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_handler = logging.FileHandler(
        log_dir / f'smtp_debug_{timestamp}.log',
        encoding='utf-8'
    )
    file_handler.setFormatter(file_formatter)
    file_handler.setLevel(log_level)
    
    # Handler para consola
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(log_level)
    
    # Configurar logger principal
    logger = logging.getLogger()
    logger.setLevel(log_level)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()

class DebugSMTPHandler:
    """Handler personalizado para debugging completo del SMTP"""
    
    def __init__(self):
        load_dotenv()
        self.office365_host = os.getenv('OFFICE365_HOST', 'smtp.office365.com')
        self.office365_port = int(os.getenv('OFFICE365_PORT', '587'))
        self.office365_user = os.getenv('OFFICE365_USER', '')
        self.office365_password = os.getenv('OFFICE365_PASSWORD', '')
        self.relay_enabled = os.getenv('RELAY_ENABLED', 'false').lower() == 'true'
        
        logger.info(f"=== CONFIGURACIÓN ===")
        logger.info(f"Relay habilitado: {self.relay_enabled}")
        logger.info(f"Office365 Host: {self.office365_host}")
        logger.info(f"Office365 Port: {self.office365_port}")
        logger.info(f"Office365 User: {self.office365_user}")
        logger.info("=" * 50)
    
    async def handle_CONNECT(self, server, session, envelope):
        """Registra todas las conexiones entrantes"""
        logger.info("=" * 50)
        logger.info(f"NUEVA CONEXIÓN DETECTADA")
        logger.info(f"Cliente IP: {session.peer[0]}")
        logger.info(f"Cliente Puerto: {session.peer[1]}")
        logger.info(f"Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 50)
        return None
        
    async def handle_RCPT(self, server, session, envelope, address, rcpt_options):
        """Maneja el comando RCPT TO"""
        logger.info(f"RCPT TO: {address}")
        logger.debug(f"  Opciones: {rcpt_options}")
        envelope.rcpt_tos.append(address)
        return '250 OK'
    
    async def handle_DATA(self, server, session, envelope):
        """Maneja el comando DATA - aquí llegan los correos completos"""
        logger.info("=" * 70)
        logger.info("CORREO RECIBIDO - ANÁLISIS COMPLETO")
        logger.info("=" * 70)
        
        # Información de la sesión
        logger.info(f"SESIÓN:")
        logger.info(f"  Cliente: {session.peer}")
        logger.info(f"  Hostname: {getattr(session, 'hostname', 'N/A')}")
        
        # Información del sobre (envelope)
        logger.info(f"ENVELOPE:")
        logger.info(f"  De: {envelope.mail_from}")
        logger.info(f"  Para: {envelope.rcpt_tos}")
        
        # Contenido crudo para debugging
        logger.debug("CONTENIDO CRUDO (primeros 1000 caracteres):")
        content_preview = envelope.content.decode('utf-8', errors='replace')[:1000]
        logger.debug(content_preview)
        logger.debug("..." if len(envelope.content) > 1000 else "")
        
        # Parsear el mensaje
        try:
            msg = email.message_from_bytes(envelope.content)
            
            # Headers del mensaje
            logger.info("HEADERS DEL MENSAJE:")
            for header, value in msg.items():
                logger.info(f"  {header}: {value}")
            
            # Información del cuerpo
            logger.info("CUERPO DEL MENSAJE:")
            if msg.is_multipart():
                logger.info("  Tipo: Multipart")
                for i, part in enumerate(msg.walk()):
                    content_type = part.get_content_type()
                    logger.info(f"  Parte {i}: {content_type}")
                    if content_type == "text/plain":
                        body = part.get_payload(decode=True)
                        if body:
                            logger.debug(f"    Texto: {body.decode('utf-8', errors='replace')[:200]}...")
            else:
                logger.info("  Tipo: Simple")
                body = msg.get_payload(decode=True)
                if body:
                    logger.debug(f"  Contenido: {body.decode('utf-8', errors='replace')[:500]}...")
            
            # Guardar el mensaje completo en archivo
            self._save_message(envelope, msg)
            
            # Intentar relay si está habilitado
            if self.relay_enabled:
                await self._relay_to_office365(envelope, msg)
            else:
                logger.info("Relay deshabilitado - mensaje solo guardado localmente")
                
        except Exception as e:
            logger.error(f"Error procesando mensaje: {e}", exc_info=True)
            return '500 Error procesando mensaje'
        
        logger.info("=" * 70)
        logger.info("FIN DEL ANÁLISIS")
        logger.info("=" * 70)
        
        return '250 Message accepted for delivery'
    
    def _save_message(self, envelope, msg):
        """Guarda el mensaje en un archivo para análisis posterior"""
        try:
            # Crear directorio para mensajes si no existe
            msg_dir = Path(__file__).parent.parent / 'logs' / 'messages'
            msg_dir.mkdir(exist_ok=True)
            
            # Nombre de archivo con timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            filename = msg_dir / f'msg_{timestamp}.eml'
            
            # Guardar el mensaje
            with open(filename, 'wb') as f:
                f.write(envelope.content)
            
            logger.info(f"Mensaje guardado en: {filename}")
            
        except Exception as e:
            logger.error(f"Error guardando mensaje: {e}", exc_info=True)
    
    def _prepare_message_for_relay(self, msg, envelope):
        """Prepara el mensaje para evitar detección de spam/suplantación"""
        try:
            # Si no hay asunto, agregar uno predeterminado
            if not msg.get('Subject') or msg.get('Subject').strip() == '':
                msg['Subject'] = f'Escaneo desde Kyocera - {datetime.now().strftime("%Y-%m-%d %H:%M")}'
                logger.info(f"Asunto agregado: {msg['Subject']}")
            
            # Verificar y agregar cuerpo si está vacío
            body_added = False
            if msg.is_multipart():
                # Buscar y modificar la parte de texto existente
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True)
                        if not body or not body.strip():
                            # Establecer el contenido en la parte existente
                            part.set_payload("Escaneo Kyocera Ingenieria Agira", charset='utf-8')
                            logger.info("Cuerpo de mensaje agregado: Escaneo Kyocera Ingenieria Agira")
                            body_added = True
                            break
                
                # Si no hay parte de texto en absoluto, convertir a mensaje simple
                if not body_added:
                    # Buscar si realmente no hay contenido
                    has_content = False
                    for part in msg.walk():
                        if part.get_content_maintype() != 'multipart':
                            content = part.get_payload(decode=True)
                            if content and content.strip():
                                has_content = True
                                break
                    
                    if not has_content:
                        # Convertir a mensaje simple con texto
                        msg.set_payload("Escaneo Kyocera Ingenieria Agira", charset='utf-8')
                        del msg['Content-Type']
                        msg['Content-Type'] = 'text/plain; charset=utf-8'
                        logger.info("Cuerpo de mensaje agregado: Escaneo Kyocera Ingenieria Agira")
            else:
                # Mensaje simple - verificar si tiene contenido
                body = msg.get_payload(decode=True)
                if not body or not body.strip():
                    # Reemplazar con mensaje predeterminado
                    msg.set_payload("Escaneo Kyocera Ingenieria Agira", charset='utf-8')
                    logger.info("Cuerpo de mensaje agregado: Escaneo Kyocera Ingenieria Agira")
            
            # Eliminar o modificar headers problemáticos
            headers_to_remove = ['X-Originating-IP', 'X-Mailer']
            for header in headers_to_remove:
                if header in msg:
                    del msg[header]
            
            # Agregar headers para mejorar entregabilidad
            msg['X-Scanner-Origin'] = 'Kyocera KM-1650 Internal Scanner'
            msg['X-Relay-Server'] = 'SMTP Relay Docker Service'
            msg['X-Original-Sender'] = envelope.mail_from
            
            # Modificar el From si es necesario para evitar suplantación
            original_from = msg.get('From', '')
            if '@agira.com.ar' in original_from.lower():
                # Agregar indicador de que viene del scanner
                if 'scanner' not in original_from.lower():
                    msg.replace_header('From', f'Scanner Kyocera <{original_from}>')
                    logger.info(f"From modificado a: {msg['From']}")
            
            # Agregar Reply-To si no existe
            if not msg.get('Reply-To'):
                msg['Reply-To'] = envelope.mail_from
            
            # Agregar header de autenticación SPF
            msg['Received-SPF'] = 'Pass (servidor interno autorizado)'
            
            # Si el mensaje es muy viejo (fecha incorrecta), actualizar
            date_header = msg.get('Date', '')
            if '2004' in date_header or '2003' in date_header:
                msg.replace_header('Date', email.utils.formatdate(localtime=True))
                logger.info("Fecha actualizada al timestamp actual")
            
        except Exception as e:
            logger.warning(f"Error preparando mensaje: {e}")
        
        return msg
    
    async def _relay_to_office365(self, envelope, msg):
        """Hace relay del mensaje hacia Office 365"""
        logger.info("Intentando relay hacia Office 365...")
        
        try:
            # Modificar el mensaje para evitar detección de spam/suplantación
            msg = self._prepare_message_for_relay(msg, envelope)
            
            # Primero intentar con OAuth2 si está disponible
            if oauth2_available and os.getenv('USE_OAUTH2', 'true').lower() == 'true':
                logger.info("Usando OAuth2 con Microsoft Graph API...")
                oauth_relay = Office365OAuth2Relay()
                success = oauth_relay.send_via_graph(envelope, envelope.content)
                if success:
                    logger.info("[OK] Mensaje enviado exitosamente via OAuth2/Graph API")
                    return
                else:
                    logger.warning("OAuth2 falló, intentando métodos alternativos...")
            
            # Si no hay OAuth2 o falló, intentar otros métodos
            use_auth = self.office365_user and self.office365_password
            
            # Si no hay credenciales, usar puerto 25 sin TLS
            if not use_auth:
                logger.info("Intentando relay sin autenticación (conector SMTP)...")
                # Para conectores SMTP en Office 365, usar puerto 25
                with smtplib.SMTP('agira-com-ar.mail.protection.outlook.com', 25) as server:
                    logger.debug(f"Conectando a agira-com-ar.mail.protection.outlook.com:25")
                    
                    # NO usar TLS para conectores
                    # NO autenticar
                    
                    # Enviar mensaje
                    server.send_message(msg, 
                                       from_addr=envelope.mail_from,
                                       to_addrs=envelope.rcpt_tos)
                    
                    logger.info("[OK] Mensaje enviado exitosamente a Office 365 (sin auth)")
            else:
                # Con autenticación (método tradicional)
                with smtplib.SMTP(self.office365_host, self.office365_port) as server:
                    logger.debug(f"Conectando a {self.office365_host}:{self.office365_port}")
                    
                    # Iniciar TLS
                    server.starttls()
                    logger.debug("TLS iniciado")
                    
                    # Autenticar
                    server.login(self.office365_user, self.office365_password)
                    logger.debug(f"Autenticado como {self.office365_user}")
                    
                    # Enviar mensaje
                    server.send_message(msg, 
                                       from_addr=envelope.mail_from,
                                       to_addrs=envelope.rcpt_tos)
                    
                    logger.info("[OK] Mensaje enviado exitosamente a Office 365 (con auth)")
                
        except Exception as e:
            logger.error(f"[ERROR] Error haciendo relay: {e}", exc_info=True)

class DebugSMTPProtocol(SMTPProtocol):
    """Protocolo SMTP personalizado para debugging"""
    
    def __init__(self, handler, **kwargs):
        super().__init__(handler, **kwargs)
        self.handler = handler
    
    async def smtp_EHLO(self, hostname):
        """Maneja comando EHLO con debugging"""
        logger.debug(f"EHLO recibido de: {hostname}")
        await super().smtp_EHLO(hostname)
    
    async def smtp_HELO(self, hostname):
        """Maneja comando HELO con debugging"""
        logger.debug(f"HELO recibido de: {hostname}")
        await super().smtp_HELO(hostname)
    
    async def smtp_MAIL(self, arg):
        """Maneja comando MAIL FROM con debugging"""
        logger.debug(f"MAIL FROM: {arg}")
        await super().smtp_MAIL(arg)
    
    async def smtp_AUTH(self, arg):
        """Maneja comando AUTH con debugging"""
        logger.debug(f"AUTH recibido: {arg}")
        # Por ahora aceptamos cualquier autenticación para debugging
        await self.push('235 2.7.0 Authentication successful')

def main():
    """Función principal"""
    logger.info("=" * 70)
    logger.info("SERVIDOR SMTP DE DEBUGGING")
    logger.info("Diseñado para impresora Kyocera KM2050")
    logger.info("=" * 70)
    
    # Configuración del servidor
    # En Windows, usar la IP específica o dejar vacío para todas las interfaces
    host = os.getenv('SMTP_HOST', '')  # Vacío = escuchar en todas las interfaces
    port = int(os.getenv('SMTP_PORT', '25'))  # Cambiado a puerto 25 para KM-1650
    
    # Crear handler y controller
    handler = DebugSMTPHandler()
    
    # Crear controller
    controller = Controller(
        handler,
        hostname=host,
        port=port
    )
    
    # Iniciar servidor
    controller.start()
    logger.info(f"Servidor SMTP escuchando en {host or 'todas las interfaces'}:{port}")
    logger.info("Presiona Ctrl+C para detener")
    logger.info("")
    logger.info("CONFIGURACIÓN DE LA IMPRESORA:")
    logger.info(f"  - Servidor SMTP: Tu IP (ej: 150.1.100.172)")
    logger.info(f"  - Puerto: {port}")
    logger.info("  - Autenticación: No requerida (para debugging)")
    logger.info("  - TLS/SSL: Deshabilitado")
    logger.info("=" * 70)
    
    try:
        # Mantener el servidor corriendo
        asyncio.get_event_loop().run_forever()
    except KeyboardInterrupt:
        logger.info("\nDeteniendo servidor...")
        controller.stop()
        logger.info("Servidor detenido")

if __name__ == "__main__":
    main()