"""Process detection events from IoT devices."""
import logging
import os
import base64
from datetime import datetime, timedelta
from typing import Dict, Any
import pyodbc
from azure.storage.blob import BlobServiceClient
from azure.identity import DefaultAzureCredential

logger = logging.getLogger(__name__)

# Configuration from environment variables
SQL_CONNECTION_STRING = os.environ["SqlConnectionString"]
STORAGE_ACCOUNT_NAME = os.environ["StorageAccountName"]
STORAGE_CONTAINER_NAME = os.environ.get("StorageContainerName", "detections")
DEDUPLICATION_RADIUS_METERS = int(os.environ.get("DeduplicationRadiusMeters", "50"))
DEDUPLICATION_WINDOW_DAYS = int(os.environ.get("DeduplicationWindowDays", "7"))
MIN_CONFIDENCE_THRESHOLD = float(os.environ.get("MinConfidenceThreshold", "0.65"))

# Initialize Blob Service Client
blob_service_client = BlobServiceClient(
    account_url=f"https://{STORAGE_ACCOUNT_NAME}.blob.core.windows.net",
    credential=DefaultAzureCredential()
)


def process_detection_event(detection_data: Dict[str, Any]) -> None:
    """
    Process a detection event from IoT device.
    
    Steps:
    1. Validate detection data
    2. Check confidence threshold
    3. Store image in Blob Storage
    4. Check for duplicates (geospatial)
    5. Insert into database if not duplicate
    
    Args:
        detection_data: Detection data from IoT device
    """
    try:
        # Extract data
        device_id = detection_data.get("device_id")
        category = detection_data.get("category")
        confidence = detection_data.get("confidence")
        latitude = detection_data["location"]["latitude"]
        longitude = detection_data["location"]["longitude"]
        timestamp_str = detection_data.get("timestamp")
        image_hex = detection_data.get("image_data")
        
        # Validate required fields
        if not all([device_id, category, confidence, latitude, longitude, image_hex]):
            logger.error("Missing required fields in detection data")
            return
        
        # Check confidence threshold
        if confidence < MIN_CONFIDENCE_THRESHOLD:
            logger.info(
                f"Detection below confidence threshold: {confidence:.2f} < {MIN_CONFIDENCE_THRESHOLD}"
            )
            return
        
        # Parse timestamp
        if timestamp_str:
            detected_at = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        else:
            detected_at = datetime.utcnow()
        
        # Convert hex image data to bytes
        image_bytes = bytes.fromhex(image_hex)
        
        # Generate blob name
        blob_name = f"{device_id}/{detected_at.strftime('%Y/%m/%d')}/{detected_at.strftime('%H%M%S')}_{category}.jpg"
        
        # Upload image to Blob Storage
        logger.info(f"Uploading image to blob: {blob_name}")
        blob_client = blob_service_client.get_blob_client(
            container=STORAGE_CONTAINER_NAME,
            blob=blob_name
        )
        blob_client.upload_blob(image_bytes, overwrite=True)
        blob_url = blob_client.url
        
        logger.info(f"Image uploaded: {blob_url}")
        
        # Check for duplicates and insert into database
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Check for duplicates within radius and time window
            cutoff_date = detected_at - timedelta(days=DEDUPLICATION_WINDOW_DAYS)
            
            # Use SQL Server geography functions for spatial query
            duplicate_check_query = """
                SELECT TOP 1 detection_id
                FROM detections
                WHERE category = ?
                    AND detected_at >= ?
                    AND status IN ('pending', 'approved', 'submitted')
                    AND location.STDistance(geography::Point(?, ?, 4326)) < ?
            """
            
            cursor.execute(
                duplicate_check_query,
                (category, cutoff_date, latitude, longitude, DEDUPLICATION_RADIUS_METERS)
            )
            
            duplicate = cursor.fetchone()
            
            if duplicate:
                logger.info(
                    f"Duplicate detection found: {duplicate[0]} - Skipping insertion"
                )
                return
            
            # Insert new detection
            insert_query = """
                INSERT INTO detections (
                    device_id, category, confidence_score,
                    location, latitude, longitude,
                    image_url, image_blob_path,
                    detected_at, status
                )
                VALUES (
                    ?, ?, ?,
                    geography::Point(?, ?, 4326), ?, ?,
                    ?, ?,
                    ?, 'pending'
                )
            """
            
            cursor.execute(
                insert_query,
                (
                    device_id, category, confidence,
                    latitude, longitude, latitude, longitude,
                    blob_url, blob_name,
                    detected_at
                )
            )
            
            # Update device statistics
            update_device_query = """
                UPDATE devices
                SET 
                    total_detections = total_detections + 1,
                    last_detection_at = ?,
                    last_seen = GETUTCDATE()
                WHERE device_id = ?
            """
            
            cursor.execute(update_device_query, (detected_at, device_id))
            
            conn.commit()
            
            logger.info(
                f"Detection inserted successfully: {category} from {device_id} "
                f"at ({latitude}, {longitude})"
            )
            
    except Exception as e:
        logger.error(f"Error processing detection: {e}", exc_info=True)
        raise


def get_db_connection():
    """Get database connection."""
    return pyodbc.connect(SQL_CONNECTION_STRING)
