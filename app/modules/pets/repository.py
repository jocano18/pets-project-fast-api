"""
Repositorio de datos para pets
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from app.modules.pets.models import Pet


class PetRepository:
    """Repositorio CRUD para Pet"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(
        self, 
        skip: int = 0, 
        limit: int = 100,
        species: Optional[str] = None,
        adoption_status: Optional[str] = None
    ) -> List[Pet]:
        """
        Obtiene todos los registros con filtros opcionales
        
        Args:
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            species: Filtrar por especie
            adoption_status: Filtrar por estado de adopción
            
        Returns:
            Lista de pets
        """
        query = self.db.query(Pet)
        
        if species:
            query = query.filter(Pet.species.ilike(f"%{species}%"))
        
        if adoption_status:
            query = query.filter(Pet.adoption_status == adoption_status)
        
        return query.order_by(Pet.created_at.desc()).offset(skip).limit(limit).all()
    
    def get_by_id(self, id: int) -> Optional[Pet]:
        """
        Obtiene por ID
        
        Args:
            id: ID del pet
            
        Returns:
            Pet encontrado o None
        """
        return self.db.query(Pet).filter(Pet.id == id).first()
    
    def get_by_microchip(self, microchip: str) -> Optional[Pet]:
        """
        Obtiene pet por número de microchip
        
        Args:
            microchip: Número de microchip
            
        Returns:
            Pet encontrado o None
        """
        return self.db.query(Pet).filter(Pet.microchip == microchip).first()
    
    def create(self, obj: Pet) -> Pet:
        """
        Crea nuevo registro
        
        Args:
            obj: Instancia de Pet a crear
            
        Returns:
            Pet creado
        """
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def update(self, id: int, data: dict) -> Optional[Pet]:
        """
        Actualiza registro
        
        Args:
            id: ID del pet a actualizar
            data: Diccionario con los campos a actualizar
            
        Returns:
            Pet actualizado o None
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
            id: ID del pet a eliminar
            
        Returns:
            True si se eliminó, False si no existe
        """
        obj = self.get_by_id(id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False
    
    def count(self, species: Optional[str] = None, adoption_status: Optional[str] = None) -> int:
        """
        Cuenta total de registros con filtros opcionales
        
        Args:
            species: Filtrar por especie
            adoption_status: Filtrar por estado de adopción
            
        Returns:
            Número total de pets
        """
        query = self.db.query(Pet)
        
        if species:
            query = query.filter(Pet.species.ilike(f"%{species}%"))
        
        if adoption_status:
            query = query.filter(Pet.adoption_status == adoption_status)
        
        return query.count()
