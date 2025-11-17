"""
Schemas Pydantic para donations
"""

from pydantic import BaseModel, Field, ConfigDict, field_validator, EmailStr
from typing import Optional, Literal
from datetime import datetime
from decimal import Decimal


class DonationBase(BaseModel):
    """Schema base con campos comunes"""
    donor_name: str = Field(..., min_length=1, max_length=150, description="Nombre del donante")
    donor_email: EmailStr = Field(..., description="Correo electrónico del donante")
    donation_type: Literal["monetary", "food", "medicine", "toys"] = Field(
        ...,
        description="Tipo de donación"
    )
    amount: Optional[Decimal] = Field(None, ge=0, description="Monto estimado o esperado")
    description: Optional[str] = Field(None, description="Descripción de la donación")
    payment_method: Optional[str] = Field(None, max_length=50, description="Método de pago")
    transaction_reference: Optional[str] = Field(None, max_length=100, description="Referencia de transacción")
    amount_received: Optional[Decimal] = Field(None, ge=0, description="Monto realmente recibido")
    
    @field_validator("donor_name")
    @classmethod
    def validate_donor_name(cls, v: str) -> str:
        """Valida que el nombre del donante no esté vacío"""
        if not v.strip():
            raise ValueError("El nombre del donante no puede estar vacío")
        return v.strip()
    
    @field_validator("amount", "amount_received")
    @classmethod
    def validate_amounts(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Valida que los montos sean positivos"""
        if v is not None and v < 0:
            raise ValueError("El monto no puede ser negativo")
        return v


class DonationCreate(DonationBase):
    """
    Schema para crear donation
    
    Todos los campos requeridos deben estar presentes
    """
    pass


class DonationUpdate(BaseModel):
    """
    Schema para actualizar donation
    
    Todos los campos son opcionales
    """
    donor_name: Optional[str] = Field(None, min_length=1, max_length=150)
    donor_email: Optional[EmailStr] = None
    donation_type: Optional[Literal["monetary", "food", "medicine", "toys"]] = None
    amount: Optional[Decimal] = Field(None, ge=0)
    description: Optional[str] = None
    payment_method: Optional[str] = Field(None, max_length=50)
    transaction_reference: Optional[str] = Field(None, max_length=100)
    amount_received: Optional[Decimal] = Field(None, ge=0)


class DonationResponse(DonationBase):
    """Schema de respuesta con todos los campos"""
    
    id: int
    donation_date: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)
