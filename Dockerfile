# 1. Use Python 3.10 base
FROM python:3.10-slim-bullseye

# 2. Explicitly install Java 17 (Required for PySpark 4.x)
RUN apt-get update && \
    mkdir -p /usr/share/man/man1 && \
    apt-get install -y --no-install-recommends openjdk-17-jre-headless && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 3. Install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy all files
COPY . .

# 5. Expose FastAPI port
EXPOSE 8000

# 6. Run the app
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]