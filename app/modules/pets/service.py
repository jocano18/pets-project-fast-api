"""
Lógica de negocio para pets
"""

from typing import List, Optional
from app.modules.pets.repository import PetRepository
from app.modules.pets.models import Pet
from app.modules.pets.schemas import PetCreate, PetUpdate
from app.core.exceptions import NotFoundException, BadRequestException, ConflictException


class PetService:
    """Servicio de lógica de negocio para pets"""
    
    def __init__(self, repository: PetRepository):
        self.repository = repository
    
    def get_all(
        self, 
        skip: int = 0, 
        limit: int = 100,
        species: Optional[str] = None,
        adoption_status: Optional[str] = None
    ) -> List[Pet]:
        """
        Obtiene todos los pets con filtros opcionales
        
        Args:
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            species: Filtrar por especie
            adoption_status: Filtrar por estado de adopción
            
        Returns:
            Lista de pets
        """
        return self.repository.get_all(
            skip=skip, 
            limit=limit,
            species=species,
            adoption_status=adoption_status
        )
    
    def get_by_id(self, id: int) -> Pet:
        """
        Obtiene pet por ID
        
        Args:
            id: ID del pet
            
        Returns:
            Pet encontrado
            
        Raises:
            NotFoundException: Si el pet no existe
        """
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Pet con id {id} no encontrado")
        return obj
    
    def create(self, data: PetCreate) -> Pet:
        """
        Crea nuevo pet con validaciones de negocio
        
        Args:
            data: Datos del pet a crear
            
        Returns:
            Pet creado
            
        Raises:
            ConflictException: Si el microchip ya existe
            BadRequestException: Si los datos son inválidos
        """
        # Validar microchip único si se proporciona
        if data.microchip:
            existing = self.repository.get_by_microchip(data.microchip)
            if existing:
                raise ConflictException(f"Ya existe un pet con el microchip {data.microchip}")
        
        # Validar que la fecha de ingreso no sea futura (ya validado en schema)
        # Validar coherencia entre edad y fecha de nacimiento
        if data.approx_birthdate and data.approx_age:
            # Validación básica de coherencia
            from datetime import date
            if data.approx_birthdate > date.today():
                raise BadRequestException("La fecha de nacimiento no puede ser futura")
        
        new_obj = Pet(**data.model_dump())
        return self.repository.create(new_obj)
    
    def update(self, id: int, data: PetUpdate) -> Pet:
        """
        Actualiza pet con validaciones de negocio
        
        Args:
            id: ID del pet a actualizar
            data: Datos a actualizar
            
        Returns:
            Pet actualizado
            
        Raises:
            NotFoundException: Si el pet no existe
            ConflictException: Si el microchip ya existe en otro pet
            BadRequestException: Si los datos son inválidos
        """
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Pet con id {id} no encontrado")
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Validar microchip único si se está actualizando
        if "microchip" in update_data and update_data["microchip"]:
            existing = self.repository.get_by_microchip(update_data["microchip"])
            if existing and existing.id != id:
                raise ConflictException(f"Ya existe otro pet con el microchip {update_data['microchip']}")
        
        # Validar cambio de estado de adopción
        if "adoption_status" in update_data:
            new_status = update_data["adoption_status"]
            if obj.adoption_status == "adopted" and new_status != "adopted":
                raise BadRequestException("No se puede cambiar el estado de un pet ya adoptado")
        
        updated = self.repository.update(id, update_data)
        
        if not updated:
            raise BadRequestException("Error al actualizar")
        
        return updated
    
    def delete(self, id: int) -> dict:
        """
        Elimina pet
        
        Args:
            id: ID del pet a eliminar
            
        Returns:
            Mensaje de confirmación
            
        Raises:
            NotFoundException: Si el pet no existe
            BadRequestException: Si el pet tiene solicitudes de adopción activas
        """
        obj = self.repository.get_by_id(id)
        if not obj:
            raise NotFoundException(f"Pet con id {id} no encontrado")
        
        # Validar que no tenga solicitudes de adopción pendientes o aprobadas
        if obj.adoption_applications:
            active_applications = [
                app for app in obj.adoption_applications 
                if app.status in ["pending", "approved"]
            ]
            if active_applications:
                raise BadRequestException(
                    f"No se puede eliminar el pet. Tiene {len(active_applications)} solicitud(es) de adopción activa(s)"
                )
        
        success = self.repository.delete(id)
        if not success:
            raise BadRequestException("Error al eliminar")
        
        return {"message": "Pet eliminado exitosamente"}
    
    def count(self, species: Optional[str] = None, adoption_status: Optional[str] = None) -> int:
        """
        Cuenta total de pets con filtros opcionales
        
        Args:
            species: Filtrar por especie
            adoption_status: Filtrar por estado de adopción
            
        Returns:
            Número total de pets
        """
        return self.repository.count(species=species, adoption_status=adoption_status)
    
    def get_available(self, skip: int = 0, limit: int = 100) -> List[Pet]:
        """
        Obtiene solo los pets disponibles para adopción
        
        Args:
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            
        Returns:
            Lista de pets disponibles
        """
        return self.get_all(skip=skip, limit=limit, adoption_status="available")
