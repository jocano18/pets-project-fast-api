"""
Endpoints API para vaccines
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.modules.vaccines.schemas import (
    VaccineCreate,
    VaccineUpdate,
    VaccineResponse
)
from app.modules.vaccines.repository import VaccineRepository
from app.modules.vaccines.service import VaccineService
from app.modules.pets.repository import PetRepository

router = APIRouter()


def get_service(db: Session = Depends(get_db)) -> VaccineService:
    """Inyección de dependencia del servicio"""
    repository = VaccineRepository(db)
    pet_repository = PetRepository(db)
    return VaccineService(repository, pet_repository)


@router.get("/vaccines", response_model=List[VaccineResponse], tags=["vaccines"])
async def get_all(
    skip: int = Query(0, ge=0, description="Número de registros a saltar"),
    limit: int = Query(100, ge=1, le=100, description="Número máximo de registros"),
    pet_id: Optional[int] = Query(None, gt=0, description="Filtrar por ID de mascota"),
    service: VaccineService = Depends(get_service)
):
    """
    Obtiene todos los vaccines con filtro opcional
    
    - **skip**: Número de registros a saltar (paginación)
    - **limit**: Número máximo de registros a retornar
    - **pet_id**: Filtrar por ID de mascota
    """
    return service.get_all(skip=skip, limit=limit, pet_id=pet_id)


@router.get("/vaccines/pet/{pet_id}", response_model=List[VaccineResponse], tags=["vaccines"])
async def get_by_pet(
    pet_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    service: VaccineService = Depends(get_service)
):
    """
    Obtiene todos los vaccines de una mascota específica
    
    - **pet_id**: ID de la mascota
    """
    return service.get_by_pet(pet_id, skip=skip, limit=limit)


@router.get("/vaccines/{id}", response_model=VaccineResponse, tags=["vaccines"])
async def get_by_id(
    id: int,
    service: VaccineService = Depends(get_service)
):
    """
    Obtiene vaccine por ID
    
    - **id**: ID del vaccine a obtener
    """
    return service.get_by_id(id)


@router.post("/vaccines", response_model=VaccineResponse, status_code=status.HTTP_201_CREATED, tags=["vaccines"])
async def create(
    data: VaccineCreate,
    service: VaccineService = Depends(get_service)
):
    """
    Crea nuevo vaccine
    
    Crea un nuevo registro de vacunación. Valida que el pet exista
    y que las fechas sean coherentes.
    """
    return service.create(data)


@router.put("/vaccines/{id}", response_model=VaccineResponse, tags=["vaccines"])
async def update(
    id: int,
    data: VaccineUpdate,
    service: VaccineService = Depends(get_service)
):
    """
    Actualiza vaccine
    
    Actualiza los campos especificados de un registro de vacunación.
    """
    return service.update(id, data)


@router.delete("/vaccines/{id}", status_code=status.HTTP_200_OK, tags=["vaccines"])
async def delete(
    id: int,
    service: VaccineService = Depends(get_service)
):
    """
    Elimina vaccine
    
    Elimina un registro de vacunación.
    """
    return service.delete(id)


@router.get("/vaccines/count", tags=["vaccines"])
async def count(
    pet_id: Optional[int] = Query(None, gt=0, description="Filtrar por ID de mascota"),
    service: VaccineService = Depends(get_service)
):
    """
    Cuenta total de vaccines con filtro opcional
    
    Retorna el número total de registros de vacunación.
    """
    return {"total": service.count(pet_id=pet_id)}
