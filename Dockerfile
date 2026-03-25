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

# Arrancar el bot
CMD ["python", "discord_telegram_bot.py"]
