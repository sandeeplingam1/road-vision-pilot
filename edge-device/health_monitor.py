"""Device health monitoring module."""
import logging
import psutil
from typing import Dict, Any

logger = logging.getLogger(__name__)


class HealthMonitor:
    """Monitor device health metrics."""
    
    def get_health(self) -> Dict[str, Any]:
        """
        Collect current health metrics.
        
        Returns:
            Dictionary with health metrics
        """
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_mb = memory.used / (1024 * 1024)
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            disk_gb = disk.used / (1024 * 1024 * 1024)
            
            # Temperature (if available)
            try:
                temps = psutil.sensors_temperatures()
                cpu_temp = None
                if 'coretemp' in temps:
                    cpu_temp = temps['coretemp'][0].current
            except (AttributeError, KeyError):
                cpu_temp = None
            
            health = {
                "cpu_percent": cpu_percent,
                "memory_percent": memory_percent,
                "memory_mb": round(memory_mb, 2),
                "disk_percent": disk_percent,
                "disk_gb": round(disk_gb, 2),
                "cpu_temp": cpu_temp,
                "status": "healthy" if cpu_percent < 90 and memory_percent < 90 else "warning",
            }
            
            logger.debug(f"Health check: {health}")
            return health
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                "status": "error",
                "error": str(e),
            }
