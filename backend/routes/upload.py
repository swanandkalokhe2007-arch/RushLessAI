"""
Upload route for CampusPulseAI
"""

import os
import sys
import shutil
from datetime import datetime
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, BackgroundTasks
import uuid

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.detection import detection_service
from services.db_service import database_service
from services.train_model import trainer
from config.db import db

router = APIRouter()

# Directory for uploads
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads")
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@router.post("/upload-image")
async def upload_image(background_tasks: BackgroundTasks, file: UploadFile = File(...), location: str = Form(...)):
    """Upload an image, detect people, and save to database"""
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No filename provided")
        
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")

        # Save file with unique name
        file_extension = os.path.splitext(file.filename)[1]
        if not file_extension:
            raise HTTPException(status_code=400, detail="File must have a valid extension")
        
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Detect people
        people_count, crowd_level, detection_method = detection_service.detect_people(file_path)

        # Store in database
        record = database_service.add_detection_result(
            location=location,
            people_count=people_count,
            crowd_level=crowd_level,
            image_path=file_path,
            detection_method=detection_method
        )

        # AUTO TRAINING TRIGGER: Every 20 records
        total_records = len(db.get_all_records())
        if total_records >= 50 and total_records % 20 == 0:
            print(f" Triggering background batch training (Total records: {total_records})")
            background_tasks.add_task(trainer.train_model)

        return {
            "id": record["id"],
            "timestamp": record["timestamp"],
            "location": record["location"],
            "people_count": record["people_count"],
            "crowd_level": record["crowd_level"],
            "detection_method": record["detection_method"],
            "training_triggered": total_records >= 50 and total_records % 20 == 0
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")
