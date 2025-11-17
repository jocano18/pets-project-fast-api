"""
Repositorio de datos para vaccines
"""

from sqlalchemy.orm import Session
from typing import List, Optional
from app.modules.vaccines.models import Vaccine


class VaccineRepository:
    """Repositorio CRUD para Vaccine"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(self, skip: int = 0, limit: int = 100, pet_id: Optional[int] = None) -> List[Vaccine]:
        """
        Obtiene todos los registros con filtro opcional por pet
        
        Args:
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            pet_id: Filtrar por ID de mascota
            
        Returns:
            Lista de vaccines
        """
        query = self.db.query(Vaccine)
        
        if pet_id:
            query = query.filter(Vaccine.pet_id == pet_id)
        
        return query.order_by(Vaccine.application_date.desc()).offset(skip).limit(limit).all()
    
    def get_by_id(self, id: int) -> Optional[Vaccine]:
        """
        Obtiene por ID
        
        Args:
            id: ID del vaccine
            
        Returns:
            Vaccine encontrado o None
        """
        return self.db.query(Vaccine).filter(Vaccine.id == id).first()
    
    def create(self, obj: Vaccine) -> Vaccine:
        """
        Crea nuevo registro
        
        Args:
            obj: Instancia de Vaccine a crear
            
        Returns:
            Vaccine creado
        """
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def update(self, id: int, data: dict) -> Optional[Vaccine]:
        """
        Actualiza registro
        
        Args:
            id: ID del vaccine a actualizar
            data: Diccionario con los campos a actualizar
            
        Returns:
            Vaccine actualizado o None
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
            id: ID del vaccine a eliminar
            
        Returns:
            True si se eliminó, False si no existe
        """
        obj = self.get_by_id(id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False
    
    def count(self, pet_id: Optional[int] = None) -> int:
        """
        Cuenta total de registros con filtro opcional
        
        Args:
            pet_id: Filtrar por ID de mascota
            
        Returns:
            Número total de vaccines
        """
        query = self.db.query(Vaccine)
        
        if pet_id:
            query = query.filter(Vaccine.pet_id == pet_id)
        
        return query.count()
