# Build from the repository root:  docker build -f server/Dockerfile .
# Demo runs only behind StudioHub, which installs it from its catalog.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEMO_DATA_DIR=/data

RUN useradd --system --uid 10001 --home-dir /app demo
WORKDIR /app

COPY server/pyproject.toml server/README.md ./server/
COPY server/studioapps/demo ./server/studioapps/demo
RUN pip install --no-cache-dir ./server && mkdir -p /data && chown demo /data

USER demo
VOLUME ["/data"]
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/_studio/health')"

CMD ["studio-demo", "serve", "--host", "0.0.0.0", "--port", "8080"]
