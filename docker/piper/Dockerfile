FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends espeak-ng curl && \
    pip install --no-cache-dir piper-tts fastapi uvicorn numpy onnxruntime && \
    rm -rf /var/lib/apt/lists/*

COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

COPY server.py /app/server.py

EXPOSE 5000

ENTRYPOINT ["/app/entrypoint.sh"]
