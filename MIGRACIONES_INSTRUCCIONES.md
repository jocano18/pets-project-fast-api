# Instrucciones para Ejecutar Migraciones

## Problema
Si ves el error `relation "pets" does not exist`, significa que las migraciones no se han ejecutado en la base de datos.

## Solución Rápida (Contenedor ya corriendo)

### Opción 1: Ejecutar migraciones dentro del contenedor
```bash
docker-compose exec app alembic upgrade head
```

O si el script está disponible:
```bash
docker-compose exec app ./scripts/run_migrations.sh
```

### Opción 2: Reconstruir el contenedor (Recomendado)
```bash
# Detener contenedores
docker-compose down

# Reconstruir imagen (para incluir el nuevo script de inicio)
docker-compose build

# Iniciar contenedores (el script ejecutará migraciones automáticamente)
docker-compose up
```

## Verificar que las migraciones se aplicaron

### Verificar tablas en la base de datos:
```bash
docker-compose exec db psql -U postgres -d jdd_schedules_dev -c "\dt"
```

Deberías ver:
- donations
- pets
- adoption_applications
- vaccines

### Verificar estado de migraciones:
```bash
docker-compose exec app alembic current
docker-compose exec app alembic history
```

## Script de Inicio Automático

El script `scripts/start.sh` ahora:
1. Espera a que la base de datos esté lista
2. Ejecuta las migraciones automáticamente
3. Inicia la aplicación

Este script se ejecuta automáticamente cuando inicias el contenedor con el Dockerfile actualizado.

## Notas

- Si el contenedor ya estaba corriendo antes de actualizar el Dockerfile, necesitarás reconstruirlo o ejecutar las migraciones manualmente.
- Las migraciones se ejecutan automáticamente en cada inicio del contenedor (si usas el script de inicio actualizado).

