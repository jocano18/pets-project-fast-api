"""
Endpoints API para pets
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.modules.pets.schemas import (
    PetCreate,
    PetUpdate,
    PetResponse
)
from app.modules.pets.repository import PetRepository
from app.modules.pets.service import PetService

router = APIRouter()


def get_service(db: Session = Depends(get_db)) -> PetService:
    """Inyección de dependencia del servicio"""
    repository = PetRepository(db)
    return PetService(repository)


@router.get("/pets", response_model=List[PetResponse], tags=["pets"])
async def get_all(
    skip: int = Query(0, ge=0, description="Número de registros a saltar"),
    limit: int = Query(100, ge=1, le=100, description="Número máximo de registros"),
    species: Optional[str] = Query(None, description="Filtrar por especie"),
    adoption_status: Optional[str] = Query(None, description="Filtrar por estado de adopción"),
    service: PetService = Depends(get_service)
):
    """
    Obtiene todos los pets con filtros opcionales
    
    - **skip**: Número de registros a saltar (paginación)
    - **limit**: Número máximo de registros a retornar
    - **species**: Filtrar por especie (ej: dog, cat, rabbit)
    - **adoption_status**: Filtrar por estado (available, adopted, in_process)
    """
    return service.get_all(skip=skip, limit=limit, species=species, adoption_status=adoption_status)


@router.get("/pets/available", response_model=List[PetResponse], tags=["pets"])
async def get_available(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    service: PetService = Depends(get_service)
):
    """
    Obtiene solo los pets disponibles para adopción
    
    Retorna únicamente los pets con estado "available"
    """
    return service.get_available(skip=skip, limit=limit)


@router.get("/pets/{id}", response_model=PetResponse, tags=["pets"])
async def get_by_id(
    id: int,
    service: PetService = Depends(get_service)
):
    """
    Obtiene pet por ID
    
    - **id**: ID del pet a obtener
    """
    return service.get_by_id(id)


@router.post("/pets", response_model=PetResponse, status_code=status.HTTP_201_CREATED, tags=["pets"])
async def create(
    data: PetCreate,
    service: PetService = Depends(get_service)
):
    """
    Crea nuevo pet
    
    Crea un nuevo registro de mascota con validaciones de negocio.
    Valida que el microchip sea único si se proporciona.
    """
    return service.create(data)


@router.put("/pets/{id}", response_model=PetResponse, tags=["pets"])
async def update(
    id: int,
    data: PetUpdate,
    service: PetService = Depends(get_service)
):
    """
    Actualiza pet
    
    Actualiza los campos especificados de un pet existente.
    No permite cambiar el estado de un pet ya adoptado.
    """
    return service.update(id, data)


@router.delete("/pets/{id}", status_code=status.HTTP_200_OK, tags=["pets"])
async def delete(
    id: int,
    service: PetService = Depends(get_service)
):
    """
    Elimina pet
    
    Elimina un pet. No permite eliminar pets con solicitudes de adopción activas.
    """
    return service.delete(id)


@router.get("/pets/count", tags=["pets"])
async def count(
    species: Optional[str] = Query(None, description="Filtrar por especie"),
    adoption_status: Optional[str] = Query(None, description="Filtrar por estado"),
    service: PetService = Depends(get_service)
):
    """
    Cuenta total de pets con filtros opcionales
    
    Retorna el número total de pets, opcionalmente filtrado por especie y/o estado.
    """
    return {"total": service.count(species=species, adoption_status=adoption_status)}
