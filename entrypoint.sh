#!/bin/sh

: "${UVICORN_WORKERS:=3}"
: "${UVICORN_RELOAD:=false}"

CMD="gunicorn app.main:app -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8080"

if [ "$UVICORN_RELOAD" = "false" ]; then
  CMD="opentelemetry-instrument $CMD -w $UVICORN_WORKERS"
else
  CMD="uvicorn app.main:app --reload --host 0.0.0.0 --port 8080"
fi

echo "Running command: $CMD"
exec $CMD
