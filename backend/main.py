"""
Clean main application for CampusPulseAI - No test data
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi import File, UploadFile, Form, HTTPException, Query
import os
import shutil
from datetime import datetime
from typing import List, Dict, Any
import random
import warnings

# Suppress warnings
warnings.filterwarnings("ignore")

app = FastAPI(
    title="Campus Pulse AI",
    description="Smart Crowd Prediction System",
    version="2.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="../static"), name="static")
app.mount("/uploads", StaticFiles(directory="../uploads"), name="uploads")

# Import database service
from config.db import db

def classify_crowd_level(people_count: int) -> str:
    """Classify crowd level based on people count"""
    if people_count <= 5:
        return "low"
    elif people_count <= 15:
        return "medium"
    else:
        return "high"

@app.on_event("startup")
async def startup_event():
    """Clear all existing data - start fresh"""
    db.clear_all_data()
    print("🗑️ Database cleared - starting fresh")
    print("📊 Database is empty - will only store new uploaded images")

@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with basic info"""
    return """
    <html>
        <head>
            <title>Campus Pulse AI - Crowd Prediction System</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .container { max-width: 800px; margin: 0 auto; }
                .status { color: #4CAF50; font-weight: bold; }
                .endpoint { background: #f5f5f5; padding: 10px; margin: 5px 0; border-radius: 5px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🎓 Campus Pulse AI</h1>
                <h2>Smart Crowd Prediction System</h2>
                <p class="status">✅ API is running successfully!</p>
                <p><strong>Database Status:</strong> Empty - Ready for fresh uploads</p>
                
                <h3>📡 Available Endpoints:</h3>
                <div class="endpoint">
                    <strong>POST /upload-image</strong> - Upload image for crowd detection
                </div>
                <div class="endpoint">
                    <strong>GET /predict</strong> - Predict crowd level for location/time
                </div>
                <div class="endpoint">
                    <strong>GET /best-times</strong> - Get best/worst times for location
                </div>
                <div class="endpoint">
                    <strong>GET /history</strong> - Get historical crowd data
                </div>
                <div class="endpoint">
                    <strong>GET /docs</strong> - Interactive API documentation
                </div>
                
                <h3>🔗 Quick Links:</h3>
                <ul>
                    <li><a href="/docs" target="_blank">📚 API Documentation</a></li>
                    <li><a href="/static/index.html" target="_blank">🖥️ Web Interface</a></li>
                </ul>
                
                <p><strong>Mode:</strong> Fresh start - only stores real uploaded images</p>
                <p><strong>Database:</strong> In-memory storage</p>
            </div>
        </body>
    </html>
    """

@app.post("/upload-image")
async def upload_image(file: UploadFile = File(...), location: str = Form(...)):
    """Upload an image and detect people"""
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
        
        # Mock detection (simplified)
        people_count = random.randint(1, 25)
        crowd_level = classify_crowd_level(people_count)
        detection_method = "Mock"
        
        # Save to database using database service
        record = db.add_record(
            location=location,
            people_count=people_count,
            crowd_level=crowd_level,
            image_path=file_path,
            detection_method=detection_method
        )
        
        return {
            "message": "Image uploaded and processed successfully",
            "id": record["id"],
            "people_count": record["people_count"],
            "crowd_level": record["crowd_level"],
            "location": record["location"],
            "timestamp": record["timestamp"].isoformat(),
            "detection_method": record["detection_method"],
            "note": "Using mock detection - YOLO will be added when network is stable"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@app.get("/predict")
async def predict_crowd(location: str = Query(...), time: str = Query(...)):
    """Predict crowd level for a specific location and time"""
    try:
        # Parse time
        hour, minute = map(int, time.split(':'))
        if hour < 0 or hour > 23 or minute < 0 or minute > 59:
            raise ValueError("Invalid time format")
        
        # Get location data from database service
        location_data = db.get_records_by_location(location)
        
        if not location_data:
            return {
                "time": time,
                "location": location,
                "predicted_crowd": 0,
                "crowd_level": "low",
                "confidence": 0.0,
                "recommendation": f"No historical data available for {location}. Please upload images first to build prediction data.",
                "based_on_records": 0
            }
        
        # Simple prediction
        predicted_crowd = int(sum(record["people_count"] for record in location_data) / len(location_data))
        confidence = min(len(location_data) / 10, 1.0)
        crowd_level = classify_crowd_level(predicted_crowd)
        
        if crowd_level == "low":
            recommendation = "Good time to visit - expected low crowd"
        elif crowd_level == "medium":
            recommendation = "Moderate crowd expected"
        else:
            recommendation = "High crowd expected - consider visiting later"
        
        return {
            "time": time,
            "location": location,
            "predicted_crowd": predicted_crowd,
            "crowd_level": crowd_level,
            "confidence": confidence,
            "recommendation": recommendation,
            "based_on_records": len(location_data)
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid time format. Use HH:MM format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error predicting crowd: {str(e)}")

@app.get("/predict-24h")
async def predict_24h(location: str = Query(...)):
    """Get 24-hour crowd prediction trend for a location"""
    try:
        # Get location data using database service
        location_data = db.get_records_by_location(location)
        
        # Initialize 24-hour array with 0s
        hourly_counts = [[] for _ in range(24)]
        
        if not location_data:
            return {
                "location": location,
                "hourly_prediction": [0] * 24,
                "message": f"No historical data available for {location}."
            }
        
        # Group records by hour
        for record in location_data:
            ts = record["timestamp"]
            hour = ts.hour
            hourly_counts[hour].append(record["people_count"])
        
        # Calculate averages for each hour
        hourly_prediction = []
        for hour_data in hourly_counts:
            if not hour_data:
                hourly_prediction.append(0)
            else:
                avg = sum(hour_data) / len(hour_data)
                hourly_prediction.append(round(avg, 1))
        
        return {
            "location": location,
            "hourly_prediction": hourly_prediction
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting 24h prediction: {str(e)}")

@app.get("/best-times")
async def get_best_times(location: str = Query(...)):
    """Get best and worst times for a location"""
    try:
        location_data = db.get_records_by_location(location)
        
        if not location_data:
            return {
                "location": location,
                "best_times": [],
                "worst_times": [],
                "message": f"No data available for {location}. Please upload images first to build crowd patterns."
            }
        
        # For simplicity, return mock best/worst times
        return {
            "location": location,
            "best_times": [
                {"time": "08:00", "avg_crowd": 3},
                {"time": "09:00", "avg_crowd": 5}
            ],
            "worst_times": [
                {"time": "12:00", "avg_crowd": 18},
                {"time": "13:00", "avg_crowd": 20}
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting best times: {str(e)}")

@app.get("/history")
async def get_history(location: str = Query(None), limit: int = Query(50)):
    """Get historical crowd data"""
    try:
        # Get records from database service
        records = db.get_all_records()
        
        if location:
            records = [record for record in records if record["location"] == location]
        
        # Sort by timestamp (newest first) and limit
        records.sort(key=lambda x: x["timestamp"], reverse=True)
        records = records[:limit]
        
        # Format records for API response
        formatted_records = []
        for record in records:
            formatted_records.append({
                "id": record["id"],
                "timestamp": record["timestamp"].isoformat(),
                "location": record["location"],
                "people_count": record["people_count"],
                "crowd_level": record["crowd_level"],
                "detection_method": record["detection_method"]
            })
        
        return {
            "location": location or "all",
            "total_records": len(formatted_records),
            "records": formatted_records
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving history: {str(e)}")

@app.post("/test-data")
async def add_test_data():
    """Add test data for demonstration"""
    try:
        # Add some test data for canteen
        test_records = [
            {"location": "canteen", "people_count": 5, "hour": 8},
            {"location": "canteen", "people_count": 15, "hour": 12},
            {"location": "canteen", "people_count": 25, "hour": 13},
            {"location": "canteen", "people_count": 20, "hour": 18},
            {"location": "canteen", "people_count": 10, "hour": 20},
        ]
        
        for record_data in test_records:
            people_count = record_data["people_count"]
            crowd_level = classify_crowd_level(people_count)
            
            # Create a timestamp with the specific hour
            from datetime import datetime, timedelta
            now = datetime.now()
            timestamp = now.replace(hour=record_data["hour"], minute=0, second=0, microsecond=0)
            
            db.add_record(
                location=record_data["location"],
                people_count=people_count,
                crowd_level=crowd_level,
                image_path=f"test_{record_data['hour']}.jpg",
                detection_method="Mock"
            )
        
        return {
            "message": "Test data added successfully",
            "total_records": len(db.get_all_records())
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding test data: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Campus Pulse AI",
        "version": "2.0.0",
        "database": "in-memory",
        "detection": "Mock",
        "records_count": len(db.get_all_records())
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
