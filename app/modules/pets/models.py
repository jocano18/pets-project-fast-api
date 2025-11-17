"""
Modelos de base de datos para pets
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Date, Numeric, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Pet(Base):
    """
    Modelo de Pet
    
    Tabla: pets
    Representa una mascota disponible para adopción
    """
    
    __tablename__ = "pets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    species = Column(String(50), nullable=False, index=True)  # dog, cat, rabbit, etc.
    breed = Column(String(100), nullable=True)
    approx_age = Column(Integer, nullable=True)  # edad aproximada en meses
    approx_birthdate = Column(Date, nullable=True)
    sex = Column(String(10), nullable=False)  # male, female
    size = Column(String(20), nullable=False)  # small, medium, large
    weight = Column(Numeric(5, 2), nullable=True)
    adoption_status = Column(String(20), nullable=False, default='available', index=True)  # available, adopted, in_process
    health_status = Column(String(50), nullable=False, default='healthy')
    current_location = Column(String(100), nullable=True)  # shelter, foster home, vet clinic
    microchip = Column(String(100), nullable=True, unique=True, index=True)
    description = Column(Text, nullable=True)
    special_needs = Column(Text, nullable=True)
    intake_date = Column(Date, nullable=False)
    photo_url = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Relaciones
    adoption_applications = relationship("AdoptionAplication", back_populates="pet", cascade="all, delete-orphan")
    vaccines = relationship("Vaccine", back_populates="pet", cascade="all, delete-orphan")
    
    # Índices compuestos
    __table_args__ = (
        Index('idx_pet_species_status', 'species', 'adoption_status'),
    )
    
    def __repr__(self):
        return f"<Pet(id={self.id}, name={self.name}, species={self.species}, status={self.adoption_status})>"
