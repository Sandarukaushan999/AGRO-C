import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.disease import Disease
from app.models.treatment import Treatment

logger = logging.getLogger(__name__)

class TreatmentService:
    def __init__(self):
        pass
    
    def get_treatments_for_disease(self, disease_name: str, crop_type: str = "tomato") -> List[Dict[str, Any]]:
        """
        Get treatment recommendations for a specific disease
        """
        db = SessionLocal()
        try:
            # Find disease by name and crop
            disease = db.query(Disease).filter(
                Disease.name.ilike(f"%{disease_name}%"),
                Disease.crop == crop_type,
                Disease.is_active == True
            ).first()
            
            if not disease:
                logger.warning(f"Disease not found: {disease_name} for crop {crop_type}")
                return []
            
            # Get treatments for this disease
            treatments = db.query(Treatment).filter(
                Treatment.disease_id == disease.id,
                Treatment.is_active == True
            ).all()
            
            # Convert to dictionary format
            treatment_list = []
            for treatment in treatments:
                treatment_dict = {
                    "type": treatment.type,
                    "name": treatment.name,
                    "active_ingredient": treatment.active_ingredient,
                    "dosage": treatment.dosage,
                    "application": treatment.application,
                    "safety_warnings": treatment.safety_warnings,
                    "local_regulations": treatment.local_regulations
                }
                treatment_list.append(treatment_dict)
            
            return treatment_list
            
        except Exception as e:
            logger.error(f"Error getting treatments for disease {disease_name}: {str(e)}")
            return []
        finally:
            db.close()
    
    def get_treatments_for_predictions(self, disease_predictions: List[Dict[str, Any]], crop_type: str = "tomato") -> List[Dict[str, Any]]:
        """
        Get treatment recommendations for multiple disease predictions
        """
        all_treatments = []
        
        for prediction in disease_predictions:
            disease_name = prediction.get("name", "")
            confidence = prediction.get("confidence", 0.0)
            
            # Only recommend treatments for high-confidence predictions
            if confidence > 0.5:
                treatments = self.get_treatments_for_disease(disease_name, crop_type)
                
                # Add disease context to treatments
                for treatment in treatments:
                    treatment["disease"] = disease_name
                    treatment["confidence"] = confidence
                
                all_treatments.extend(treatments)
        
        # Sort by confidence and type (chemical first, then cultural)
        all_treatments.sort(key=lambda x: (x["confidence"], x["type"] != "chemical"), reverse=True)
        
        return all_treatments
    
    def get_general_treatments(self, crop_type: str = "tomato") -> List[Dict[str, Any]]:
        """
        Get general cultural practices for plant health
        """
        general_treatments = [
            {
                "type": "cultural",
                "name": "Proper spacing",
                "active_ingredient": "None",
                "dosage": "N/A",
                "application": "Ensure adequate spacing between plants for good air circulation",
                "safety_warnings": "None",
                "local_regulations": "None",
                "disease": "General prevention",
                "confidence": 1.0
            },
            {
                "type": "cultural",
                "name": "Regular monitoring",
                "active_ingredient": "None",
                "dosage": "N/A",
                "application": "Inspect plants regularly for early signs of disease",
                "safety_warnings": "None",
                "local_regulations": "None",
                "disease": "General prevention",
                "confidence": 1.0
            },
            {
                "type": "cultural",
                "name": "Proper watering",
                "active_ingredient": "None",
                "dosage": "N/A",
                "application": "Water at the base of plants, avoid overhead watering",
                "safety_warnings": "None",
                "local_regulations": "None",
                "disease": "General prevention",
                "confidence": 1.0
            }
        ]
        
        return general_treatments
    
    def format_treatment_response(self, treatments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Format treatments for API response
        """
        # Group treatments by type
        grouped_treatments = {
            "chemical": [],
            "cultural": [],
            "organic": [],
            "biological": []
        }
        
        for treatment in treatments:
            treatment_type = treatment.get("type", "cultural")
            if treatment_type in grouped_treatments:
                grouped_treatments[treatment_type].append(treatment)
        
        # Create response
        response = {
            "treatments": treatments,
            "grouped_treatments": grouped_treatments,
            "summary": {
                "total_treatments": len(treatments),
                "chemical_count": len(grouped_treatments["chemical"]),
                "cultural_count": len(grouped_treatments["cultural"]),
                "organic_count": len(grouped_treatments["organic"]),
                "biological_count": len(grouped_treatments["biological"])
            }
        }
        
        return response
    
    def get_safety_disclaimer(self) -> str:
        """
        Get safety disclaimer for treatment recommendations
        """
        return (
            "⚠️ IMPORTANT SAFETY NOTICE: "
            "Treatment recommendations are informational only. "
            "Always consult certified agronomists and follow local regulations before applying any chemicals. "
            "This system is not a substitute for professional agricultural advice. "
            "Chemical treatments may be restricted or require special permits in your area. "
            "Always read and follow product labels and safety instructions."
        ) 