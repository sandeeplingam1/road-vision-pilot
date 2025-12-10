"""Main orchestration for edge device."""
import logging
import asyncio
import signal
import sys
from datetime import datetime
from pathlib import Path
import cv2
import numpy as np

from config import config
from detection_engine import DetectionEngine
from privacy_redactor import PrivacyRedactor
from local_buffer import LocalBuffer
from iot_client import IoTClient
from health_monitor import HealthMonitor

# Setup logging
logging.basicConfig(
    level=getattr(logging, config.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.log_file),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class EdgeDevice:
    """Main edge device orchestrator."""
    
    def __init__(self):
        self.running = False
        
        # Initialize components
        logger.info("Initializing edge device components...")
        self.detection_engine = DetectionEngine()
        self.privacy_redactor = PrivacyRedactor()
        self.local_buffer = LocalBuffer()
        self.iot_client = IoTClient()
        self.health_monitor = HealthMonitor()
        
        # Video capture
        self.cap = None
        
        # GPS (placeholder - would integrate with actual GPS module)
        self.current_location = config.gps.fallback_location
        
        logger.info("Edge device initialized")
    
    async def start(self):
        """Start the edge device."""
        self.running = True
        logger.info("Starting edge device...")
        
        try:
            # Connect to IoT Hub
            await self.iot_client.connect()
            
            # Initialize video capture
            self._init_camera()
            
            # Start concurrent tasks
            await asyncio.gather(
                self._detection_loop(),
                self._upload_loop(),
                self._telemetry_loop(),
            )
            
        except Exception as e:
            logger.error(f"Edge device failed: {e}")
            raise
        finally:
            await self.stop()
    
    async def stop(self):
        """Stop the edge device gracefully."""
        logger.info("Stopping edge device...")
        self.running = False
        
        if self.cap:
            self.cap.release()
        
        await self.iot_client.disconnect()
        cv2.destroyAllWindows()
        
        logger.info("Edge device stopped")
    
    def _init_camera(self):
        """Initialize video capture."""
        logger.info(f"Initializing camera: {config.camera.video_source}")
        
        self.cap = cv2.VideoCapture(config.camera.video_source)
        
        if not self.cap.isOpened():
            raise RuntimeError("Failed to open camera")
        
        # Set resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.camera.resolution_width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.camera.resolution_height)
        self.cap.set(cv2.CAP_PROP_FPS, config.camera.fps)
        
        logger.info("Camera initialized")
    
    async def _detection_loop(self):
        """Main detection loop - captures frames and runs detection."""
        logger.info("Starting detection loop...")
        frame_count = 0
        
        while self.running:
            try:
                # Capture frame
                ret, frame = self.cap.read()
                
                if not ret:
                    logger.warning("Failed to capture frame")
                    await asyncio.sleep(1)
                    continue
                
                frame_count += 1
                
                # Process every Nth frame based on FPS config
                if frame_count % (30 // config.camera.fps) != 0:
                    continue
                
                # Run detection
                detections = self.detection_engine.detect(frame)
                
                # Process each detection
                for detection in detections:
                    await self._process_detection(detection)
                
                # Small delay to prevent overwhelming CPU
                await asyncio.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Detection loop error: {e}")
                await asyncio.sleep(1)
    
    async def _process_detection(self, detection):
        """Process a single detection."""
        try:
            # Apply privacy redaction
            redacted_image = self.privacy_redactor.redact(detection.image)
            
            # Convert to JPEG bytes
            _, buffer = cv2.imencode('.jpg', redacted_image)
            image_bytes = buffer.tobytes()
            
            # Get current GPS location (placeholder)
            # In production, this would read from GPS module
            latitude, longitude = self.current_location
            
            # Try to send to cloud
            success = await self.iot_client.send_detection(
                category=detection.category,
                confidence=detection.confidence,
                latitude=latitude,
                longitude=longitude,
                image_bytes=image_bytes,
            )
            
            # If upload fails, buffer locally
            if not success:
                logger.info(f"Buffering detection locally: {detection.category}")
                self.local_buffer.add_detection(
                    category=detection.category,
                    confidence=detection.confidence,
                    latitude=latitude,
                    longitude=longitude,
                    image_bytes=image_bytes,
                )
            
        except Exception as e:
            logger.error(f"Failed to process detection: {e}")
    
    async def _upload_loop(self):
        """Upload buffered detections when online."""
        logger.info("Starting upload loop...")
        
        while self.running:
            try:
                if not self.iot_client.connected:
                    await asyncio.sleep(10)
                    continue
                
                # Get pending detections
                pending = self.local_buffer.get_pending_detections(limit=5)
                
                if not pending:
                    await asyncio.sleep(30)
                    continue
                
                logger.info(f"Uploading {len(pending)} buffered detections...")
                
                for detection in pending:
                    # Try to upload
                    success = await self.iot_client.send_detection(
                        category=detection["category"],
                        confidence=detection["confidence"],
                        latitude=detection["latitude"],
                        longitude=detection["longitude"],
                        image_bytes=detection["image_data"],
                        timestamp=datetime.fromisoformat(detection["timestamp"]),
                    )
                    
                    if success:
                        self.local_buffer.mark_uploaded(detection["id"])
                    else:
                        self.local_buffer.increment_upload_attempts(detection["id"])
                    
                    await asyncio.sleep(2)  # Rate limiting
                
                # Cleanup uploaded detections
                self.local_buffer.cleanup_uploaded()
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Upload loop error: {e}")
                await asyncio.sleep(60)
    
    async def _telemetry_loop(self):
        """Send device health telemetry periodically."""
        logger.info("Starting telemetry loop...")
        
        while self.running:
            try:
                if not self.iot_client.connected:
                    await asyncio.sleep(60)
                    continue
                
                # Collect health metrics
                health = self.health_monitor.get_health()
                buffer_stats = self.local_buffer.get_buffer_stats()
                
                telemetry = {
                    "device_id": config.iot.device_id,
                    "timestamp": datetime.utcnow().isoformat(),
                    "health": health,
                    "buffer": buffer_stats,
                    "location": {
                        "latitude": self.current_location[0],
                        "longitude": self.current_location[1],
                    },
                }
                
                await self.iot_client.send_telemetry(telemetry)
                
                await asyncio.sleep(300)  # Every 5 minutes
                
            except Exception as e:
                logger.error(f"Telemetry loop error: {e}")
                await asyncio.sleep(300)


async def main():
    """Main entry point."""
    # Create log directory
    Path(config.log_file).parent.mkdir(parents=True, exist_ok=True)
    Path(config.storage.buffer_db_path).parent.mkdir(parents=True, exist_ok=True)
    
    device = EdgeDevice()
    
    # Handle shutdown gracefully
    def signal_handler(sig, frame):
        logger.info("Shutdown signal received")
        asyncio.create_task(device.stop())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start device
    await device.start()


if __name__ == "__main__":
    asyncio.run(main())
