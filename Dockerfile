FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install mongodb-crud from GitHub (avoids local copy issues)
RUN pip install --no-cache-dir git+https://github.com/John-Codes/mongodb-crud.git

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN adduser --disabled-password --gecos "" appuser

COPY . .
RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8003

CMD ["python", "main.py"]
