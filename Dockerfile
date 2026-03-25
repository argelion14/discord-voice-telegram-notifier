# Imagen base con Python 3.11 slim (ligera)
FROM python:3.11-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Copiar primero solo el requirements para aprovechar la caché de Docker
COPY requirements.txt .

# Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código
COPY discord_telegram_bot.py .

# Variables de entorno (se sobreescriben en runtime con --env-file o -e)
ENV DISCORD_TOKEN="0000000000000000000000000000000000000000000000"
ENV TELEGRAM_BOT_TOKEN="0000000000:AAH-XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX"
ENV TELEGRAM_CHAT_ID="-0000000000000"

# Arrancar el bot
CMD ["python", "discord_telegram_bot.py"]
