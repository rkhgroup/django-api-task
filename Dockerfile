FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/

ENV DJANGO_DEBUG=0
ENV DJANGO_ALLOWED_HOSTS=*
ENV ACCESS_MINUTES=120
ENV REFRESH_DAYS=14

RUN python manage.py collectstatic --noinput || true

CMD gunicorn config.wsgi:application --bind 0.0.0.0:8000
