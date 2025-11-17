"""
Modelos de base de datos para adoption_aplication
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class AdoptionAplication(Base):
    """
    Modelo de AdoptionAplication
    
    Tabla: adoption_applications
    Representa una solicitud de adopción de una mascota
    """
    
    __tablename__ = "adoption_applications"
    
    id = Column(Integer, primary_key=True, index=True)
    pet_id = Column(Integer, ForeignKey("pets.id", ondelete="CASCADE"), nullable=False, index=True)
    applicant_name = Column(String(150), nullable=False)
    applicant_id_number = Column(String(50), nullable=False)  # identificación
    occupation = Column(String(100), nullable=True)
    email = Column(String(100), nullable=False, index=True)
    phone = Column(String(20), nullable=False)
    address = Column(String(255), nullable=False)
    housing_type = Column(String(50), nullable=False)  # house, apartment, farm
    has_other_pets = Column(Boolean, nullable=False, default=False)
    adoption_reason = Column(Text, nullable=True)
    pet_experience = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default='pending', index=True)  # pending, approved, rejected
    application_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Relaciones
    pet = relationship("Pet", back_populates="adoption_applications")
    
    # Índices compuestos
    __table_args__ = (
        Index('idx_adoption_pet_status', 'pet_id', 'status'),
        Index('idx_adoption_email_date', 'email', 'application_date'),
    )
    
    def __repr__(self):
        return f"<AdoptionAplication(id={self.id}, pet_id={self.pet_id}, applicant_name={self.applicant_name}, status={self.status})>"
