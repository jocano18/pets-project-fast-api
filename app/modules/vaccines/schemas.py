"""
Schemas Pydantic para vaccines
"""

from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator
from typing import Optional
from datetime import datetime, date


class VaccineBase(BaseModel):
    """Schema base con campos comunes"""
    pet_id: int = Field(..., gt=0, description="ID de la mascota")
    vaccine_name: str = Field(..., min_length=1, max_length=100, description="Nombre de la vacuna")
    application_date: date = Field(..., description="Fecha de aplicación")
    next_dose: Optional[date] = Field(None, description="Fecha de próxima dosis")
    veterinarian: Optional[str] = Field(None, max_length=100, description="Nombre del veterinario")
    batch_number: Optional[str] = Field(None, max_length=100, description="Número de lote")
    notes: Optional[str] = Field(None, description="Notas adicionales")
    
    @field_validator("vaccine_name")
    @classmethod
    def validate_vaccine_name(cls, v: str) -> str:
        """Valida que el nombre de la vacuna no esté vacío"""
        if not v.strip():
            raise ValueError("El nombre de la vacuna no puede estar vacío")
        return v.strip()
    
    @model_validator(mode='after')
    def validate_next_dose_after_application(self):
        """Valida que la próxima dosis sea posterior a la fecha de aplicación"""
        if self.next_dose and self.application_date:
            if self.next_dose <= self.application_date:
                raise ValueError("La próxima dosis debe ser posterior a la fecha de aplicación")
        return self


class VaccineCreate(VaccineBase):
    """
    Schema para crear vaccine
    
    Todos los campos requeridos deben estar presentes
    """
    pass


class VaccineUpdate(BaseModel):
    """
    Schema para actualizar vaccine
    
    Todos los campos son opcionales
    """
    pet_id: Optional[int] = Field(None, gt=0)
    vaccine_name: Optional[str] = Field(None, min_length=1, max_length=100)
    application_date: Optional[date] = None
    next_dose: Optional[date] = None
    veterinarian: Optional[str] = Field(None, max_length=100)
    batch_number: Optional[str] = Field(None, max_length=100)
    notes: Optional[str] = None


class VaccineResponse(VaccineBase):
    """Schema de respuesta con todos los campos"""
    
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)
