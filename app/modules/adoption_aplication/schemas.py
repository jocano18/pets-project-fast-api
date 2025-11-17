"""
Schemas Pydantic para adoption_aplication
"""

from pydantic import BaseModel, Field, ConfigDict, field_validator, EmailStr
from typing import Optional, Literal
from datetime import datetime


class AdoptionAplicationBase(BaseModel):
    """Schema base con campos comunes"""
    pet_id: int = Field(..., gt=0, description="ID de la mascota a adoptar")
    applicant_name: str = Field(..., min_length=1, max_length=150, description="Nombre completo del solicitante")
    applicant_id_number: str = Field(..., min_length=1, max_length=50, description="Número de identificación")
    occupation: Optional[str] = Field(None, max_length=100, description="Ocupación del solicitante")
    email: EmailStr = Field(..., description="Correo electrónico del solicitante")
    phone: str = Field(..., min_length=1, max_length=20, description="Teléfono de contacto")
    address: str = Field(..., min_length=1, max_length=255, description="Dirección del solicitante")
    housing_type: Literal["house", "apartment", "farm"] = Field(..., description="Tipo de vivienda")
    has_other_pets: bool = Field(default=False, description="¿Tiene otras mascotas?")
    adoption_reason: Optional[str] = Field(None, description="Razón para adoptar")
    pet_experience: Optional[str] = Field(None, description="Experiencia previa con mascotas")
    status: Literal["pending", "approved", "rejected"] = Field(
        default="pending",
        description="Estado de la solicitud"
    )
    
    @field_validator("applicant_name", "applicant_id_number", "phone", "address")
    @classmethod
    def validate_required_strings(cls, v: str) -> str:
        """Valida que los campos requeridos no estén vacíos"""
        if not v.strip():
            raise ValueError("El campo no puede estar vacío")
        return v.strip()
    
    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """Valida formato básico de teléfono"""
        # Remover espacios y caracteres especiales para validación
        cleaned = v.replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
        if not cleaned.isdigit() and not cleaned.startswith("+"):
            raise ValueError("Formato de teléfono inválido")
        return v


class AdoptionAplicationCreate(AdoptionAplicationBase):
    """
    Schema para crear adoption_aplication
    
    Todos los campos requeridos deben estar presentes
    """
    pass


class AdoptionAplicationUpdate(BaseModel):
    """
    Schema para actualizar adoption_aplication
    
    Todos los campos son opcionales
    """
    pet_id: Optional[int] = Field(None, gt=0)
    applicant_name: Optional[str] = Field(None, min_length=1, max_length=150)
    applicant_id_number: Optional[str] = Field(None, min_length=1, max_length=50)
    occupation: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, min_length=1, max_length=20)
    address: Optional[str] = Field(None, min_length=1, max_length=255)
    housing_type: Optional[Literal["house", "apartment", "farm"]] = None
    has_other_pets: Optional[bool] = None
    adoption_reason: Optional[str] = None
    pet_experience: Optional[str] = None
    status: Optional[Literal["pending", "approved", "rejected"]] = None


class AdoptionAplicationResponse(AdoptionAplicationBase):
    """Schema de respuesta con todos los campos"""
    
    id: int
    application_date: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)
