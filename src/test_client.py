#!/usr/bin/env python3
"""
Cliente de prueba para el servidor SMTP
Simula el envío de un correo como lo haría la impresora
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import sys
import argparse

def send_test_email(host='localhost', port=2525, from_addr='scanner@kyocera.local', 
                   to_addr='test@example.com', subject='Test desde Kyocera'):
    """Envía un correo de prueba al servidor SMTP"""
    
    print(f"Conectando a {host}:{port}...")
    
    try:
        # Crear mensaje
        msg = MIMEMultipart()
        msg['From'] = from_addr
        msg['To'] = to_addr
        msg['Subject'] = subject
        
        # Cuerpo del mensaje
        body = """Este es un mensaje de prueba simulando el scanner Kyocera KM2050.
        
Documento escaneado adjunto.

---
Kyocera KM2050
Scanner Service"""
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Conectar y enviar
        with smtplib.SMTP(host, port) as server:
            # No usar TLS para pruebas locales
            # server.starttls()
            
            # La impresora probablemente no use autenticación
            # o use AUTH PLAIN/LOGIN simple
            
            # Enviar mensaje
            server.send_message(msg)
            
        print("[OK] Mensaje enviado exitosamente")
        print(f"  De: {from_addr}")
        print(f"  Para: {to_addr}")
        print(f"  Asunto: {subject}")
        return True
        
    except Exception as e:
        print(f"[ERROR] Error enviando mensaje: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Cliente de prueba SMTP')
    parser.add_argument('--host', default='localhost', help='Host del servidor SMTP')
    parser.add_argument('--port', type=int, default=2525, help='Puerto del servidor SMTP')
    parser.add_argument('--from', dest='from_addr', default='scanner@kyocera.local',
                       help='Dirección de origen')
    parser.add_argument('--to', default='test@example.com', help='Dirección de destino')
    parser.add_argument('--subject', default='Test desde Kyocera', help='Asunto del mensaje')
    
    args = parser.parse_args()
    
    success = send_test_email(
        host=args.host,
        port=args.port,
        from_addr=args.from_addr,
        to_addr=args.to,
        subject=args.subject
    )
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()