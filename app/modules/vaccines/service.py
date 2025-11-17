"""
Lógica de negocio para vaccines
"""

from typing import List, Optional
from app.modules.vaccines.repository import VaccineRepository
from app.modules.vaccines.models import Vaccine
from app.modules.vaccines.schemas import VaccineCreate, VaccineUpdate
from app.modules.pets.repository import PetRepository
from app.modules.pets.models import Pet
from app.core.exceptions import NotFoundException, BadRequestException


class VaccineService:
    """Servicio de lógica de negocio para vaccines"""
    
    def __init__(self, repository: VaccineRepository, pet_repository: PetRepository = None):
        self.repository = repository
        self.pet_repository = pet_repository
    
    def get_all(self, skip: int = 0, limit: int = 100, pet_id: Optional[int] = None) -> List[Vaccine]:
        """
        Obtiene todos los vaccines con filtro opcional por pet
        
        Args:
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            pet_id: Filtrar por ID de mascota
            
        Returns:
            Lista de vaccines
        """
        return self.repository.get_all(skip=skip, limit=limit, pet_id=pet_id)
    
    def get_by_id(self, id: int) -> Vaccine:
        """
        Obtiene vaccine por ID
        
        Args:
            id: ID del vaccine
            
        Returns:
            Vaccine encontrado
            
        Raises:
            NotFoundException: Si el vaccine no existe
        """
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Vaccine con id {id} no encontrado")
        return obj
    
    def create(self, data: VaccineCreate) -> Vaccine:
        """
        Crea nuevo vaccine con validaciones de negocio
        
        Args:
            data: Datos del vaccine a crear
            
        Returns:
            Vaccine creado
            
        Raises:
            NotFoundException: Si el pet no existe
            BadRequestException: Si los datos son inválidos
        """
        # Validar que el pet existe
        if self.pet_repository:
            pet = self.pet_repository.get_by_id(data.pet_id)
            if not pet:
                raise NotFoundException(f"Pet con id {data.pet_id} no encontrado")
        else:
            # Si no hay pet_repository inyectado, validar a través de la relación
            # Esto es un fallback, idealmente siempre debería estar inyectado
            pass
        
        # Validar que la fecha de aplicación no sea futura (ya validado en schema)
        # Validar que next_dose sea posterior a application_date (ya validado en schema)
        
        new_obj = Vaccine(**data.model_dump())
        return self.repository.create(new_obj)
    
    def update(self, id: int, data: VaccineUpdate) -> Vaccine:
        """
        Actualiza vaccine con validaciones de negocio
        
        Args:
            id: ID del vaccine a actualizar
            data: Datos a actualizar
            
        Returns:
            Vaccine actualizado
            
        Raises:
            NotFoundException: Si el vaccine o el pet no existe
            BadRequestException: Si los datos son inválidos
        """
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Vaccine con id {id} no encontrado")
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Validar que el pet existe si se está actualizando pet_id
        if "pet_id" in update_data and self.pet_repository:
            pet = self.pet_repository.get_by_id(update_data["pet_id"])
            if not pet:
                raise NotFoundException(f"Pet con id {update_data['pet_id']} no encontrado")
        
        # Validar coherencia de fechas si se actualizan
        if "application_date" in update_data and "next_dose" in update_data:
            if update_data["next_dose"] and update_data["next_dose"] <= update_data["application_date"]:
                raise BadRequestException("La próxima dosis debe ser posterior a la fecha de aplicación")
        elif "next_dose" in update_data and update_data["next_dose"]:
            # Si solo se actualiza next_dose, validar contra application_date existente
            app_date = update_data.get("application_date") or obj.application_date
            if update_data["next_dose"] <= app_date:
                raise BadRequestException("La próxima dosis debe ser posterior a la fecha de aplicación")
        
        updated = self.repository.update(id, update_data)
        
        if not updated:
            raise BadRequestException("Error al actualizar")
        
        return updated
    
    def delete(self, id: int) -> dict:
        """
        Elimina vaccine
        
        Args:
            id: ID del vaccine a eliminar
            
        Returns:
            Mensaje de confirmación
            
        Raises:
            NotFoundException: Si el vaccine no existe
        """
        if not self.repository.get_by_id(id):
            raise NotFoundException(f"Vaccine con id {id} no encontrado")
        
        success = self.repository.delete(id)
        if not success:
            raise BadRequestException("Error al eliminar")
        
        return {"message": "Vaccine eliminado exitosamente"}
    
    def count(self, pet_id: Optional[int] = None) -> int:
        """
        Cuenta total de vaccines con filtro opcional
        
        Args:
            pet_id: Filtrar por ID de mascota
            
        Returns:
            Número total de vaccines
        """
        return self.repository.count(pet_id=pet_id)
    
    def get_by_pet(self, pet_id: int, skip: int = 0, limit: int = 100) -> List[Vaccine]:
        """
        Obtiene todos los vaccines de una mascota específica
        
        Args:
            pet_id: ID de la mascota
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            
        Returns:
            Lista de vaccines de la mascota
        """
        if self.pet_repository:
            pet = self.pet_repository.get_by_id(pet_id)
            if not pet:
                raise NotFoundException(f"Pet con id {pet_id} no encontrado")
        
        return self.repository.get_all(skip=skip, limit=limit, pet_id=pet_id)
