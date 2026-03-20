"""
Crowd prediction service for CampusPulseAI
"""

import os
import sys
from typing import Dict, Any, List
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.db import db

class PredictionService:
    """Service for predicting crowd levels"""
    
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
