FROM python:3.12-slim

ARG SERVICE_PATH

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY ${SERVICE_PATH}/requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt

COPY ${SERVICE_PATH}/app/ .

CMD ["python", "app.py"]
