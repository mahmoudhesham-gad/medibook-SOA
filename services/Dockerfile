FROM python:3.12-slim

ARG SERVICE_PATH

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY ${SERVICE_PATH}/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ${SERVICE_PATH}/app/ .

CMD ["python", "app.py"]
