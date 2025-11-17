"""
Modelos de base de datos para donations
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Numeric, Index
from sqlalchemy.sql import func
from app.core.database import Base


class Donation(Base):
    """
    Modelo de Donation
    
    Tabla: donations
    Representa una donación recibida
    """
    
    __tablename__ = "donations"
    
    id = Column(Integer, primary_key=True, index=True)
    donor_name = Column(String(150), nullable=False, index=True)
    donor_email = Column(String(100), nullable=False, index=True)
    donation_type = Column(String(20), nullable=False, index=True)  # monetary, food, medicine, toys
    amount = Column(Numeric(10, 2), nullable=True)  # monto estimado o esperado
    description = Column(Text, nullable=True)
    payment_method = Column(String(50), nullable=True)  # cash, card, transfer, etc.
    transaction_reference = Column(String(100), nullable=True, unique=True, index=True)
    amount_received = Column(Numeric(10, 2), nullable=True)  # monto realmente recibido
    donation_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Índices compuestos
    __table_args__ = (
        Index('idx_donation_type_date', 'donation_type', 'donation_date'),
    )
    
    def __repr__(self):
        return f"<Donation(id={self.id}, donor_name={self.donor_name}, donation_type={self.donation_type}, amount={self.amount})>"
