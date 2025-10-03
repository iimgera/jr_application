# Dockerfile
FROM python:3.11-slim

# Настройки Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Рабочая директория
WORKDIR /judge_reserve_application

# Системные зависимости (psycopg2-binary не требует gcc, оставлю тонко)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    bash \
    && rm -rf /var/lib/apt/lists/*

# Зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Код
COPY . .

## Uvicorn слушает на 0.0.0.0
#EXPOSE 8004
#
## Запуск: сначала миграции, потом сервер
#CMD alembic upgrade head && uvicorn src.main:app --host 0.0.0.0 --port 8004
