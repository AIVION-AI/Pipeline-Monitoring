FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 STORAGE_BACKEND=sqlite STORAGE_DIR=/app/data AUTO_SEED=false SCHEDULER_ENABLED=false
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p /app/data
EXPOSE 8000
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
