"""Privacy redaction module for faces and license plates."""
import logging
import cv2
import numpy as np

from config import config

logger = logging.getLogger(__name__)


class PrivacyRedactor:
    """Redacts faces and license plates from images."""
    
    def __init__(self):
        self.blur_kernel_size = config.privacy.blur_kernel_size
        self.enabled = config.privacy.enable_redaction
        
        if self.enabled:
            logger.info("Privacy redaction enabled")
            self._load_models()
        else:
            logger.warning("Privacy redaction DISABLED - not recommended for production!")
    
    def _load_models(self):
        """Load face and license plate detection models."""
        try:
            # Use Haar Cascade for face detection (lightweight for edge)
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            
            # TODO: Add license plate detection model
            # For now, using simple pattern matching as placeholder
            self.plate_cascade = None
            
            logger.info("Privacy detection models loaded")
        except Exception as e:
            logger.error(f"Failed to load privacy models: {e}")
            raise
    
    def redact(self, image: np.ndarray) -> np.ndarray:
        """
        Redact faces and license plates from image.
        
        Args:
            image: Input image as numpy array (BGR format)
            
        Returns:
            Image with redacted regions
        """
        if not self.enabled:
            return image
        
        try:
            # Make a copy to avoid modifying original
            redacted = image.copy()
            
            # Detect and blur faces
            redacted = self._redact_faces(redacted)
            
            # Detect and blur license plates
            redacted = self._redact_license_plates(redacted)
            
            return redacted
            
        except Exception as e:
            logger.error(f"Redaction failed: {e}")
            return image  # Return original if redaction fails
    
    def _redact_faces(self, image: np.ndarray) -> np.ndarray:
        """Detect and blur faces."""
        try:
            # Convert to grayscale for detection
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            # Blur each face
            for (x, y, w, h) in faces:
                # Add padding
                pad = 10
                x1 = max(0, x - pad)
                y1 = max(0, y - pad)
                x2 = min(image.shape[1], x + w + pad)
                y2 = min(image.shape[0], y + h + pad)
                
                # Extract region
                face_region = image[y1:y2, x1:x2]
                
                # Apply Gaussian blur
                blurred = cv2.GaussianBlur(
                    face_region,
                    (self.blur_kernel_size, self.blur_kernel_size),
                    0
                )
                
                # Replace region with blurred version
                image[y1:y2, x1:x2] = blurred
                
                logger.debug(f"Redacted face at ({x}, {y})")
            
            return image
            
        except Exception as e:
            logger.error(f"Face redaction failed: {e}")
            return image
    
    def _redact_license_plates(self, image: np.ndarray) -> np.ndarray:
        """Detect and blur license plates."""
        # TODO: Implement license plate detection
        # This is a complex task that may require:
        # 1. Custom YOLO model trained on license plates
        # 2. OCR-based detection
        # 3. Pattern matching based on known plate formats
        
        # For now, return image as-is
        # In production, this should be implemented
        return image
