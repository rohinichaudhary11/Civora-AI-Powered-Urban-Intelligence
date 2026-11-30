FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --timeout 180 --retries 5 -r requirements.txt
COPY app ./app
COPY migrations ./migrations
COPY alembic.ini .
EXPOSE 8001
CMD ["sh", "-c", "timeout 45s alembic upgrade head || echo 'Database migration deferred'; uvicorn app.main:app --host 0.0.0.0 --port 8001"]
