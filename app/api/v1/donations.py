"""
Endpoints API para donations
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.modules.donations.schemas import (
    DonationCreate,
    DonationUpdate,
    DonationResponse
)
from app.modules.donations.repository import DonationRepository
from app.modules.donations.service import DonationService

router = APIRouter()


def get_service(db: Session = Depends(get_db)) -> DonationService:
    """Inyección de dependencia del servicio"""
    repository = DonationRepository(db)
    return DonationService(repository)


@router.get("/donations", response_model=List[DonationResponse], tags=["donations"])
async def get_all(
    skip: int = Query(0, ge=0, description="Número de registros a saltar"),
    limit: int = Query(100, ge=1, le=100, description="Número máximo de registros"),
    donation_type: Optional[str] = Query(None, description="Filtrar por tipo (monetary, food, medicine, toys)"),
    service: DonationService = Depends(get_service)
):
    """
    Obtiene todas las donaciones con filtro opcional
    
    - **skip**: Número de registros a saltar (paginación)
    - **limit**: Número máximo de registros a retornar
    - **donation_type**: Filtrar por tipo de donación
    """
    return service.get_all(skip=skip, limit=limit, donation_type=donation_type)


@router.get("/donations/{id}", response_model=DonationResponse, tags=["donations"])
async def get_by_id(
    id: int,
    service: DonationService = Depends(get_service)
):
    """
    Obtiene donación por ID
    
    - **id**: ID de la donación a obtener
    """
    return service.get_by_id(id)


@router.post("/donations", response_model=DonationResponse, status_code=status.HTTP_201_CREATED, tags=["donations"])
async def create(
    data: DonationCreate,
    service: DonationService = Depends(get_service)
):
    """
    Crea nueva donación
    
    Crea un nuevo registro de donación. Valida que:
    - Las donaciones monetarias tengan un monto
    - La referencia de transacción sea única
    - Los montos sean coherentes
    """
    return service.create(data)


@router.put("/donations/{id}", response_model=DonationResponse, tags=["donations"])
async def update(
    id: int,
    data: DonationUpdate,
    service: DonationService = Depends(get_service)
):
    """
    Actualiza donación
    
    Actualiza los campos especificados de una donación.
    """
    return service.update(id, data)


@router.delete("/donations/{id}", status_code=status.HTTP_200_OK, tags=["donations"])
async def delete(
    id: int,
    service: DonationService = Depends(get_service)
):
    """
    Elimina donación
    
    Elimina un registro de donación.
    """
    return service.delete(id)


@router.get("/donations/count", tags=["donations"])
async def count(
    donation_type: Optional[str] = Query(None, description="Filtrar por tipo"),
    service: DonationService = Depends(get_service)
):
    """
    Cuenta total de donaciones con filtro opcional
    
    Retorna el número total de donaciones.
    """
    return {"total": service.count(donation_type=donation_type)}


@router.get("/donations/total", tags=["donations"])
async def get_total(
    donation_type: Optional[str] = Query(None, description="Filtrar por tipo (solo para donaciones monetarias)"),
    service: DonationService = Depends(get_service)
):
    """
    Obtiene el monto total de donaciones recibidas
    
    Retorna la suma de todos los montos recibidos (amount_received).
    Solo aplica para donaciones monetarias.
    """
    total = service.get_total_amount(donation_type=donation_type)
    return {"total_amount": float(total)}
