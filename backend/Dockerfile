FROM python:3.12-slim
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends gdal-bin libgdal-dev libgeos-dev libproj-dev \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir --index-url https://pypi.org/simple --timeout 600 --retries 10 -r requirements.txt
COPY manage.py .
COPY config ./config
COPY apps ./apps
COPY services ./services
COPY app ./app
COPY migrations ./migrations
COPY alembic.ini .
EXPOSE 10000
CMD ["sh", "-c", "export DJANGO_ENABLED=\"${DJANGO_ENABLED:-true}\" USE_GEODJANGO=\"${USE_GEODJANGO:-true}\" ENVIRONMENT=\"${ENVIRONMENT:-production}\" DJANGO_ALLOWED_HOSTS=\"${DJANGO_ALLOWED_HOSTS:-.onrender.com,localhost,127.0.0.1}\"; if [ \"${DJANGO_ENABLED}\" = \"true\" ]; then python manage.py migrate --noinput && python manage.py collectstatic --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-10000} --workers ${WEB_CONCURRENCY:-2}; else uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}; fi"]
