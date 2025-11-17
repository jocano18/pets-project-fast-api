"""
Repositorio de datos para donations
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from decimal import Decimal
from app.modules.donations.models import Donation


class DonationRepository:
    """Repositorio CRUD para Donation"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(self, skip: int = 0, limit: int = 100, donation_type: Optional[str] = None) -> List[Donation]:
        """
        Obtiene todos los registros con filtro opcional
        
        Args:
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            donation_type: Filtrar por tipo de donación
            
        Returns:
            Lista de donaciones
        """
        query = self.db.query(Donation)
        
        if donation_type:
            query = query.filter(Donation.donation_type == donation_type)
        
        return query.order_by(Donation.donation_date.desc()).offset(skip).limit(limit).all()
    
    def get_by_id(self, id: int) -> Optional[Donation]:
        """
        Obtiene por ID
        
        Args:
            id: ID de la donación
            
        Returns:
            Donación encontrada o None
        """
        return self.db.query(Donation).filter(Donation.id == id).first()
    
    def get_by_transaction_reference(self, transaction_reference: str) -> Optional[Donation]:
        """
        Obtiene donación por referencia de transacción
        
        Args:
            transaction_reference: Referencia de transacción
            
        Returns:
            Donación encontrada o None
        """
        return self.db.query(Donation).filter(
            Donation.transaction_reference == transaction_reference
        ).first()
    
    def create(self, obj: Donation) -> Donation:
        """
        Crea nuevo registro
        
        Args:
            obj: Instancia de Donation a crear
            
        Returns:
            Donación creada
        """
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def update(self, id: int, data: dict) -> Optional[Donation]:
        """
        Actualiza registro
        
        Args:
            id: ID de la donación a actualizar
            data: Diccionario con los campos a actualizar
            
        Returns:
            Donación actualizada o None
        """
        obj = self.get_by_id(id)
        if obj:
            for key, value in data.items():
                if hasattr(obj, key) and value is not None:
                    setattr(obj, key, value)
            self.db.commit()
            self.db.refresh(obj)
        return obj
    
    def delete(self, id: int) -> bool:
        """
        Elimina registro
        
        Args:
            id: ID de la donación a eliminar
            
        Returns:
            True si se eliminó, False si no existe
        """
        obj = self.get_by_id(id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False
    
    def count(self, donation_type: Optional[str] = None) -> int:
        """
        Cuenta total de registros con filtro opcional
        
        Args:
            donation_type: Filtrar por tipo de donación
            
        Returns:
            Número total de donaciones
        """
        query = self.db.query(Donation)
        
        if donation_type:
            query = query.filter(Donation.donation_type == donation_type)
        
        return query.count()
    
    def get_total_amount(self, donation_type: Optional[str] = None) -> Decimal:
        """
        Obtiene el monto total de donaciones recibidas
        
        Args:
            donation_type: Filtrar por tipo de donación (solo para donaciones monetarias)
            
        Returns:
            Monto total recibido
        """
        query = self.db.query(func.coalesce(func.sum(Donation.amount_received), 0))
        
        if donation_type:
            query = query.filter(Donation.donation_type == donation_type)
        else:
            # Solo sumar donaciones monetarias si no se especifica tipo
            query = query.filter(Donation.donation_type == "monetary")
        
        result = query.scalar()
        return Decimal(str(result)) if result else Decimal("0")
