"""YOLOv8 detection engine for road issue detection."""
import logging
from typing import List, Dict, Any
import cv2
import numpy as np
from ultralytics import YOLO
from pathlib import Path

from config import config

logger = logging.getLogger(__name__)


class Detection:
    """Represents a single detection."""
    
    def __init__(
        self,
        category: str,
        confidence: float,
        bbox: tuple[int, int, int, int],
        image: np.ndarray,
    ):
        self.category = category
        self.confidence = confidence
        self.bbox = bbox  # (x1, y1, x2, y2)
        self.image = image


class DetectionEngine:
    """YOLOv8-based detection engine."""
    
    def __init__(self, model_path: str | None = None):
        self.model_path = model_path or config.detection.model_path
        self.confidence_threshold = config.detection.confidence_threshold
        self.iou_threshold = config.detection.iou_threshold
        self.image_size = config.detection.image_size
        
        logger.info(f"Loading YOLO model from {self.model_path}")
        self._load_model()
    
    def _load_model(self):
        """Load YOLO model."""
        try:
            # Check if custom model exists, otherwise download pretrained
            if not Path(self.model_path).exists():
                logger.warning(f"Model not found at {self.model_path}, using YOLOv8n")
                self.model_path = "yolov8n.pt"
            
            self.model = YOLO(self.model_path)
            
            # Set device (GPU if available)
            if config.detection.device.startswith("cuda"):
                try:
                    self.model.to("cuda")
                    logger.info("Using GPU for inference")
                except Exception as e:
                    logger.warning(f"GPU not available, falling back to CPU: {e}")
                    self.model.to("cpu")
            else:
                self.model.to("cpu")
                
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """
        Run detection on a single frame.
        
        Args:
            frame: Input image as numpy array (BGR format)
            
        Returns:
            List of Detection objects
        """
        try:
            # Run inference
            results = self.model.predict(
                frame,
                conf=self.confidence_threshold,
                iou=self.iou_threshold,
                imgsz=self.image_size,
                verbose=False,
            )
            
            detections = []
            
            # Process results
            for result in results:
                boxes = result.boxes
                
                for i in range(len(boxes)):
                    # Get bounding box coordinates
                    x1, y1, x2, x2 = boxes.xyxy[i].cpu().numpy().astype(int)
                    
                    # Get confidence and class
                    confidence = float(boxes.conf[i])
                    class_id = int(boxes.cls[i])
                    
                    # Map class ID to category name
                    category = self._get_category_name(class_id)
                    
                    if category:
                        # Crop detection from frame
                        cropped = frame[y1:x2, x1:x2].copy()
                        
                        detection = Detection(
                            category=category,
                            confidence=confidence,
                            bbox=(x1, y1, x2, x2),
                            image=cropped,
                        )
                        detections.append(detection)
                        
                        logger.debug(
                            f"Detected {category} with confidence {confidence:.2f}"
                        )
            
            return detections
            
        except Exception as e:
            logger.error(f"Detection failed: {e}")
            return []
    
    def _get_category_name(self, class_id: int) -> str | None:
        """Map class ID to category name."""
        # TODO: Update this mapping based on custom trained model
        # For now, using placeholder logic
        category_map = {v: k for k, v in config.detection.categories.items()}
        return category_map.get(class_id)
    
    def update_model(self, new_model_path: str):
        """Update to a new model (for OTA updates)."""
        logger.info(f"Updating model to {new_model_path}")
        self.model_path = new_model_path
        self._load_model()
