# 🧠 PETS APP

Backend desarrollado con **FastAPI**, **PostgreSQL** y **Docker**, diseñado para **gestionar y optimizar la creación de mallas horarias** mediante algoritmos inteligentes.

---

## 🧩 Requisitos previos

Asegúrate de tener instalado en tu sistema:

- 🐳 **Docker**
- ⚙️ **Docker Compose**
- 🐍 *(Opcional)* **Python 3.11+** — para ejecutar scripts o comandos locales.

---

## ⚙️ Variables de entorno

Copia el archivo de ejemplo y crea tu `.env`:
    ```bash
    cp .env.example .env

## 🔐 Secret Key

- En desarrollo, todos usamos la misma clave:
  SECRET_KEY=dev-key-pets-backend-fastapi
- En producción, genera una nueva con:
  python -c "import secrets; print(secrets.token_hex(32))"

## 🐘 Levantar servicios

docker-compose up -d

Una vez levantados los servicios, accede a la documentación interactiva en:
    👉 http://localhost:8000/docs

## 📋 Comandos útiles

| Acción                            | Comando                                                          |
| ---------------------------------- | ---------------------------------------------------------------- |
| 🔍 Ver logs del backend            | `docker-compose logs -f app`                                   |
| 🧱 Detener servicios               | `docker-compose down`                                          |
| 🗄️ Ingresar a la base de datos   | `docker-compose exec db psql -U postgres -d jdd_schedules_dev` |
| 💻 Shell dentro del contenedor app | `docker-compose exec app bash`                                 |

---

## 🧩 Creación de módulos

Para crear y gestionar módulos automáticamente, consulta la guía:

📘 guia_modulos.md

Allí encontrarás el paso a paso para generar modelos, esquemas, servicios y rutas con el script create_module.py.
-------------------------------------------------------------------------------------------------------------------
