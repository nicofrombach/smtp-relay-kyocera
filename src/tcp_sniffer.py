#!/usr/bin/env python3
"""
Sniffer TCP para detectar cualquier intento de conexión
Útil para debugging de dispositivos que no se conectan
"""

import socket
import threading
import sys
from datetime import datetime

def handle_client(client_socket, address, port):
    """Maneja cada conexión entrante"""
    print("=" * 70)
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] NUEVA CONEXIÓN")
    print(f"Cliente: {address[0]}:{address[1]}")
    print(f"Puerto local: {port}")
    print("-" * 70)
    
    try:
        # Intentar recibir datos
        client_socket.settimeout(10)  # Timeout de 10 segundos
        
        # Enviar banner SMTP simple
        banner = b"220 Debug SMTP Server Ready\r\n"
        client_socket.send(banner)
        print(f"Enviado: {banner.decode('utf-8', errors='replace').strip()}")
        
        # Recibir y mostrar todo lo que envíe el cliente
        while True:
            data = client_socket.recv(4096)
            if not data:
                print("Cliente cerró la conexión")
                break
                
            # Mostrar datos en diferentes formatos
            print(f"\nDATOS RECIBIDOS ({len(data)} bytes):")
            print(f"  ASCII: {data.decode('utf-8', errors='replace').strip()}")
            print(f"  HEX: {data.hex()}")
            print(f"  RAW: {repr(data)}")
            
            # Responder con OK genérico
            response = b"250 OK\r\n"
            client_socket.send(response)
            print(f"Enviado: {response.decode('utf-8', errors='replace').strip()}")
            
    except socket.timeout:
        print("Timeout esperando datos del cliente")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client_socket.close()
        print("=" * 70)
        print()

def start_sniffer(ports):
    """Inicia sniffers en múltiples puertos"""
    servers = []
    
    for port in ports:
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(('0.0.0.0', port))
            server.listen(5)
            servers.append((server, port))
            print(f"[OK] Escuchando en puerto {port}")
        except Exception as e:
            print(f"[ERROR] No se pudo abrir puerto {port}: {e}")
    
    if not servers:
        print("No se pudo abrir ningún puerto")
        return
    
    print("\n" + "=" * 70)
    print("TCP SNIFFER ACTIVO")
    print("Esperando conexiones...")
    print("Presiona Ctrl+C para detener")
    print("=" * 70 + "\n")
    
    # Manejar conexiones en threads separados
    def accept_connections(server, port):
        while True:
            try:
                client_socket, address = server.accept()
                thread = threading.Thread(
                    target=handle_client,
                    args=(client_socket, address, port)
                )
                thread.daemon = True
                thread.start()
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error en puerto {port}: {e}")
    
    # Crear threads para cada servidor
    threads = []
    for server, port in servers:
        thread = threading.Thread(
            target=accept_connections,
            args=(server, port)
        )
        thread.daemon = True
        thread.start()
        threads.append(thread)
    
    # Esperar hasta Ctrl+C
    try:
        while True:
            threading.Event().wait(1)
    except KeyboardInterrupt:
        print("\n\nDeteniendo sniffers...")
        for server, port in servers:
            server.close()
        print("Sniffers detenidos")

if __name__ == "__main__":
    # Puertos comunes para SMTP
    ports = [25, 465, 587, 2525]
    
    if len(sys.argv) > 1:
        # Usar puertos especificados por el usuario
        ports = [int(p) for p in sys.argv[1:]]
    
    print(f"Iniciando TCP Sniffer en puertos: {ports}")
    print("Configura la impresora para usar la IP de este equipo")
    print()
    
    start_sniffer(ports)