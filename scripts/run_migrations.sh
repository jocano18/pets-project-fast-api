#!/bin/bash
# Script para ejecutar migraciones manualmente dentro del contenedor

echo "Running Alembic migrations..."
alembic upgrade head

if [ $? -eq 0 ]; then
  echo "✓ Migrations completed successfully"
else
  echo "✗ Migrations failed"
  exit 1
fi

