"""Sync device telemetry from IoT Hub to database."""
import logging
import os
import json
import pyodbc
from datetime import datetime

logger = logging.getLogger(__name__)

SQL_CONNECTION_STRING = os.environ["SqlConnectionString"]


def sync_device_telemetry() -> None:
    """
    Sync device telemetry to database.
    
    In a full implementation, this would query IoT Hub device twins
    to get latest telemetry. For now, we'll update device status
    based on last_seen timestamps.
    """
    try:
        with pyodbc.connect(SQL_CONNECTION_STRING) as conn:
            cursor = conn.cursor()
            
            # Mark devices as offline if no activity in last 10 minutes
            offline_threshold_query = """
                UPDATE devices
                SET status = 'offline'
                WHERE status = 'online'
                    AND last_seen < DATEADD(MINUTE, -10, GETUTCDATE())
            """
            
            cursor.execute(offline_threshold_query)
            offline_count = cursor.rowcount
            
            # Mark devices as online if recent activity
            online_threshold_query = """
                UPDATE devices
                SET status = 'online'
                WHERE status = 'offline'
                    AND last_seen >= DATEADD(MINUTE, -10, GETUTCDATE())
            """
            
            cursor.execute(online_threshold_query)
            online_count = cursor.rowcount
            
            conn.commit()
            
            if offline_count > 0:
                logger.info(f"Marked {offline_count} devices as offline")
            if online_count > 0:
                logger.info(f"Marked {online_count} devices as online")
            
            # In production, you would also:
            # 1. Query IoT Hub for device twin properties
            # 2. Update cpu_percent, memory_percent, disk_percent fields
            # 3. Check for error states
            
    except Exception as e:
        logger.error(f"Error syncing device telemetry: {e}", exc_info=True)
        raise


def update_device_from_telemetry(device_id: str, telemetry: dict) -> None:
    """
    Update device record with telemetry data.
    
    Args:
        device_id: Device identifier
        telemetry: Telemetry data from device
    """
    try:
        health = telemetry.get("health", {})
        
        with pyodbc.connect(SQL_CONNECTION_STRING) as conn:
            cursor = conn.cursor()
            
            update_query = """
                UPDATE devices
                SET 
                    cpu_percent = ?,
                    memory_percent = ?,
                    disk_percent = ?,
                    last_seen = GETUTCDATE(),
                    status = 
                        CASE 
                            WHEN ? = 'healthy' THEN 'online'
                            WHEN ? = 'warning' THEN 'online'
                            ELSE 'error'
                        END
                WHERE device_id = ?
            """
            
            cursor.execute(
                update_query,
                (
                    health.get("cpu_percent"),
                    health.get("memory_percent"),
                    health.get("disk_percent"),
                    health.get("status", "unknown"),
                    health.get("status", "unknown"),
                    device_id
                )
            )
            
            conn.commit()
            
    except Exception as e:
        logger.error(f"Error updating device telemetry: {e}", exc_info=True)
