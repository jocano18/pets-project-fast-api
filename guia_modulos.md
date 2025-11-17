## 🧩 Guía para Crear y Registrar Módulos Automáticamente

Esta guía explica cómo usar los scripts para generar nuevos módulos en el backend FastAPI.
Los módulos incluyen: modelo, esquema, servicio, repositorio, rutas y pruebas automáticas.

## 🚀 1. Crear un nuevo módulo

Ejecuta el siguiente comando desde la raíz del proyecto:

python scripts/create_module.py <nombre_modulo> --fields "campo1:tipo campo2:tipo campo3:tipo"

🔹 Ejemplo:
python scripts/create_module.py schedules --fields "name:str start_date:date end_date:date status:str"

📦 Esto generará:
app/modules/schedules/
 ├── models.py        ← Define la tabla en la base de datos
 ├── schemas.py       ← Valida la entrada/salida de datos
 ├── repository.py    ← Contiene las operaciones con la BD
 ├── service.py       ← Lógica de negocio del módulo
 ├── api/v1/schedules.py ← Define las rutas del API
 └── tests/test_schedules.py ← Prueba base para el módulo

## 🧠 2. Revisar y ajustar el módulo antes de migrar

Antes de crear las migraciones, puedes y debes revisar los archivos generados:

- models.py → Ajusta relaciones, nombres o tipos si es necesario.

- schemas.py → Agrega validaciones con Pydantic (Field, validator, etc.).

- service.py / repository.py → Añade lógica de negocio personalizada.

- api/v1/schedules.py → Si necesitas rutas adicionales, agrégalas aquí.

⚠️ Consejo:
Haz estos cambios antes de generar la migración para evitar tener que borrarla o modificarla luego.

## 🧩 3. Registrar el módulo

Una vez listo tu módulo, regístralo para que FastAPI lo reconozca automáticamente:

python scripts/register_module.py <nombre_modulo>

Ejemplo:
python scripts/register_module.py schedules


Esto hará:

✅ Importar y registrar el router en main.py

✅ Importar el modelo en alembic/env.py

## 🛠️ 4. Crear y aplicar migraciones

Cuando el modelo esté correcto, genera la migración con Alembic:

docker-compose exec app alembic revision --autogenerate -m "Add schedules table"
docker-compose exec app alembic upgrade head


Esto:

- Detecta los modelos nuevos o modificados.

- Crea la tabla correspondiente en la base de datos.

## 🔁 5. Reiniciar la app

Después de aplicar la migración, reinicia el contenedor:

docker-compose restart app

## 📘 6. Probar el módulo

Abre tu navegador en:

http://localhost:8000/docs


Deberías ver tu nuevo módulo (por ejemplo schedules) listado con sus endpoints CRUD automáticos.

💡 Ejemplo completo
# 1. Crear módulo
python scripts/create_module.py schedules --fields "name:str start_date:date end_date:date status:str"

# 2. (Opcional) Revisar y ajustar el código generado

# 3. Registrar módulo
python scripts/register_module.py schedules

# 4. Crear y aplicar migración
docker-compose exec app alembic revision --autogenerate -m "Add schedules table"
docker-compose exec app alembic upgrade head

# 5. Reiniciar
docker-compose restart app

# 6. Probar en /docs

http://localhost:8000/docs


# 🧱 Notas importantes #

- Puedes agregar más campos o validaciones antes de migrar, sin problema.

- Si necesitas añadir campos nuevos después, solo modifica el modelo y crea una nueva migración.

- Cada módulo se crea independiente y mantiene un código limpio y escalable.

- No incluyas las llaves foráneas en el primer comando; puedes agregarlas después en el models.py.