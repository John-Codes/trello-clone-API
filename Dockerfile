FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Production environment variables (injected at runtime via Render env vars)
ENV DB_NAME=mystore
ENV WORKSPACE_ID=local
ENV REQUEST_TIMEOUT=20
ENV API_KEY=
ENV ALLOWED_ORIGINS=*
ENV ALLOWED_HOSTS=*

# Copy and install mongodb-crud from local source
COPY mongodb-crud ./mongodb-crud
RUN pip install --no-cache-dir ./mongodb-crud

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN adduser --disabled-password --gecos "" appuser

COPY . .
RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8003

CMD ["python", "main.py"]