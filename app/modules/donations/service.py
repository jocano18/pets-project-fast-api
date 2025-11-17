"""
Lógica de negocio para donations
"""

from typing import List, Optional
from decimal import Decimal
from app.modules.donations.repository import DonationRepository
from app.modules.donations.models import Donation
from app.modules.donations.schemas import DonationCreate, DonationUpdate
from app.core.exceptions import NotFoundException, BadRequestException, ConflictException


class DonationService:
    """Servicio de lógica de negocio para donations"""
    
    def __init__(self, repository: DonationRepository):
        self.repository = repository
    
    def get_all(
        self, 
        skip: int = 0, 
        limit: int = 100,
        donation_type: Optional[str] = None
    ) -> List[Donation]:
        """
        Obtiene todas las donaciones con filtro opcional
        
        Args:
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            donation_type: Filtrar por tipo de donación
            
        Returns:
            Lista de donaciones
        """
        return self.repository.get_all(skip=skip, limit=limit, donation_type=donation_type)
    
    def get_by_id(self, id: int) -> Donation:
        """
        Obtiene donación por ID
        
        Args:
            id: ID de la donación
            
        Returns:
            Donación encontrada
            
        Raises:
            NotFoundException: Si la donación no existe
        """
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Donación con id {id} no encontrada")
        return obj
    
    def create(self, data: DonationCreate) -> Donation:
        """
        Crea nueva donación con validaciones de negocio
        
        Args:
            data: Datos de la donación a crear
            
        Returns:
            Donación creada
            
        Raises:
            BadRequestException: Si los datos son inválidos
            ConflictException: Si la referencia de transacción ya existe
        """
        # Validar que las donaciones monetarias tengan un monto
        if data.donation_type == "monetary" and not data.amount:
            raise BadRequestException("Las donaciones monetarias deben tener un monto especificado")
        
        # Validar referencia de transacción única si se proporciona
        if data.transaction_reference:
            existing = self.repository.get_by_transaction_reference(data.transaction_reference)
            if existing:
                raise ConflictException(
                    f"Ya existe una donación con la referencia de transacción {data.transaction_reference}"
                )
        
        # Validar que amount_received no sea mayor que amount si ambos están presentes
        if data.amount and data.amount_received:
            if data.amount_received > data.amount:
                raise BadRequestException(
                    "El monto recibido no puede ser mayor que el monto estimado"
                )
        
        new_obj = Donation(**data.model_dump())
        return self.repository.create(new_obj)
    
    def update(self, id: int, data: DonationUpdate) -> Donation:
        """
        Actualiza donación con validaciones de negocio
        
        Args:
            id: ID de la donación a actualizar
            data: Datos a actualizar
            
        Returns:
            Donación actualizada
            
        Raises:
            NotFoundException: Si la donación no existe
            BadRequestException: Si los datos son inválidos
            ConflictException: Si la referencia de transacción ya existe en otra donación
        """
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Donación con id {id} no encontrada")
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Validar referencia de transacción única si se está actualizando
        if "transaction_reference" in update_data and update_data["transaction_reference"]:
            existing = self.repository.get_by_transaction_reference(update_data["transaction_reference"])
            if existing and existing.id != id:
                raise ConflictException(
                    f"Ya existe otra donación con la referencia de transacción {update_data['transaction_reference']}"
                )
        
        # Validar coherencia de montos
        amount = update_data.get("amount") or obj.amount
        amount_received = update_data.get("amount_received") or obj.amount_received
        
        if amount and amount_received and amount_received > amount:
            raise BadRequestException(
                "El monto recibido no puede ser mayor que el monto estimado"
            )
        
        # Validar que las donaciones monetarias tengan un monto
        donation_type = update_data.get("donation_type") or obj.donation_type
        if donation_type == "monetary" and not amount:
            raise BadRequestException("Las donaciones monetarias deben tener un monto especificado")
        
        updated = self.repository.update(id, update_data)
        
        if not updated:
            raise BadRequestException("Error al actualizar")
        
        return updated
    
    def delete(self, id: int) -> dict:
        """
        Elimina donación
        
        Args:
            id: ID de la donación a eliminar
            
        Returns:
            Mensaje de confirmación
            
        Raises:
            NotFoundException: Si la donación no existe
        """
        if not self.repository.get_by_id(id):
            raise NotFoundException(f"Donación con id {id} no encontrada")
        
        success = self.repository.delete(id)
        if not success:
            raise BadRequestException("Error al eliminar")
        
        return {"message": "Donación eliminada exitosamente"}
    
    def count(self, donation_type: Optional[str] = None) -> int:
        """
        Cuenta total de donaciones con filtro opcional
        
        Args:
            donation_type: Filtrar por tipo de donación
            
        Returns:
            Número total de donaciones
        """
        return self.repository.count(donation_type=donation_type)
    
    def get_total_amount(self, donation_type: Optional[str] = None) -> Decimal:
        """
        Obtiene el monto total de donaciones recibidas
        
        Args:
            donation_type: Filtrar por tipo de donación (solo para donaciones monetarias)
            
        Returns:
            Monto total recibido
        """
        return self.repository.get_total_amount(donation_type=donation_type)
