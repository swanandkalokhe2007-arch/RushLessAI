"""
History route for CampusPulseAI
"""

import os
import sys
from fastapi import APIRouter, HTTPException, Query

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.db_service import database_service

router = APIRouter()

@router.get("/history")
async def get_history(location: str = Query(None), limit: int = Query(50)):
    """
    Get historical crowd data
    
    Args:
        location: Optional location filter
        limit: Maximum number of records to return
        
    Returns:
        Historical records
    """
    try:
        history = database_service.get_history(location=location, limit=limit)
        
        return {
            "location": location or "all",
            "total_records": len(history),
            "records": history
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")

@router.get("/summary")
async def get_location_summary(location: str = Query(...)):
    """
    Get summary statistics for a location
    
    Args:
        location: Location name
        
    Returns:
        Summary statistics
    """
    try:
        summary = database_service.get_location_summary(location)
        return summary
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting summary: {str(e)}")
