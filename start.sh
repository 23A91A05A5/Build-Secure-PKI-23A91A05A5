#!/bin/bash
# Start cron in background
cron

# Start FastAPI server
uvicorn main:app --host 0.0.0.0 --port 8080

