"""
People detection service for CampusPulseAI
"""

import random
import warnings
from typing import Tuple

# Try to import YOLOv8
try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
    print("✅ YOLOv8 available for real detection")
except ImportError:
    YOLO_AVAILABLE = False
    print("⚠️ YOLOv8 not available - using mock detection")

class DetectionService:
    """Service for detecting people in images"""
    
    def __init__(self):
        self.model = None
        if YOLO_AVAILABLE:
            try:
                self.model = YOLO('yolov8n.pt')
                print("✅ YOLOv8 model loaded successfully")
            except Exception as e:
                print(f"⚠️ Failed to load YOLOv8 model: {e}")
                print("🔄 Using mock detection instead")
    
    def detect_people(self, image_path: str) -> Tuple[int, str, str]:
        """
        Detect people in an image
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Tuple of (people_count, crowd_level, detection_method)
        """
        if self.model and YOLO_AVAILABLE:
            try:
                # Real YOLOv8 detection
                results = self.model(image_path)
                people_count = 0
                
                for result in results:
                    for detection in result.boxes.data:
                        # Class 0 is 'person' in COCO dataset
                        if detection[5] == 0:
                            people_count += 1
                
                crowd_level = self._classify_crowd_level(people_count)
                detection_method = "YOLOv8"
                
                return people_count, crowd_level, detection_method
                
            except Exception as e:
                print(f"⚠️ YOLOv8 detection failed: {e}")
                print("🔄 Falling back to mock detection")
        
        # Mock detection when YOLOv8 is not available or fails
        people_count = random.randint(1, 25)
        crowd_level = self._classify_crowd_level(people_count)
        detection_method = "Mock"
        
        return people_count, crowd_level, detection_method
    
    def _classify_crowd_level(self, people_count: int) -> str:
        """Classify crowd level based on people count"""
        if people_count <= 5:
            return "low"
        elif people_count <= 15:
            return "medium"
        else:
            return "high"

# Global detection service instance
detection_service = DetectionService()
