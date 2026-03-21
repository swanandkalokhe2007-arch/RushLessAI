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

from services.train_model import trainer

@router.post("/train-model")
async def train_model():
    """Manually trigger batch training for the Random Forest model"""
    try:
        # Use force=True for manual trigger
        result = trainer.train_model(force=True)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error training model: {str(e)}")

@router.get("/model-status")
async def get_model_status():
    """Get the current training status and metadata of the ML model"""
    try:
        return trainer.get_status()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting model status: {str(e)}")

@router.get("/predict-ml")
async def predict_ml(location: str = Query(...), hour: int = Query(None)):
    """Predict crowd using Machine Learning (Random Forest)"""
    try:
        return prediction_service.predict_ml(location, hour)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error with ML prediction: {str(e)}")

@router.get("/predict-24h")
async def predict_24h(location: str = Query(...)):
    """Get 24-hour crowd prediction trend for a location"""
    try:
        return prediction_service.get_24h_prediction(location)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting 24h prediction: {str(e)}")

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
