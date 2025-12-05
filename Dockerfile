#############################################
# Stage 1: Builder
#############################################
FROM python:3.11-slim AS builder

WORKDIR /app

# Copy and install dependencies into a temporary location
COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt


#############################################
# Stage 2: Runtime
#############################################
FROM python:3.11-slim

# Set timezone to UTC
ENV TZ=UTC

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        cron \
        tzdata \
    && rm -rf /var/lib/apt/lists/*

# Configure timezone
RUN ln -fs /usr/share/zoneinfo/UTC /etc/localtime && \
    dpkg-reconfigure -f noninteractive tzdata

WORKDIR /app

# Copy installed Python packages
COPY --from=builder /install /usr/local

# Copy entire project code
COPY . /app

# Create cron folder if not exists
RUN mkdir -p /etc/cron.d

# Copy cron job
COPY cron/cronjob /etc/cron.d/cronjob

# Set permissions
RUN chmod 0644 /etc/cron.d/cronjob && crontab /etc/cron.d/cronjob


# Create volume directories
RUN mkdir -p /data && mkdir -p /cron && chmod -R 755 /data /cron

VOLUME ["/data"]
VOLUME ["/cron"]

# Expose FastAPI port
EXPOSE 8080

# Start cron + API
#CMD cron && uvicorn main:app --host 0.0.0.0 --port 8080
CMD ["/app/start.sh"]

