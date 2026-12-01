# --- Stage 1: Dependency Builder ---
FROM python:3.11-slim AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# --- Stage 2: Hardened Non-Root Runtime ---
FROM python:3.11-slim AS runner

WORKDIR /app
RUN groupadd -g 10001 appgroup \
    && useradd -u 10001 -g appgroup -m -s /bin/false appuser

COPY --from=builder /root/.local /home/appuser/.local
COPY app.py .
RUN chown -R appuser:appgroup /app /home/appuser

ENV PATH="/home/appuser/.local/bin:${PATH}" \
    PORT=5000 \
    APP_VERSION=1.0.0

USER appuser
EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/healthz')" || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "3", "app:app"]
