"""
Crowd prediction service for CampusPulseAI
"""

import os
import sys
import joblib
import pandas as pd
from typing import Dict, Any, List
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.db import db

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
ENCODER_PATH = os.path.join(os.path.dirname(__file__), "encoder.pkl")

class PredictionService:
    """Service for predicting crowd levels using ML and fallback logic"""
    
    def __init__(self):
        self.model = None
        self.encoder = None
        self._load_ml_components()

    def _load_ml_components(self):
        """Try to load the trained Random Forest model and encoder"""
        try:
            if os.path.exists(MODEL_PATH) and os.path.exists(ENCODER_PATH):
                self.model = joblib.load(MODEL_PATH)
                self.encoder = joblib.load(ENCODER_PATH)
                print("🤖 ML Model and Encoder loaded successfully")
        except Exception as e:
            print(f"⚠️ Could not load ML components: {e}")

    def predict_ml(self, location: str, hour: int = None) -> Dict[str, Any]:
        """
        Predict crowd level using Random Forest model with fallback to simple logic
        """
        # Reload components in case they were recently trained
        if not self.model:
            self._load_ml_components()

        now = datetime.now()
        if hour is None:
            hour = now.hour
        day_of_week = now.weekday()
        
        # Get latest count for this location as prev_count
        location_records = db.get_records_by_location(location)
        prev_count = 0
        if location_records:
            # Sort by timestamp to get the absolute latest
            latest = sorted(location_records, key=lambda x: x['timestamp'], reverse=True)[0]
            prev_count = latest['people_count']

        # Fallback to simple logic if model isn't ready
        if not self.model or not self.encoder:
            print("🔗 ML model not available, using fallback averaging logic")
            return self.predict_crowd(location, f"{hour:02d}:00")

        try:
            # Check if location is known to encoder
            if location not in self.encoder.classes_:
                print(f"📍 Location '{location}' not in training data, using fallback")
                return self.predict_crowd(location, f"{hour:02d}:00")

            loc_encoded = self.encoder.transform([location])[0]
            
            # Prepare features for RF: [hour, day_of_week, location_encoded, prev_count]
            features = pd.DataFrame([[hour, day_of_week, loc_encoded, prev_count]], 
                                    columns=['hour', 'day_of_week', 'location_encoded', 'prev_count'])
            
            prediction = self.model.predict(features)[0]
            predicted_count = int(round(prediction))
            
            crowd_level = self._classify_crowd_level(predicted_count)
            recommendation = self._generate_recommendation(crowd_level)
            
            return {
                "location": location,
                "hour": hour,
                "day_of_week": day_of_week,
                "prev_count": prev_count,
                "predicted_crowd": predicted_count,
                "crowd_level": crowd_level,
                "confidence": 0.85, # RF generally higher confidence
                "recommendation": recommendation,
                "method": "Random Forest Regressor"
            }
        except Exception as e:
            print(f"❌ ML Prediction failed: {e}. Falling back...")
            return self.predict_crowd(location, f"{hour:02d}:00")

    def predict_crowd(self, location: str, time_str: str) -> Dict[str, Any]:
        """
        Predict crowd level for a specific location and time
        
        Args:
            location: Location name
            time_str: Time in HH:MM format
            
        Returns:
            Prediction data with crowd level and confidence
        """
        try:
            # Parse time
            hour, minute = map(int, time_str.split(':'))
            if hour < 0 or hour > 23 or minute < 0 or minute > 59:
                raise ValueError("Invalid time format")
            
            # Get location data
            location_data = db.get_records_by_location(location)
            
            if not location_data:
                # No data available
                return {
                    "time": time_str,
                    "location": location,
                    "predicted_crowd": 0,
                    "crowd_level": "low",
                    "confidence": 0.0,
                    "recommendation": f"No historical data available for {location}. Please upload images first to build prediction data.",
                    "based_on_records": 0
                }
            
            # Simple prediction based on time patterns
            hour_records = [record for record in location_data 
                          if record["timestamp"].hour == hour]
            
            if hour_records:
                predicted_crowd = int(sum(record["people_count"] for record in hour_records) / len(hour_records))
                confidence = min(len(hour_records) / 10, 1.0)
            else:
                predicted_crowd = int(sum(record["people_count"] for record in location_data) / len(location_data))
                confidence = 0.6
            
            crowd_level = self._classify_crowd_level(predicted_crowd)
            recommendation = self._generate_recommendation(crowd_level)
            
            return {
                "time": time_str,
                "location": location,
                "predicted_crowd": predicted_crowd,
                "crowd_level": crowd_level,
                "confidence": confidence,
                "recommendation": recommendation,
                "based_on_records": len(location_data)
            }
            
        except ValueError:
            raise ValueError("Invalid time format. Use HH:MM format")
        except Exception as e:
            raise Exception(f"Error predicting crowd: {str(e)}")
    
    def get_24h_prediction(self, location: str) -> Dict[str, Any]:
        """
        Get 24-hour crowd prediction trend for a location
        
        Args:
            location: Location name
            
        Returns:
            Hourly prediction data (0-23)
        """
        try:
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
                # Handle both datetime objects and string timestamps
                ts = record["timestamp"]
                if isinstance(ts, str):
                    try:
                        # Try parsing as ISO format first
                        if 'T' in ts:
                            dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                        else:
                            # Fallback for other string formats
                            dt = datetime.strptime(ts, '%Y-%m-%d %H:%M:%S')
                        hour = dt.hour
                    except (ValueError, TypeError):
                        # If parsing fails, skip this record
                        print(f"Warning: Could not parse timestamp '{ts}', skipping record")
                        continue
                elif isinstance(ts, datetime):
                    hour = ts.hour
                else:
                    # Skip records with invalid timestamp types
                    print(f"Warning: Invalid timestamp type '{type(ts)}', skipping record")
                    continue
                    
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
            print(f"Error in get_24h_prediction: {e}")
            return {
                "location": location,
                "hourly_prediction": [0] * 24,
                "error": str(e)
            }
    
    def get_best_times(self, location: str) -> Dict[str, Any]:
        """
        Get best and worst times for a location
        
        Args:
            location: Location name
            
        Returns:
            Best and worst times data
        """
        try:
            location_data = db.get_records_by_location(location)
            
            if not location_data:
                return {
                    "location": location,
                    "best_times": [],
                    "worst_times": [],
                    "message": f"No data available for {location}. Please upload images first to build crowd patterns."
                }
            
            # Group by hour and calculate averages
            hour_averages = {}
            for record in location_data:
                hour = record["timestamp"].hour
                if hour not in hour_averages:
                    hour_averages[hour] = []
                hour_averages[hour].append(record["people_count"])
            
            # Calculate averages for each hour
            hour_avg_crowd = []
            for hour, counts in hour_averages.items():
                avg_count = sum(counts) / len(counts)
                hour_avg_crowd.append({"hour": hour, "avg_crowd": avg_count, "count": len(counts)})
            
            # Sort by average crowd
            hour_avg_crowd.sort(key=lambda x: x["avg_crowd"])
            
            # Format times
            def format_hour(hour):
                return f"{hour:02d}:00"
            
            best_times = [{"time": format_hour(item["hour"]), "avg_crowd": round(item["avg_crowd"], 1)} 
                         for item in hour_avg_crowd[:3]]
            worst_times = [{"time": format_hour(item["hour"]), "avg_crowd": round(item["avg_crowd"], 1)} 
                          for item in hour_avg_crowd[-3:]]
            
            return {
                "location": location,
                "best_times": best_times,
                "worst_times": worst_times
            }
            
        except Exception as e:
            raise Exception(f"Error getting best times: {str(e)}")
    
    def _classify_crowd_level(self, people_count: int) -> str:
        """Classify crowd level based on people count"""
        if people_count <= 5:
            return "low"
        elif people_count <= 15:
            return "medium"
        else:
            return "high"
    
    def _generate_recommendation(self, crowd_level: str) -> str:
        """Generate recommendation based on crowd level"""
        if crowd_level == "low":
            return "Good time to visit - expected low crowd"
        elif crowd_level == "medium":
            return "Moderate crowd expected"
        else:
            return "High crowd expected - consider visiting later"

# Global prediction service instance
prediction_service = PredictionService()
