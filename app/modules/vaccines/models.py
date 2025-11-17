"""
Modelos de base de datos para vaccines
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Date, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Vaccine(Base):
    """
    Modelo de Vaccine
    
    Tabla: vaccines
    Representa el registro de vacunación de una mascota
    """
    
    __tablename__ = "vaccines"
    
    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    vaccine_name = Column(String(100), nullable=False)
    application_date = Column(Date, nullable=False, index=True)
    next_dose = Column(Date, nullable=True)
    veterinarian = Column(String(100), nullable=True)
    batch_number = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Relaciones
    pet = relationship("Pet", back_populates="vaccines")
    
    # Índices compuestos
    __table_args__ = (
        Index('idx_vaccine_pet_date', 'pet_id', 'application_date'),
    )
    
    def __repr__(self):
        return f"<Vaccine(id={self.id}, pet_id={self.pet_id}, vaccine_name={self.vaccine_name})>"
