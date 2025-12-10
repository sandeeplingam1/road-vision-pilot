"""Detection service for business logic."""
import logging
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from geoalchemy2.functions import ST_DWithin, ST_MakePoint
from datetime import datetime, timedelta
from typing import Optional, List
import uuid

from app.models import Detection, Device, DetectionStatus, User
from app.schemas import (
    DetectionCreate, DetectionUpdate, DetectionApprove, DetectionReject,
    DetectionResponse
)
from app.services.blob_storage import blob_service
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class DetectionService:
    """Service for detection operations."""
    
    def get_detections(
        self,
        db: Session,
        status: Optional[DetectionStatus] = None,
        category: Optional[str] = None,
        device_id: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[List[Detection], int]:
        """
        Get detections with filtering and pagination.
        
        Returns:
            Tuple of (detections list, total count)
        """
        query = db.query(Detection).join(Device)
        
        # Apply filters
        if status:
            query = query.filter(Detection.status == status)
        if category:
            query = query.filter(Detection.category == category)
        if device_id:
            query = query.filter(Detection.device_id == device_id)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        detections = query.order_by(Detection.detected_at.desc()).offset(skip).limit(limit).all()
        
        return detections, total
    
    def get_detection(self, db: Session, detection_id: str) -> Optional[Detection]:
        """Get single detection by ID."""
        return db.query(Detection).filter(Detection.detection_id == detection_id).first()
    
    def create_detection(self, db: Session, detection: DetectionCreate) -> Detection:
        """Create a new detection."""
        # Check for duplicates
        duplicate = self.check_duplicate(
            db,
            detection.latitude,
            detection.longitude,
            detection.category,
        )
        
        if duplicate:
            logger.warning(f"Duplicate detection found: {duplicate.detection_id}")
            # Return existing instead of creating new
            return duplicate
        
        # Create geography point
        from geoalchemy2.elements import WKTElement
        point = WKTElement(f'POINT({detection.longitude} {detection.latitude})', srid=4326)
        
        # Generate image URL
        image_url = blob_service.get_blob_url(detection.image_blob_path)
        
        # Create detection
        db_detection = Detection(
            device_id=detection.device_id,
            category=detection.category,
            confidence_score=detection.confidence_score,
            location=point,
            latitude=detection.latitude,
            longitude=detection.longitude,
            image_url=image_url,
            image_blob_path=detection.image_blob_path,
            detected_at=detection.detected_at or datetime.utcnow(),
            status=DetectionStatus.PENDING,
        )
        
        db.add(db_detection)
        db.commit()
        db.refresh(db_detection)
        
        # Update device stats
        device = db.query(Device).filter(Device.device_id == detection.device_id).first()
        if device:
            device.total_detections += 1
            device.last_detection_at = db_detection.detected_at
            db.commit()
        
        logger.info(f"Created detection: {db_detection.detection_id}")
        return db_detection
    
    def update_detection(
        self,
        db: Session,
        detection_id: str,
        update: DetectionUpdate
    ) -> Optional[Detection]:
        """Update detection."""
        detection = self.get_detection(db, detection_id)
        if not detection:
            return None
        
        update_data = update.dict(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(detection, field, value)
        
        # Update location if coordinates changed
        if 'latitude' in update_data or 'longitude' in update_data:
            from geoalchemy2.elements import WKTElement
            point = WKTElement(
                f'POINT({detection.longitude} {detection.latitude})',
                srid=4326
            )
            detection.location = point
        
        db.commit()
        db.refresh(detection)
        
        logger.info(f"Updated detection: {detection_id}")
        return detection
    
    def approve_detection(
        self,
        db: Session,
        detection_id: str,
        user_id: str,
        approve_data: Optional[DetectionApprove] = None
    ) -> Optional[Detection]:
        """Approve a detection."""
        detection = self.get_detection(db, detection_id)
        if not detection:
            return None
        
        if detection.status != DetectionStatus.PENDING:
            raise ValueError(f"Detection is not pending (current status: {detection.status})")
        
        # Apply any corrections
        if approve_data:
            if approve_data.category:
                detection.category = approve_data.category
            if approve_data.latitude:
                detection.latitude = approve_data.latitude
            if approve_data.longitude:
                detection.longitude = approve_data.longitude
                
                # Update location
                from geoalchemy2.elements import WKTElement
                point = WKTElement(
                    f'POINT({detection.longitude} {detection.latitude})',
                    srid=4326
                )
                detection.location = point
        
        detection.status = DetectionStatus.APPROVED
        detection.reviewed_by = user_id
        detection.reviewed_at = datetime.utcnow()
        
        db.commit()
        db.refresh(detection)
        
        logger.info(f"Approved detection: {detection_id}")
        return detection
    
    def reject_detection(
        self,
        db: Session,
        detection_id: str,
        user_id: str,
        reject_data: DetectionReject
    ) -> Optional[Detection]:
        """Reject a detection."""
        detection = self.get_detection(db, detection_id)
        if not detection:
            return None
        
        if detection.status != DetectionStatus.PENDING:
            raise ValueError(f"Detection is not pending (current status: {detection.status})")
        
        detection.status = DetectionStatus.REJECTED
        detection.reviewed_by = user_id
        detection.reviewed_at = datetime.utcnow()
        detection.rejection_reason = reject_data.reason
        
        db.commit()
        db.refresh(detection)
        
        logger.info(f"Rejected detection: {detection_id} - Reason: {reject_data.reason}")
        return detection
    
    def check_duplicate(
        self,
        db: Session,
        latitude: float,
        longitude: float,
        category: str,
        window_days: int = 7,
        radius_meters: int = 50,
    ) -> Optional[Detection]:
        """
        Check for duplicate detections within radius and time window.
        
        Args:
            db: Database session
            latitude: Latitude of detection
            longitude: Longitude of detection
            category: Detection category
            window_days: Days to look back
            radius_meters: Search radius in meters
            
        Returns:
            Existing detection if duplicate found, None otherwise
        """
        cutoff_date = datetime.utcnow() - timedelta(days=window_days)
        
        # Create point for search
        from geoalchemy2.elements import WKTElement
        search_point = WKTElement(f'POINT({longitude} {latitude})', srid=4326)
        
        # Find detections within radius
        # Using ST_DWithin for geography distance in meters
        duplicate = db.query(Detection).filter(
            and_(
                Detection.category == category,
                Detection.detected_at >= cutoff_date,
                Detection.status.in_([DetectionStatus.PENDING, DetectionStatus.APPROVED, DetectionStatus.SUBMITTED]),
                func.ST_DWithin(Detection.location, search_point, radius_meters, True)
            )
        ).first()
        
        return duplicate
    
    def get_map_detections(
        self,
        db: Session,
        min_lat: float,
        max_lat: float,
        min_lng: float,
        max_lng: float,
        status: Optional[DetectionStatus] = None,
    ) -> List[Detection]:
        """Get detections within bounding box for map view."""
        query = db.query(Detection).filter(
            and_(
                Detection.latitude >= min_lat,
                Detection.latitude <= max_lat,
                Detection.longitude >= min_lng,
                Detection.longitude <= max_lng,
            )
        )
        
        if status:
            query = query.filter(Detection.status == status)
        
        return query.limit(1000).all()  # Limit for performance


# Global instance
detection_service = DetectionService()
