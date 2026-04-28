FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY python-agent/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY python-agent/ .

RUN mkdir -p logs data

ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1

EXPOSE 50051 8000

CMD ["python", "-m", "src.grpc.server"]