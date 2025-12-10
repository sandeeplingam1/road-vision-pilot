"""Local buffering system for offline resilience."""
import logging
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import base64

from config import config

logger = logging.getLogger(__name__)


class LocalBuffer:
    """SQLite-based local buffer for detections when offline."""
    
    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or config.storage.buffer_db_path
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        self._init_database()
        logger.info(f"Local buffer initialized at {self.db_path}")
    
    def _init_database(self):
        """Initialize SQLite database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    image_data BLOB NOT NULL,
                    timestamp TEXT NOT NULL,
                    uploaded INTEGER DEFAULT 0,
                    upload_attempts INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_uploaded 
                ON detections(uploaded, confidence DESC)
            """)
            
            conn.commit()
    
    def add_detection(
        self,
        category: str,
        confidence: float,
        latitude: float,
        longitude: float,
        image_bytes: bytes,
        timestamp: datetime | None = None,
    ) -> int:
        """
        Add a detection to the buffer.
        
        Returns:
            Detection ID
        """
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO detections 
                (category, confidence, latitude, longitude, image_data, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    category,
                    confidence,
                    latitude,
                    longitude,
                    image_bytes,
                    timestamp.isoformat(),
                ),
            )
            conn.commit()
            detection_id = cursor.lastrowid
        
        logger.debug(f"Added detection {detection_id} to buffer")
        return detection_id
    
    def get_pending_detections(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get pending detections that haven't been uploaded.
        
        Returns detections ordered by confidence (highest first).
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                """
                SELECT id, category, confidence, latitude, longitude, 
                       image_data, timestamp, upload_attempts
                FROM detections
                WHERE uploaded = 0
                ORDER BY confidence DESC, timestamp ASC
                LIMIT ?
                """,
                (limit,),
            )
            
            detections = []
            for row in cursor.fetchall():
                detections.append({
                    "id": row["id"],
                    "category": row["category"],
                    "confidence": row["confidence"],
                    "latitude": row["latitude"],
                    "longitude": row["longitude"],
                    "image_data": row["image_data"],
                    "timestamp": row["timestamp"],
                    "upload_attempts": row["upload_attempts"],
                })
            
            return detections
    
    def mark_uploaded(self, detection_id: int):
        """Mark a detection as successfully uploaded."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                UPDATE detections
                SET uploaded = 1
                WHERE id = ?
                """,
                (detection_id,),
            )
            conn.commit()
        
        logger.debug(f"Marked detection {detection_id} as uploaded")
    
    def increment_upload_attempts(self, detection_id: int):
        """Increment upload attempt counter for a detection."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                UPDATE detections
                SET upload_attempts = upload_attempts + 1
                WHERE id = ?
                """,
                (detection_id,),
            )
            conn.commit()
    
    def cleanup_uploaded(self):
        """Remove uploaded detections to free up space."""
        if not config.storage.cleanup_after_upload:
            return
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "DELETE FROM detections WHERE uploaded = 1"
            )
            deleted_count = cursor.rowcount
            conn.commit()
        
        if deleted_count > 0:
            logger.info(f"Cleaned up {deleted_count} uploaded detections")
    
    def get_buffer_stats(self) -> Dict[str, Any]:
        """Get buffer statistics."""
        with sqlite3.connect(self.db_path) as conn:
            result = conn.execute(
                """
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN uploaded = 1 THEN 1 ELSE 0 END) as uploaded,
                    SUM(CASE WHEN uploaded = 0 THEN 1 ELSE 0 END) as pending
                FROM detections
                """
            ).fetchone()
            
            return {
                "total": result[0],
                "uploaded": result[1] or 0,
                "pending": result[2] or 0,
            }
