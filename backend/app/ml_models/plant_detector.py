"""
Plant Detection Module
Detects if an image contains a plant/crop before proceeding to disease detection
"""

import cv2
import numpy as np
from typing import Dict, Tuple, Optional
from datetime import datetime

class PlantDetector:
    """Detects if an image contains a plant/crop"""
    
    def __init__(self):
        self.green_threshold = 0.15  # Minimum green pixel percentage
        self.leaf_area_threshold = 0.05  # Minimum leaf area percentage
        
    def detect_plant(self, image_data: bytes) -> Dict:
        """
        Detect if image contains a plant/crop
        
        Args:
            image_data: Raw image bytes
            
        Returns:
            Dict containing detection results
        """
        try:
            # Convert bytes to numpy array
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                return {
                    'success': False,
                    'error': 'Failed to decode image',
                    'plant_detected': False,
                    'timestamp': datetime.now().isoformat()
                }
            
            # Resize for processing
            img = cv2.resize(img, (256, 256))
            
            # Convert to HSV for better green detection
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            # Define green color range (various shades of green)
            lower_green1 = np.array([35, 40, 40])
            upper_green1 = np.array([85, 255, 255])
            
            # Create mask for green pixels
            green_mask1 = cv2.inRange(hsv, lower_green1, upper_green1)
            
            # Additional green range for better detection
            lower_green2 = np.array([25, 40, 40])
            upper_green2 = np.array([95, 255, 255])
            green_mask2 = cv2.inRange(hsv, lower_green2, upper_green2)
            
            # Combine masks
            green_mask = cv2.bitwise_or(green_mask1, green_mask2)
            
            # Calculate green pixel percentage
            total_pixels = img.shape[0] * img.shape[1]
            green_pixels = cv2.countNonZero(green_mask)
            green_percentage = green_pixels / total_pixels
            
            # Detect leaf-like structures using morphological operations
            kernel = np.ones((5, 5), np.uint8)
            cleaned_mask = cv2.morphologyEx(green_mask, cv2.MORPH_CLOSE, kernel)
            
            # Find contours to detect leaf shapes
            contours, _ = cv2.findContours(cleaned_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter contours by area to remove noise
            min_contour_area = 100
            leaf_contours = [cnt for cnt in contours if cv2.contourArea(cnt) > min_contour_area]
            
            # Calculate leaf area percentage
            leaf_area = sum(cv2.contourArea(cnt) for cnt in leaf_contours)
            leaf_area_percentage = leaf_area / total_pixels
            
            # Determine if plant is detected
            plant_detected = (
                green_percentage >= self.green_threshold and 
                leaf_area_percentage >= self.leaf_area_threshold and
                len(leaf_contours) > 0
            )
            
            # Get confidence score
            confidence = self._calculate_confidence(green_percentage, leaf_area_percentage, len(leaf_contours))
            
            return {
                'success': True,
                'plant_detected': plant_detected,
                'confidence': confidence,
                'green_percentage': green_percentage,
                'leaf_area_percentage': leaf_area_percentage,
                'leaf_count': len(leaf_contours),
                'detection_details': {
                    'green_pixels': green_pixels,
                    'total_pixels': total_pixels,
                    'leaf_area': leaf_area,
                    'thresholds': {
                        'green_threshold': self.green_threshold,
                        'leaf_area_threshold': self.leaf_area_threshold
                    }
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Plant detection failed: {str(e)}',
                'plant_detected': False,
                'timestamp': datetime.now().isoformat()
            }
    
    def _calculate_confidence(self, green_percentage: float, leaf_area_percentage: float, leaf_count: int) -> float:
        """Calculate confidence score for plant detection"""
        # Base confidence from green percentage
        green_confidence = min(green_percentage / self.green_threshold, 1.0) * 0.4
        
        # Confidence from leaf area
        area_confidence = min(leaf_area_percentage / self.leaf_area_threshold, 1.0) * 0.4
        
        # Confidence from number of leaf-like structures
        leaf_confidence = min(leaf_count / 5.0, 1.0) * 0.2
        
        total_confidence = green_confidence + area_confidence + leaf_confidence
        return min(total_confidence, 1.0)
    
    def get_detection_summary(self, detection_result: Dict) -> str:
        """Get human-readable summary of detection result"""
        if not detection_result.get('success', False):
            return f"Detection failed: {detection_result.get('error', 'Unknown error')}"
        
        if detection_result['plant_detected']:
            confidence = detection_result['confidence']
            leaf_count = detection_result['leaf_count']
            return f"Plant detected with {confidence:.1%} confidence. Found {leaf_count} leaf-like structures."
        else:
            green_pct = detection_result['green_percentage']
            leaf_pct = detection_result['leaf_area_percentage']
            return f"No plant detected (Green: {green_pct:.1%}, Leaf area: {leaf_pct:.1%})"

# Global plant detector instance
plant_detector = PlantDetector()

def detect_plant_in_image(image_data: bytes) -> Dict:
    """Detect if image contains a plant"""
    return plant_detector.detect_plant(image_data)
