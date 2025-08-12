from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Treatment(Base):
    __tablename__ = "treatments"
    
    id = Column(Integer, primary_key=True, index=True)
    disease_id = Column(Integer, ForeignKey("diseases.id"), nullable=False)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # chemical, cultural, organic, biological
    active_ingredient = Column(String, nullable=True)
    dosage = Column(String, nullable=True)
    application = Column(Text, nullable=True)
    safety_warnings = Column(Text, nullable=True)
    local_regulations = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    disease = relationship("Disease", back_populates="treatments")
    
    def __repr__(self):
        return f"<Treatment(id={self.id}, name='{self.name}', type='{self.type}')>" 