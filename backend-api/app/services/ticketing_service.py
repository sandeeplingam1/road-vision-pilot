"""External Ticketing System API integration service."""
import logging
import httpx
from typing import Optional, Dict, Any
from datetime import datetime

from app.config import get_settings
from app.models import Detection

logger = logging.getLogger(__name__)
settings = get_settings()


class TicketingService:
    """Service for external ticketing system API integration."""
    
    def __init__(self):
        self.api_url = settings.ticketing_api_url
        self.api_key = settings.ticketing_api_key
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
    
    async def create_issue(
        self,
        detection: Detection,
        image_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create an issue in the external ticketing system.
        
        Args:
            detection: Detection object
            image_url: Public URL to detection image
            
        Returns:
            Ticketing system API response
        """
        try:
            # Map category to ticketing system request type
            request_type = self._map_category(detection.category)
            
            # Create issue payload
            payload = {
                "request_type": request_type,
                "summary": self._generate_summary(detection),
                "description": self._generate_description(detection),
                "lat": detection.latitude,
                "lng": detection.longitude,
                "device_id": detection.device_id,
                "api_key": self.api_key,
            }
            
            # Add image if available
            if image_url:
                payload["media"] = image_url
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.api_url}/issues",
                    json=payload,
                    headers=self.headers,
                    timeout=30.0,
                )
                
                response.raise_for_status()
                result = response.json()
                
                logger.info(
                    f"Created ticketing system issue {result.get('id')} "
                    f"for detection {detection.detection_id}"
                )
                
                return result
                
        except httpx.HTTPStatusError as e:
            logger.error(f"Ticketing system API error: {e.response.status_code} - {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Failed to create ticketing system issue: {e}")
            raise
    
    async def get_issue_status(self, issue_id: str) -> Dict[str, Any]:
        """Get status of a ticketing system issue."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.api_url}/issues/{issue_id}",
                    headers=self.headers,
                    params={"api_key": self.api_key},
                    timeout=30.0,
                )
                
                response.raise_for_status()
                return response.json()
                
        except Exception as e:
            logger.error(f"Failed to get issue status: {e}")
            raise
    
    def _map_category(self, category: str) -> str:
        """
        Map internal category to ticketing system request type.
        
        Note: This mapping should be configured based on your city's
        ticketing system setup. These are example mappings.
        """
        category_map = {
            "pothole": "Pothole",
            "debris": "Street Debris",
            "flooding": "Street Flooding",
            "sign_damage": "Traffic Sign Damage",
            "pavement_crack": "Pavement Damage",
            "dumping": "Illegal Dumping",
        }
        
        return category_map.get(category, "Other")
    
    def _generate_summary(self, detection: Detection) -> str:
        """Generate issue summary."""
        return f"{detection.category.replace('_', ' ').title()} detected on {detection.detected_at.strftime('%Y-%m-%d')}"
    
    def _generate_description(self, detection: Detection) -> str:
        """Generate issue description."""
        return (
            f"Automatically detected {detection.category.replace('_', ' ')} "
            f"by road monitoring system.\n\n"
            f"Detection confidence: {detection.confidence_score:.0%}\n"
            f"Device: {detection.device_id}\n"
            f"Detected at: {detection.detected_at.strftime('%Y-%m-%d %H:%M UTC')}\n"
            f"Location: {detection.latitude:.6f}, {detection.longitude:.6f}"
        )

# Global instance
ticketing_service = TicketingService()
