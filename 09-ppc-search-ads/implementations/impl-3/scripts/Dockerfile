FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends curl cron && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY *.py .

# Scripts container: keep alive so n8n can exec into it via HTTP node or Execute Command node.
# Scheduled invocations are driven by n8n workflows (01-05-*.json).
# Override CMD to run a specific script when launching standalone:
#   docker compose run --rm scripts python campaign_monitor.py
CMD ["sleep", "infinity"]
