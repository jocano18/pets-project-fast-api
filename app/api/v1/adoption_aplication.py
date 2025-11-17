"""
Endpoints API para adoption_aplication
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.modules.adoption_aplication.schemas import (
    AdoptionAplicationCreate,
    AdoptionAplicationUpdate,
    AdoptionAplicationResponse
)
from app.modules.adoption_aplication.repository import AdoptionAplicationRepository
from app.modules.adoption_aplication.service import AdoptionAplicationService
from app.modules.pets.repository import PetRepository

router = APIRouter()


def get_service(db: Session = Depends(get_db)) -> AdoptionAplicationService:
    """Inyección de dependencia del servicio"""
    repository = AdoptionAplicationRepository(db)
    pet_repository = PetRepository(db)
    return AdoptionAplicationService(repository, pet_repository)


@router.get("/adoption_aplication", response_model=List[AdoptionAplicationResponse], tags=["adoption_applications"])
async def get_all(
    skip: int = Query(0, ge=0, description="Número de registros a saltar"),
    limit: int = Query(100, ge=1, le=100, description="Número máximo de registros"),
    pet_id: Optional[int] = Query(None, gt=0, description="Filtrar por ID de mascota"),
    status: Optional[str] = Query(None, description="Filtrar por estado (pending, approved, rejected)"),
    service: AdoptionAplicationService = Depends(get_service)
):
    """
    Obtiene todas las solicitudes de adopción con filtros opcionales
    
    - **skip**: Número de registros a saltar (paginación)
    - **limit**: Número máximo de registros a retornar
    - **pet_id**: Filtrar por ID de mascota
    - **status**: Filtrar por estado de la solicitud
    """
    return service.get_all(skip=skip, limit=limit, pet_id=pet_id, status=status)


@router.get("/adoption_aplication/pet/{pet_id}", response_model=List[AdoptionAplicationResponse], tags=["adoption_applications"])
async def get_by_pet(
    pet_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    service: AdoptionAplicationService = Depends(get_service)
):
    """
    Obtiene todas las solicitudes de adopción de una mascota específica
    
    - **pet_id**: ID de la mascota
    """
    return service.get_by_pet(pet_id, skip=skip, limit=limit)


@router.get("/adoption_aplication/{id}", response_model=AdoptionAplicationResponse, tags=["adoption_applications"])
async def get_by_id(
    id: int,
    service: AdoptionAplicationService = Depends(get_service)
):
    """
    Obtiene solicitud de adopción por ID
    
    - **id**: ID de la solicitud a obtener
    """
    return service.get_by_id(id)


@router.post("/adoption_aplication", response_model=AdoptionAplicationResponse, status_code=status.HTTP_201_CREATED, tags=["adoption_applications"])
async def create(
    data: AdoptionAplicationCreate,
    service: AdoptionAplicationService = Depends(get_service)
):
    """
    Crea nueva solicitud de adopción
    
    Crea una nueva solicitud de adopción. Valida que:
    - El pet exista y esté disponible
    - No exista una solicitud activa del mismo email para el mismo pet
    """
    return service.create(data)


@router.put("/adoption_aplication/{id}", response_model=AdoptionAplicationResponse, tags=["adoption_applications"])
async def update(
    id: int,
    data: AdoptionAplicationUpdate,
    service: AdoptionAplicationService = Depends(get_service)
):
    """
    Actualiza solicitud de adopción
    
    Actualiza los campos especificados de una solicitud de adopción.
    Si se aprueba una solicitud, el estado del pet cambia a "in_process".
    """
    return service.update(id, data)


@router.delete("/adoption_aplication/{id}", status_code=status.HTTP_200_OK, tags=["adoption_applications"])
async def delete(
    id: int,
    service: AdoptionAplicationService = Depends(get_service)
):
    """
    Elimina solicitud de adopción
    
    Elimina una solicitud de adopción. No permite eliminar solicitudes aprobadas.
    """
    return service.delete(id)


@router.get("/adoption_aplication/count", tags=["adoption_applications"])
async def count(
    pet_id: Optional[int] = Query(None, gt=0, description="Filtrar por ID de mascota"),
    status: Optional[str] = Query(None, description="Filtrar por estado"),
    service: AdoptionAplicationService = Depends(get_service)
):
    """
    Cuenta total de solicitudes de adopción con filtros opcionales
    
    Retorna el número total de solicitudes, opcionalmente filtrado por pet y/o estado.
    """
    return {"total": service.count(pet_id=pet_id, status=status)}
