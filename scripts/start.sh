#!/bin/bash
set -e

echo "=========================================="
echo "Starting Pets Backend Application"
echo "=========================================="

echo ""
echo "Step 1: Waiting for database to be ready..."
# Esperar hasta que la base de datos esté lista (máximo 30 intentos)
MAX_RETRIES=30
RETRY_COUNT=0

until pg_isready -h db -p 5432 -U postgres 2>/dev/null; do
  RETRY_COUNT=$((RETRY_COUNT + 1))
  if [ $RETRY_COUNT -ge $MAX_RETRIES ]; then
    echo "ERROR: Database is not available after $MAX_RETRIES attempts"
    exit 1
  fi
  echo "Database is unavailable - sleeping (attempt $RETRY_COUNT/$MAX_RETRIES)"
  sleep 2
done

echo "✓ Database is ready!"

echo ""
echo "Step 2: Running Alembic migrations..."
if alembic upgrade head; then
  echo "✓ Migrations completed successfully"
else
  echo "ERROR: Migrations failed"
  exit 1
fi

echo ""
echo "Step 3: Starting application..."
echo "=========================================="
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

