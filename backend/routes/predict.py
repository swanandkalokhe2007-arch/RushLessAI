"""
Prediction route for CampusPulseAI
"""

import os
import sys
from fastapi import APIRouter, HTTPException, Query

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.prediction import prediction_service

router = APIRouter()

@router.get("/predict")
async def predict_crowd(location: str = Query(...), time: str = Query(...)):
    """
    Predict crowd level for a specific location and time
    
    Args:
        location: Location name
        time: Time in HH:MM format
        
    Returns:
        Prediction data
    """
    try:
        prediction = prediction_service.predict_crowd(location, time)
        return prediction
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error predicting crowd: {str(e)}")

@router.get("/best-times")
async def get_best_times(location: str = Query(...)):
    """
    Get best and worst times for a location
    
    Args:
        location: Location name
        
    Returns:
        Best and worst times data
    """
    try:
        best_times = prediction_service.get_best_times(location)
        return best_times
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting best times: {str(e)}")
