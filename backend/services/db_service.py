"""
Database service wrapper for CampusPulseAI
"""

import os
import sys
from typing import List, Dict, Any

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.db import db

class DatabaseService:
    """Service layer for database operations"""
    
    @staticmethod
    def get_history(location: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get historical records
        
        Args:
            location: Optional location filter
            limit: Maximum number of records to return
            
        Returns:
            List of historical records
        """
        records = db.get_records_by_location(location) if location else db.get_all_records()
        
        # Sort by timestamp (newest first) and limit
        records.sort(key=lambda x: x["timestamp"], reverse=True)
        
        # Format records for API response
        formatted_records = []
        for record in records[:limit]:
            formatted_records.append({
                "id": record["id"],
                "timestamp": record["timestamp"].isoformat(),
                "location": record["location"],
                "people_count": record["people_count"],
                "crowd_level": record["crowd_level"],
                "detection_method": record["detection_method"]
            })
        
        return formatted_records
    
    @staticmethod
    def get_location_summary(location: str) -> Dict[str, Any]:
        """
        Get summary statistics for a location
        
        Args:
            location: Location name
            
        Returns:
            Summary statistics
        """
        stats = db.get_location_stats(location)
        
        return {
            "location": location,
            "total_records": stats["total_records"],
            "avg_crowd": stats["avg_crowd"],
            "latest_crowd": stats["latest_crowd"],
            "crowd_levels": stats["crowd_levels"]
        }
    
    @staticmethod
    def add_detection_result(location: str, people_count: int, crowd_level: str, 
                           image_path: str, detection_method: str) -> Dict[str, Any]:
        """
        Add a new detection result to the database
        
        Args:
            location: Location name
            people_count: Number of people detected
            crowd_level: Crowd level classification
            image_path: Path to the uploaded image
            detection_method: Method used for detection
            
        Returns:
            The created record
        """
        record = db.add_record(location, people_count, crowd_level, image_path, detection_method)
        
        return {
            "id": record["id"],
            "timestamp": record["timestamp"].isoformat(),
            "location": record["location"],
            "people_count": record["people_count"],
            "crowd_level": record["crowd_level"],
            "image_path": record["image_path"],
            "detection_method": record["detection_method"]
        }
    
    @staticmethod
    def clear_all_data() -> None:
        """Clear all data from the database"""
        db.clear_all_data()

# Global database service instance
database_service = DatabaseService()
