FROM python:3.13-slim

WORKDIR /app

# Dependencias del sistema necesarias para compilar psycopg2 y otras libs
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    build-essential \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Instalar Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="/root/.local/bin:$PATH"

# Copiar solo archivos de dependencias
COPY pyproject.toml /app/
# Si tienes poetry.lock, descomenta la siguiente línea:
# COPY poetry.lock /app/

# Desactivar creación de virtualenv
RUN poetry config virtualenvs.create false

# Instalar dependencias
RUN poetry install --no-interaction --no-ansi

# Copiar la app completa
COPY . .

EXPOSE 8000

# Hacer el script ejecutable
RUN chmod +x scripts/start.sh

CMD ["./scripts/start.sh"]
