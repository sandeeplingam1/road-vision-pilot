"""Configuration management for edge device."""
import os
from typing import Dict
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()


class DetectionConfig(BaseModel):
    """Detection engine configuration."""
    
    model_path: str = "models/yolov8n.pt"  # Start with nano model
    confidence_threshold: float = 0.65
    iou_threshold: float = 0.45
    image_size: int = 640
    device: str = "cuda:0"  # Use GPU if available
    
    # Categories to detect
    categories: Dict[str, int] = {
        "pothole": 0,
        "debris": 1,
        "flooding": 2,
        "sign_damage": 3,
        "pavement_crack": 4,
        "dumping": 5,
    }


class CameraConfig(BaseModel):
    """Camera configuration."""
    
    video_source: int | str = 0  # 0 for default camera, or RTSP URL
    resolution_width: int = 1920
    resolution_height: int = 1080
    fps: int = 10  # Process 10 frames per second
    buffer_size: int = 100


class IoTConfig(BaseModel):
    """Azure IoT Hub configuration."""
    
    connection_string: str = os.getenv("IOT_HUB_CONNECTION_STRING", "")
    device_id: str = os.getenv("DEVICE_ID", "truck-001")
    max_message_size: int = 256 * 1024  # 256 KB


class StorageConfig(BaseModel):
    """Local storage configuration."""
    
    buffer_db_path: str = "data/buffer.db"
    max_disk_usage_gb: int = 10
    cleanup_after_upload: bool = True


class PrivacyConfig(BaseModel):
    """Privacy redaction configuration."""
    
    face_detection_model: str = "models/face_detection.pt"
    license_plate_detection_model: str = "models/license_plate.pt"
    blur_kernel_size: int = 51
    enable_redaction: bool = True


class GPSConfig(BaseModel):
    """GPS configuration."""
    
    enable_gps: bool = True
    gps_port: str = "/dev/ttyUSB0"
    fallback_location: tuple[float, float] = (40.7128, -74.0060)  # Default coordinates


class Config:
    """Main configuration object."""
    
    detection = DetectionConfig()
    camera = CameraConfig()
    iot = IoTConfig()
    storage = StorageConfig()
    privacy = PrivacyConfig()
    gps = GPSConfig()
    
    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = "logs/edge-device.log"


# Global config instance
config = Config()
