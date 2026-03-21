"""
Database configuration for CampusPulseAI
"""

from datetime import datetime
from typing import List, Dict, Any

class DatabaseService:
    """In-memory database service for CampusPulseAI"""
    
    def __init__(self):
        self.records: List[Dict[str, Any]] = []
        self.next_id = 1
    
    def clear_all_data(self):
        """Clear all existing data"""
        self.records.clear()
        self.next_id = 1
        print("🗑️ Database cleared - starting fresh")
    
    def add_record(self, location: str, people_count: int, crowd_level: str, 
                   image_path: str, detection_method: str) -> Dict[str, Any]:
        """Add a new record to the database"""
        now = datetime.now()
        record = {
            "id": self.next_id,
            "timestamp": now,
            "hour": now.hour,
            "day_of_week": now.weekday(),
            "location": location,
            "people_count": people_count,
            "crowd_level": crowd_level,
            "image_path": image_path,
            "detection_method": detection_method
        }
        self.records.append(record)
        self.next_id += 1
        return record
    
    def get_all_records(self) -> List[Dict[str, Any]]:
        """Get all records"""
        return self.records
    
    def get_records_by_location(self, location: str) -> List[Dict[str, Any]]:
        """Get records filtered by location"""
        return [record for record in self.records if record["location"] == location]
    
    def get_location_stats(self, location: str) -> Dict[str, Any]:
        """Get statistics for a specific location"""
        location_data = self.get_records_by_location(location)
        
        if not location_data:
            return {
                "total_records": 0,
                "avg_crowd": 0,
                "latest_crowd": 0,
                "crowd_levels": {"low": 0, "medium": 0, "high": 0}
            }
        
        total_people = sum(record["people_count"] for record in location_data)
        avg_crowd = total_people / len(location_data)
        latest_crowd = location_data[-1]["people_count"]
        
        crowd_levels = {"low": 0, "medium": 0, "high": 0}
        for record in location_data:
            crowd_levels[record["crowd_level"]] += 1
        
        return {
            "total_records": len(location_data),
            "avg_crowd": round(avg_crowd, 1),
            "latest_crowd": latest_crowd,
            "crowd_levels": crowd_levels
        }

# Global database instance
db = DatabaseService()
