from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Create SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=StaticPool,
    pool_pre_ping=True,
    echo=settings.DEBUG
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class
Base = declarative_base()

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def init_db():
    """Initialize database tables"""
    try:
        # Import all models to ensure they are registered
        from app.models.user import User
        from app.models.prediction import Prediction
        from app.models.disease import Disease
        from app.models.treatment import Treatment
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        
        # Initialize with sample data if needed
        await init_sample_data()
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise

async def init_sample_data():
    """Initialize database with sample data"""
    db = SessionLocal()
    try:
        # Check if we already have data
        from app.models.disease import Disease
        from app.models.treatment import Treatment
        
        existing_diseases = db.query(Disease).count()
        if existing_diseases == 0:
            # Add sample diseases for tomatoes
            sample_diseases = [
                Disease(
                    name="Early Blight",
                    scientific_name="Alternaria solani",
                    description="Fungal disease causing dark brown spots with concentric rings",
                    symptoms="Dark brown spots with target-like rings, yellowing leaves",
                    crop="tomato"
                ),
                Disease(
                    name="Late Blight",
                    scientific_name="Phytophthora infestans",
                    description="Devastating fungal disease affecting leaves and fruit",
                    symptoms="Water-soaked lesions, white fungal growth, rapid spread",
                    crop="tomato"
                ),
                Disease(
                    name="Powdery Mildew",
                    scientific_name="Leveillula taurica",
                    description="Fungal disease causing white powdery spots",
                    symptoms="White powdery spots on leaves, yellowing, leaf drop",
                    crop="tomato"
                ),
                Disease(
                    name="Bacterial Spot",
                    scientific_name="Xanthomonas campestris pv. vesicatoria",
                    description="Bacterial disease causing small dark spots",
                    symptoms="Small dark spots with yellow halos, fruit lesions",
                    crop="tomato"
                ),
                Disease(
                    name="Healthy",
                    scientific_name="None",
                    description="Healthy tomato plant",
                    symptoms="Normal green leaves, no disease symptoms",
                    crop="tomato"
                )
            ]
            
            db.add_all(sample_diseases)
            db.commit()
            
            # Add sample treatments
            sample_treatments = [
                Treatment(
                    disease_id=1,  # Early Blight
                    name="Copper-based fungicide",
                    type="chemical",
                    active_ingredient="Copper sulfate",
                    dosage="2-4 oz per gallon",
                    application="Apply every 7-10 days",
                    safety_warnings="Wear protective equipment, avoid contact with skin",
                    local_regulations="Check local pesticide regulations"
                ),
                Treatment(
                    disease_id=1,  # Early Blight
                    name="Improve air circulation",
                    type="cultural",
                    active_ingredient="None",
                    dosage="N/A",
                    application="Prune lower leaves, space plants properly",
                    safety_warnings="None",
                    local_regulations="None"
                ),
                Treatment(
                    disease_id=2,  # Late Blight
                    name="Chlorothalonil fungicide",
                    type="chemical",
                    active_ingredient="Chlorothalonil",
                    dosage="1.5-2.5 oz per gallon",
                    application="Apply preventatively every 7 days",
                    safety_warnings="Highly toxic, full protective equipment required",
                    local_regulations="Restricted use pesticide in many areas"
                ),
                Treatment(
                    disease_id=3,  # Powdery Mildew
                    name="Sulfur-based fungicide",
                    type="chemical",
                    active_ingredient="Sulfur",
                    dosage="2-4 tbsp per gallon",
                    application="Apply every 7-14 days",
                    safety_warnings="Avoid application in hot weather",
                    local_regulations="Generally safe for organic use"
                ),
                Treatment(
                    disease_id=4,  # Bacterial Spot
                    name="Copper hydroxide",
                    type="chemical",
                    active_ingredient="Copper hydroxide",
                    dosage="1-2 oz per gallon",
                    application="Apply every 7-10 days",
                    safety_warnings="Wear protective equipment",
                    local_regulations="Check local regulations"
                )
            ]
            
            db.add_all(sample_treatments)
            db.commit()
            
            logger.info("Sample data initialized successfully")
            
    except Exception as e:
        logger.error(f"Error initializing sample data: {e}")
        db.rollback()
    finally:
        db.close() 