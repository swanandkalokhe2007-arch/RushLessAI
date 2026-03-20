"""
Upload route for CampusPulseAI
"""

import os
import sys
import shutil
from datetime import datetime
from fastapi import APIRouter, File, UploadFile, Form, HTTPException

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.detection import detection_service
from services.db_service import database_service

router = APIRouter()

@router.post("/upload-image")
async def upload_image(file: UploadFile = File(...), location: str = Form(...)):
    """
    Upload an image and detect people
    
    Args:
        file: Image file to upload
        location: Location where the image was taken
        
    Returns:
        Detection results
    """
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Ensure uploads directory exists
        uploads_dir = "../uploads"
        os.makedirs(uploads_dir, exist_ok=True)
        
        # Save uploaded file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{file.filename}"
        file_path = os.path.join(uploads_dir, filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Detect people in the image
        people_count, crowd_level, detection_method = detection_service.detect_people(file_path)
        
        # Save to database
        record = database_service.add_detection_result(
            location=location,
            people_count=people_count,
            crowd_level=crowd_level,
            image_path=file_path,
            detection_method=detection_method
        )
        
        response_data = {
            "message": "Image uploaded and processed successfully",
            "id": record["id"],
            "people_count": record["people_count"],
            "crowd_level": record["crowd_level"],
            "location": record["location"],
            "timestamp": record["timestamp"],
            "detection_method": record["detection_method"]
        }
        
        # Add note if using mock detection
        if detection_method == "Mock":
            response_data["note"] = "Using mock detection - YOLO will be added when network is stable"
        
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")
