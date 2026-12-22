FROM python:3.12-slim

ARG INSTALL_LIVE_ASR=false

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AURALIS_ENV=production \
    AURALIS_DB_PATH=/var/lib/auralis/auralis_local.db \
    UVICORN_WORKERS=2

WORKDIR /app

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir fastapi uvicorn pydantic websockets \
    && if [ "$INSTALL_LIVE_ASR" = "true" ]; then \
         pip install --no-cache-dir faster-whisper; \
       fi

RUN groupadd --system --gid 1000 auralis \
    && useradd --system --uid 1000 --gid auralis --home-dir /home/auralis --create-home auralis

COPY packages/ /app/packages/
COPY services/api-bff/ /app/services/api-bff/
COPY vision/capability-matrix.json /app/vision/capability-matrix.json
COPY data/ /app/data/
COPY mml/ /app/mml/
COPY labs/ /app/labs/

RUN mkdir -p /var/lib/auralis \
    && chown -R auralis:auralis /var/lib/auralis /app

USER auralis

WORKDIR /app/services/api-bff

EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/readyz')"]

CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers ${UVICORN_WORKERS:-2}"]
