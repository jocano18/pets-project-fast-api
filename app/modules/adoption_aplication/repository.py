"""
Repositorio de datos para adoption_aplication
"""

from sqlalchemy.orm import Session
from typing import List, Optional
from app.modules.adoption_aplication.models import AdoptionAplication


class AdoptionAplicationRepository:
    """Repositorio CRUD para AdoptionAplication"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(
        self, 
        skip: int = 0, 
        limit: int = 100,
        pet_id: Optional[int] = None,
        status: Optional[str] = None
    ) -> List[AdoptionAplication]:
        """
        Obtiene todos los registros con filtros opcionales
        
        Args:
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            pet_id: Filtrar por ID de mascota
            status: Filtrar por estado
            
        Returns:
            Lista de solicitudes de adopción
        """
        query = self.db.query(AdoptionAplication)
        
        if pet_id:
            query = query.filter(AdoptionAplication.pet_id == pet_id)
        
        if status:
            query = query.filter(AdoptionAplication.status == status)
        
        return query.order_by(AdoptionAplication.application_date.desc()).offset(skip).limit(limit).all()
    
    def get_by_id(self, id: int) -> Optional[AdoptionAplication]:
        """
        Obtiene por ID
        
        Args:
            id: ID de la solicitud
            
        Returns:
            Solicitud encontrada o None
        """
        return self.db.query(AdoptionAplication).filter(AdoptionAplication.id == id).first()
    
    def get_by_pet_and_email(self, pet_id: int, email: str) -> Optional[AdoptionAplication]:
        """
        Obtiene solicitud por pet_id y email
        
        Args:
            pet_id: ID de la mascota
            email: Email del solicitante
            
        Returns:
            Solicitud encontrada o None
        """
        return self.db.query(AdoptionAplication).filter(
            AdoptionAplication.pet_id == pet_id,
            AdoptionAplication.email == email
        ).first()
    
    def get_by_pet_and_status(self, pet_id: int, status: str) -> List[AdoptionAplication]:
        """
        Obtiene solicitudes por pet_id y status
        
        Args:
            pet_id: ID de la mascota
            status: Estado de la solicitud
            
        Returns:
            Lista de solicitudes
        """
        return self.db.query(AdoptionAplication).filter(
            AdoptionAplication.pet_id == pet_id,
            AdoptionAplication.status == status
        ).all()
    
    def create(self, obj: AdoptionAplication) -> AdoptionAplication:
        """
        Crea nuevo registro
        
        Args:
            obj: Instancia de AdoptionAplication a crear
            
        Returns:
            Solicitud creada
        """
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def update(self, id: int, data: dict) -> Optional[AdoptionAplication]:
        """
        Actualiza registro
        
        Args:
            id: ID de la solicitud a actualizar
            data: Diccionario con los campos a actualizar
            
        Returns:
            Solicitud actualizada o None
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
            id: ID de la solicitud a eliminar
            
        Returns:
            True si se eliminó, False si no existe
        """
        obj = self.get_by_id(id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False
    
    def count(self, pet_id: Optional[int] = None, status: Optional[str] = None) -> int:
        """
        Cuenta total de registros con filtros opcionales
        
        Args:
            pet_id: Filtrar por ID de mascota
            status: Filtrar por estado
            
        Returns:
            Número total de solicitudes
        """
        query = self.db.query(AdoptionAplication)
        
        if pet_id:
            query = query.filter(AdoptionAplication.pet_id == pet_id)
        
        if status:
            query = query.filter(AdoptionAplication.status == status)
        
        return query.count()
