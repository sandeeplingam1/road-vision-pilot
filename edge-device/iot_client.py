"""Azure IoT Hub client for device communication."""
import logging
import json
import asyncio
from datetime import datetime
from typing import Dict, Any
import cv2
from azure.iot.device import IoTHubDeviceClient, Message
from azure.iot.device.exceptions import ConnectionFailedError

from config import config

logger = logging.getLogger(__name__)


class IoTClient:
    """Azure IoT Hub client wrapper."""
    
    def __init__(self):
        self.connection_string = config.iot.connection_string
        self.device_id = config.iot.device_id
        self.max_message_size = config.iot.max_message_size
        self.client: IoTHubDeviceClient | None = None
        self.connected = False
    
    async def connect(self):
        """Connect to IoT Hub."""
        try:
            logger.info("Connecting to IoT Hub...")
            self.client = IoTHubDeviceClient.create_from_connection_string(
                self.connection_string
            )
            await self.client.connect()
            self.connected = True
            logger.info(f"Connected to IoT Hub as {self.device_id}")
            
        except ConnectionFailedError as e:
            logger.error(f"Failed to connect to IoT Hub: {e}")
            self.connected = False
            raise
    
    async def disconnect(self):
        """Disconnect from IoT Hub."""
        if self.client:
            await self.client.disconnect()
            self.connected = False
            logger.info("Disconnected from IoT Hub")
    
    async def send_detection(
        self,
        category: str,
        confidence: float,
        latitude: float,
        longitude: float,
        image_bytes: bytes,
        timestamp: datetime | None = None,
    ) -> bool:
        """
        Send detection to IoT Hub.
        
        Returns:
            True if successful, False otherwise
        """
        if not self.connected:
            logger.warning("Not connected to IoT Hub, attempting to reconnect...")
            try:
                await self.connect()
            except Exception as e:
                logger.error(f"Reconnection failed: {e}")
                return False
        
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        try:
            # Compress image if needed
            compressed_image = self._compress_image(image_bytes)
            
            # Create message payload
            payload = {
                "device_id": self.device_id,
                "category": category,
                "confidence": confidence,
                "location": {
                    "latitude": latitude,
                    "longitude": longitude,
                },
                "timestamp": timestamp.isoformat(),
                "image_data": compressed_image.hex(),  # Convert bytes to hex string
            }
            
            # Create IoT Hub message
            message = Message(json.dumps(payload))
            message.content_type = "application/json"
            message.content_encoding = "utf-8"
            
            # Add custom properties
            message.custom_properties["category"] = category
            message.custom_properties["confidence"] = str(confidence)
            
            # Send message
            await self.client.send_message(message)
            
            logger.info(
                f"Sent detection: {category} "
                f"(confidence: {confidence:.2f}) at ({latitude}, {longitude})"
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send detection: {e}")
            self.connected = False
            return False
    
    def _compress_image(self, image_bytes: bytes, quality: int = 85) -> bytes:
        """
        Compress image to reduce bandwidth usage.
        
        Args:
            image_bytes: Original JPEG image bytes
            quality: JPEG compression quality (0-100)
            
        Returns:
            Compressed image bytes
        """
        try:
            # Decode image
            import numpy as np
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # Resize if too large (max 800px width)
            height, width = img.shape[:2]
            if width > 800:
                scale = 800 / width
                new_width = 800
                new_height = int(height * scale)
                img = cv2.resize(img, (new_width, new_height))
            
            # Compress with JPEG
            encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
            _, compressed = cv2.imencode('.jpg', img, encode_param)
            
            compressed_bytes = compressed.tobytes()
            
            compression_ratio = len(image_bytes) / len(compressed_bytes)
            logger.debug(
                f"Compressed image from {len(image_bytes)} to {len(compressed_bytes)} "
                f"bytes (ratio: {compression_ratio:.2f}x)"
            )
            
            return compressed_bytes
            
        except Exception as e:
            logger.error(f"Image compression failed: {e}")
            return image_bytes  # Return original if compression fails
    
    async def send_telemetry(self, telemetry: Dict[str, Any]):
        """Send device telemetry (health metrics)."""
        if not self.connected:
            return
        
        try:
            message = Message(json.dumps(telemetry))
            message.content_type = "application/json"
            message.content_encoding = "utf-8"
            message.custom_properties["message_type"] = "telemetry"
            
            await self.client.send_message(message)
            logger.debug("Sent telemetry")
            
        except Exception as e:
            logger.error(f"Failed to send telemetry: {e}")
