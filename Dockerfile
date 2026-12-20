FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --system --uid 10001 --no-create-home notifier \
    && mkdir /data && chown notifier /data
COPY app ./app
ARG VERSION=dev
ARG COMMIT
ARG BUILD_DATE
ARG APP_REPOSITORY=argelion14/discord-voice-telegram-notifier
ENV APP_VERSION=$VERSION APP_COMMIT=$COMMIT APP_BUILD_DATE=$BUILD_DATE APP_REPOSITORY=$APP_REPOSITORY
LABEL org.opencontainers.image.version=$VERSION \
      org.opencontainers.image.revision=$COMMIT \
      org.opencontainers.image.created=$BUILD_DATE \
      org.opencontainers.image.source="https://github.com/${APP_REPOSITORY}"
USER notifier
EXPOSE 8080
CMD ["python", "-m", "uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8080", "--no-access-log", "--no-proxy-headers"]
