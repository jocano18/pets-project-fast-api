"""
Excepciones personalizadas - úsalas en los services

Ejemplo de uso en service.py:
    from app.core.exceptions import NotFoundException
    
    def get_by_id(self, id: int):
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Schedule {id} no encontrado")
        return obj
"""
from fastapi import HTTPException, status


class NotFoundException(HTTPException):
    """Recurso no encontrado - 404"""
    def __init__(self, detail: str = "Recurso no encontrado"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class BadRequestException(HTTPException):
    """Request inválido - 400"""
    def __init__(self, detail: str = "Request inválido"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class UnauthorizedException(HTTPException):
    """No autorizado - 401"""
    def __init__(self, detail: str = "No autorizado"):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


class ForbiddenException(HTTPException):
    """Acceso prohibido - 403"""
    def __init__(self, detail: str = "Acceso prohibido"):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class ConflictException(HTTPException):
    """Conflicto (ej: duplicado) - 409"""
    def __init__(self, detail: str = "Ya existe un registro con estos datos"):
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)