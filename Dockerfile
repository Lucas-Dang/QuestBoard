# Lightweight Python
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Needed for SQLCipher + argon2 build
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libffi-dev libssl-dev pkg-config \
    libsqlcipher-dev sqlcipher \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps
COPY requirements.txt .
RUN python -m pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# App code will be mounted at runtime
COPY . .

# Non-root user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

# Default test command (we’ll change later)
CMD ["python", "-c", "print('Questboard container is ready')"]
