"""
Schemas Pydantic para pets
"""

from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, Literal
from datetime import datetime, date
from decimal import Decimal


class PetBase(BaseModel):
    """Schema base con campos comunes"""
    name: str = Field(..., min_length=1, max_length=100, description="Nombre de la mascota")
    species: str = Field(..., min_length=1, max_length=50, description="Especie: dog, cat, rabbit, etc.")
    breed: Optional[str] = Field(None, max_length=100, description="Raza de la mascota")
    approx_age: Optional[int] = Field(None, ge=0, description="Edad aproximada en meses")
    approx_birthdate: Optional[date] = Field(None, description="Fecha de nacimiento aproximada")
    sex: Literal["male", "female"] = Field(..., description="Sexo de la mascota")
    size: Literal["small", "medium", "large"] = Field(..., description="Tamaño de la mascota")
    weight: Optional[Decimal] = Field(None, ge=0, le=999.99, description="Peso en kg")
    adoption_status: Literal["available", "adopted", "in_process"] = Field(
        default="available", 
        description="Estado de adopción"
    )
    health_status: str = Field(default="healthy", max_length=50, description="Estado de salud")
    current_location: Optional[str] = Field(None, max_length=100, description="Ubicación actual")
    microchip: Optional[str] = Field(None, max_length=100, description="Número de microchip")
    description: Optional[str] = Field(None, description="Descripción de la mascota")
    special_needs: Optional[str] = Field(None, description="Necesidades especiales")
    intake_date: date = Field(..., description="Fecha de ingreso al refugio")
    photo_url: Optional[str] = Field(None, max_length=255, description="URL de la foto")
    
    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Valida que el nombre no esté vacío"""
        if not v.strip():
            raise ValueError("El nombre no puede estar vacío")
        return v.strip()
    
    @field_validator("species")
    @classmethod
    def validate_species(cls, v: str) -> str:
        """Valida y normaliza la especie"""
        return v.strip().lower()
    
    @field_validator("approx_birthdate", "intake_date")
    @classmethod
    def validate_dates(cls, v: date) -> date:
        """Valida que las fechas no sean futuras"""
        if v > date.today():
            raise ValueError("La fecha no puede ser futura")
        return v


class PetCreate(PetBase):
    """
    Schema para crear pet
    
    Todos los campos requeridos deben estar presentes
    """
    pass


class PetUpdate(BaseModel):
    """
    Schema para actualizar pet
    
    Todos los campos son opcionales
    """
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    species: Optional[str] = Field(None, min_length=1, max_length=50)
    breed: Optional[str] = Field(None, max_length=100)
    approx_age: Optional[int] = Field(None, ge=0)
    approx_birthdate: Optional[date] = None
    sex: Optional[Literal["male", "female"]] = None
    size: Optional[Literal["small", "medium", "large"]] = None
    weight: Optional[Decimal] = Field(None, ge=0, le=999.99)
    adoption_status: Optional[Literal["available", "adopted", "in_process"]] = None
    health_status: Optional[str] = Field(None, max_length=50)
    current_location: Optional[str] = Field(None, max_length=100)
    microchip: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    special_needs: Optional[str] = None
    intake_date: Optional[date] = None
    photo_url: Optional[str] = Field(None, max_length=255)
    
    @field_validator("name", "species")
    @classmethod
    def validate_strings(cls, v: Optional[str]) -> Optional[str]:
        """Valida strings opcionales"""
        if v is not None and not v.strip():
            raise ValueError("El campo no puede estar vacío")
        return v.strip() if v else None


class PetResponse(PetBase):
    """Schema de respuesta con todos los campos"""
    
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)
