from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Disease(Base):
    __tablename__ = "diseases"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    scientific_name = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    symptoms = Column(Text, nullable=True)
    crop = Column(String, nullable=False, index=True)  # tomato, strawberry, etc.
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    treatments = relationship("Treatment", back_populates="disease")
    
    def __repr__(self):
        return f"<Disease(id={self.id}, name='{self.name}', crop='{self.crop}')>" 