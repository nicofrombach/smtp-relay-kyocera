FROM python:3.11-slim

# Información del mantenedor
LABEL maintainer="SMTP Relay for Kyocera"
LABEL description="Servidor SMTP para relay de impresoras antiguas a Office 365"

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Establecer directorio de trabajo
WORKDIR /app

# Copiar archivos de requisitos
COPY requirements.txt requirements_oauth.txt ./

# Instalar dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir -r requirements_oauth.txt

# Crear directorios necesarios
RUN mkdir -p /app/logs/messages /app/config

# Copiar código fuente
COPY src/ ./src/

# Copiar configuración de ejemplo
COPY .env.example ./config/.env.example

# Variables de entorno por defecto
ENV SMTP_HOST=0.0.0.0 \
    SMTP_PORT=25 \
    RELAY_ENABLED=true \
    OFFICE365_HOST=smtp.office365.com \
    OFFICE365_PORT=587 \
    USE_OAUTH2=false \
    LOG_LEVEL=INFO \
    PYTHONUNBUFFERED=1

# Exponer puerto SMTP
EXPOSE 25

# Volúmenes para logs y configuración
VOLUME ["/app/logs", "/app/config"]

# Healthcheck
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import socket; s=socket.socket(); s.connect(('localhost', 25)); s.close()"

# Comando de inicio
CMD ["python", "-u", "src/smtp_server.py"]