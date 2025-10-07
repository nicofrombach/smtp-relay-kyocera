#!/usr/bin/env python3
"""
Módulo para hacer relay a Office 365 usando OAuth2
"""

import json
import base64
import logging
from msal import ConfidentialClientApplication
import requests
from email import message_from_bytes
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

logger = logging.getLogger(__name__)

class Office365OAuth2Relay:
    """Relay usando Microsoft Graph API con OAuth2"""
    
    def __init__(self):
        self.client_id = os.getenv('MICROSOFT_CLIENT_ID', '')
        self.client_secret = os.getenv('MICROSOFT_CLIENT_SECRET', '')
        self.tenant_id = os.getenv('MICROSOFT_TENANT_ID', '')
        self.authority = f"https://login.microsoftonline.com/{self.tenant_id}"
        self.scope = ["https://graph.microsoft.com/.default"]
        
        # Usuario que enviará los correos (necesitas configurar esto)
        self.sender_email = os.getenv('SENDER_EMAIL', '')
        
        # Inicializar cliente MSAL
        self.app = ConfidentialClientApplication(
            self.client_id,
            authority=self.authority,
            client_credential=self.client_secret
        )
        
        logger.info(f"OAuth2 Relay configurado para tenant: {self.tenant_id}")
        logger.info(f"Sender email: {self.sender_email}")
    
    def get_access_token(self):
        """Obtiene un token de acceso usando client credentials"""
        try:
            result = self.app.acquire_token_silent(self.scope, account=None)
            if not result:
                logger.info("Token no encontrado en cache, solicitando nuevo...")
                result = self.app.acquire_token_for_client(scopes=self.scope)
            
            if "access_token" in result:
                logger.debug("Token de acceso obtenido exitosamente")
                return result["access_token"]
            else:
                logger.error(f"Error obteniendo token: {result.get('error')}")
                logger.error(f"Descripción: {result.get('error_description')}")
                return None
        except Exception as e:
            logger.error(f"Excepción obteniendo token: {e}", exc_info=True)
            return None
    
    def send_via_graph(self, envelope, email_content):
        """Envía el correo usando Microsoft Graph API"""
        try:
            token = self.get_access_token()
            if not token:
                logger.error("No se pudo obtener token de acceso")
                return False
            
            # Parsear el mensaje
            msg = message_from_bytes(email_content)
            
            # Preparar el mensaje para Graph API
            message_body = {
                "message": {
                    "subject": msg.get("Subject", "Sin asunto"),
                    "body": {
                        "contentType": "Text",
                        "content": self._get_text_content(msg)
                    },
                    "toRecipients": [
                        {"emailAddress": {"address": addr}} for addr in envelope.rcpt_tos
                    ],
                    "from": {
                        "emailAddress": {
                            "address": self.sender_email
                        }
                    }
                },
                "saveToSentItems": "false"
            }
            
            # Headers
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            
            # URL para enviar correo
            send_mail_url = f'https://graph.microsoft.com/v1.0/users/{self.sender_email}/sendMail'
            
            logger.info(f"Enviando correo via Graph API...")
            logger.debug(f"De: {self.sender_email}")
            logger.debug(f"Para: {envelope.rcpt_tos}")
            logger.debug(f"Asunto: {msg.get('Subject', 'Sin asunto')}")
            
            # Enviar
            response = requests.post(
                send_mail_url,
                headers=headers,
                json=message_body
            )
            
            if response.status_code == 202:
                logger.info("[OK] Correo enviado exitosamente via Microsoft Graph")
                return True
            else:
                logger.error(f"Error enviando correo: {response.status_code}")
                logger.error(f"Respuesta: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error en send_via_graph: {e}", exc_info=True)
            return False
    
    def _get_text_content(self, msg):
        """Extrae el contenido de texto del mensaje"""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    payload = part.get_payload(decode=True)
                    if payload:
                        return payload.decode('utf-8', errors='replace')
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                return payload.decode('utf-8', errors='replace')
        return "Contenido no disponible"


# Función alternativa para SMTP con OAuth2 (más compleja)
def send_smtp_oauth2(envelope, email_content):
    """
    Envía usando SMTP con autenticación OAuth2
    Nota: Esto requiere configuración adicional en Azure AD
    """
    import smtplib
    import base64
    
    try:
        # Esta implementación requiere:
        # 1. Habilitar SMTP AUTH en el tenant
        # 2. Configurar permisos SMTP.Send
        # Por ahora usamos Graph API que es más simple
        
        logger.info("SMTP con OAuth2 no implementado, usando Graph API")
        relay = Office365OAuth2Relay()
        return relay.send_via_graph(envelope, email_content)
        
    except Exception as e:
        logger.error(f"Error en SMTP OAuth2: {e}", exc_info=True)
        return False