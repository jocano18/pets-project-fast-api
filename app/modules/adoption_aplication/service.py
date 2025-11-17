"""
Lógica de negocio para adoption_aplication
"""

from typing import List, Optional
from app.modules.adoption_aplication.repository import AdoptionAplicationRepository
from app.modules.adoption_aplication.models import AdoptionAplication
from app.modules.adoption_aplication.schemas import AdoptionAplicationCreate, AdoptionAplicationUpdate
from app.modules.pets.repository import PetRepository
from app.core.exceptions import NotFoundException, BadRequestException, ConflictException


class AdoptionAplicationService:
    """Servicio de lógica de negocio para adoption_aplication"""
    
    def __init__(self, repository: AdoptionAplicationRepository, pet_repository: PetRepository = None):
        self.repository = repository
        self.pet_repository = pet_repository
    
    def get_all(
        self, 
        skip: int = 0, 
        limit: int = 100,
        pet_id: Optional[int] = None,
        status: Optional[str] = None
    ) -> List[AdoptionAplication]:
        """
        Obtiene todas las solicitudes de adopción con filtros opcionales
        
        Args:
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            pet_id: Filtrar por ID de mascota
            status: Filtrar por estado
            
        Returns:
            Lista de solicitudes de adopción
        """
        return self.repository.get_all(skip=skip, limit=limit, pet_id=pet_id, status=status)
    
    def get_by_id(self, id: int) -> AdoptionAplication:
        """
        Obtiene solicitud de adopción por ID
        
        Args:
            id: ID de la solicitud
            
        Returns:
            Solicitud encontrada
            
        Raises:
            NotFoundException: Si la solicitud no existe
        """
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Solicitud de adopción con id {id} no encontrada")
        return obj
    
    def create(self, data: AdoptionAplicationCreate) -> AdoptionAplication:
        """
        Crea nueva solicitud de adopción con validaciones de negocio
        
        Args:
            data: Datos de la solicitud a crear
            
        Returns:
            Solicitud creada
            
        Raises:
            NotFoundException: Si el pet no existe
            BadRequestException: Si el pet no está disponible
            ConflictException: Si ya existe una solicitud activa para este pet y email
        """
        # Validar que el pet existe
        if self.pet_repository:
            pet = self.pet_repository.get_by_id(data.pet_id)
            if not pet:
                raise NotFoundException(f"Pet con id {data.pet_id} no encontrado")
            
            # Validar que el pet esté disponible para adopción
            if pet.adoption_status != "available":
                raise BadRequestException(
                    f"El pet no está disponible para adopción. Estado actual: {pet.adoption_status}"
                )
        else:
            # Si no hay pet_repository inyectado, validar a través de la relación
            pass
        
        # Validar que no exista una solicitud pendiente o aprobada del mismo email para el mismo pet
        existing = self.repository.get_by_pet_and_email(data.pet_id, data.email)
        if existing:
            active_statuses = ["pending", "approved"]
            if existing.status in active_statuses:
                raise ConflictException(
                    f"Ya existe una solicitud {existing.status} para este pet con este email"
                )
        
        new_obj = AdoptionAplication(**data.model_dump())
        return self.repository.create(new_obj)
    
    def update(self, id: int, data: AdoptionAplicationUpdate) -> AdoptionAplication:
        """
        Actualiza solicitud de adopción con validaciones de negocio
        
        Args:
            id: ID de la solicitud a actualizar
            data: Datos a actualizar
            
        Returns:
            Solicitud actualizada
            
        Raises:
            NotFoundException: Si la solicitud o el pet no existe
            BadRequestException: Si los datos son inválidos o el cambio no es permitido
        """
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Solicitud de adopción con id {id} no encontrada")
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Validar que el pet existe si se está actualizando pet_id
        if "pet_id" in update_data and self.pet_repository:
            pet = self.pet_repository.get_by_id(update_data["pet_id"])
            if not pet:
                raise NotFoundException(f"Pet con id {update_data['pet_id']} no encontrado")
        
        # Validar cambio de estado
        if "status" in update_data:
            new_status = update_data["status"]
            old_status = obj.status
            
            # Si se aprueba una solicitud, cambiar el estado del pet a "in_process"
            if new_status == "approved" and old_status != "approved":
                if self.pet_repository:
                    pet = self.pet_repository.get_by_id(obj.pet_id)
                    if pet and pet.adoption_status == "available":
                        # Actualizar estado del pet
                        self.pet_repository.update(pet.id, {"adoption_status": "in_process"})
            
            # Si se rechaza una solicitud aprobada, verificar si hay otras aprobadas
            if new_status == "rejected" and old_status == "approved":
                if self.pet_repository:
                    pet = self.pet_repository.get_by_id(obj.pet_id)
                    if pet:
                        # Verificar si hay otras solicitudes aprobadas
                        approved_apps = self.repository.get_by_pet_and_status(obj.pet_id, "approved")
                        if not approved_apps or (len(approved_apps) == 1 and approved_apps[0].id == id):
                            # No hay otras aprobadas, volver el pet a disponible
                            self.pet_repository.update(pet.id, {"adoption_status": "available"})
        
        updated = self.repository.update(id, update_data)
        
        if not updated:
            raise BadRequestException("Error al actualizar")
        
        return updated
    
    def delete(self, id: int) -> dict:
        """
        Elimina solicitud de adopción
        
        Args:
            id: ID de la solicitud a eliminar
            
        Returns:
            Mensaje de confirmación
            
        Raises:
            NotFoundException: Si la solicitud no existe
            BadRequestException: Si la solicitud está aprobada
        """
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Solicitud de adopción con id {id} no encontrada")
        
        # No permitir eliminar solicitudes aprobadas directamente
        if obj.status == "approved":
            raise BadRequestException(
                "No se puede eliminar una solicitud aprobada. Debe rechazarla primero."
            )
        
        success = self.repository.delete(id)
        if not success:
            raise BadRequestException("Error al eliminar")
        
        return {"message": "Solicitud de adopción eliminada exitosamente"}
    
    def count(self, pet_id: Optional[int] = None, status: Optional[str] = None) -> int:
        """
        Cuenta total de solicitudes con filtros opcionales
        
        Args:
            pet_id: Filtrar por ID de mascota
            status: Filtrar por estado
            
        Returns:
            Número total de solicitudes
        """
        return self.repository.count(pet_id=pet_id, status=status)
    
    def get_by_pet(self, pet_id: int, skip: int = 0, limit: int = 100) -> List[AdoptionAplication]:
        """
        Obtiene todas las solicitudes de adopción de una mascota
        
        Args:
            pet_id: ID de la mascota
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            
        Returns:
            Lista de solicitudes de la mascota
        """
        if self.pet_repository:
            pet = self.pet_repository.get_by_id(pet_id)
            if not pet:
                raise NotFoundException(f"Pet con id {pet_id} no encontrado")
        
        return self.repository.get_all(skip=skip, limit=limit, pet_id=pet_id)
