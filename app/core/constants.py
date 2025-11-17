"""
Constantes globales del proyecto

Uso en tus módulos:
    from app.shared.constants import SCHEDULE_STATUS_ACTIVE
    
    if schedule.status == SCHEDULE_STATUS_ACTIVE:
        ...
"""

# Status comunes
STATUS_ACTIVE = "active"
STATUS_INACTIVE = "inactive"
STATUS_DRAFT = "draft"
STATUS_COMPLETED = "completed"
STATUS_CANCELLED = "cancelled"

# Roles (ejemplos bases)
ROLE_ADMIN = "admin"
ROLE_USER = "user"
ROLE_MANAGER = "manager"

# Paginación
DEFAULT_PAGE_SIZE = 100
MAX_PAGE_SIZE = 1000

# Agrega constantes aquí