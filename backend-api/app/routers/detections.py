"""Detection management API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.auth import get_current_user, require_reviewer, AuthenticatedUser
from app.schemas import (
    DetectionResponse, DetectionApprove, DetectionReject,
    PaginatedResponse, DetectionStatus
)
from app.services.detection_service import detection_service
from app.services.ticketing_service import ticketing_service
from app.models import TicketingSystemTicket
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/detections", tags=["detections"])


@router.get("", response_model=PaginatedResponse)
def list_detections(
    status: Optional[DetectionStatus] = None,
    category: Optional[str] = None,
    device_id: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    """List detections with filtering and pagination."""
    skip = (page - 1) * page_size
    
    detections, total = detection_service.get_detections(
        db=db,
        status=status,
        category=category,
        device_id=device_id,
        skip=skip,
        limit=page_size,
    )
    
    # Convert to response schema
    items = [DetectionResponse.from_orm(d) for d in detections]
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get("/{detection_id}", response_model=DetectionResponse)
def get_detection(
    detection_id: str,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    """Get single detection by ID."""
    detection = detection_service.get_detection(db, detection_id)
    
    if not detection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Detection not found: {detection_id}"
        )
    
    return DetectionResponse.from_orm(detection)


@router.get("/map", response_model=List[DetectionResponse])
def get_map_detections(
    min_lat: float = Query(..., ge=-90, le=90),
    max_lat: float = Query(..., ge=-90, le=90),
    min_lng: float = Query(..., ge=-180, le=180),
    max_lng: float = Query(..., ge=-180, le=180),
    status: Optional[DetectionStatus] = None,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    """Get detections within bounding box for map view."""
    detections = detection_service.get_map_detections(
        db=db,
        min_lat=min_lat,
        max_lat=max_lat,
        min_lng=min_lng,
        max_lng=max_lng,
        status=status,
    )
    
    return [DetectionResponse.from_orm(d) for d in detections]


@router.post("/{detection_id}/approve", response_model=DetectionResponse)
async def approve_detection(
    detection_id: str,
    approve_data: Optional[DetectionApprove] = None,
    submit_to_ticketing: bool = Query(True, description="Submit to external ticketing system immediately"),
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(require_reviewer),
):
    """Approve a detection and optionally submit to external ticketing system."""
    try:
        # Approve detection
        detection = detection_service.approve_detection(
            db=db,
            detection_id=detection_id,
            user_id=user.user_id,
            approve_data=approve_data,
        )
        
        if not detection:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Detection not found: {detection_id}"
            )
        
        # Submit to ticketing system if requested
        if submit_to_ticketing:
            try:
                ticket_result = await ticketing_service.create_issue(
                    detection=detection,
                    image_url=detection.image_url,
                )
                
                # Create ticket record
                ticket = TicketingSystemTicket(
                    detection_id=detection.detection_id,
                    external_ticket_id=ticket_result.get("id"),
                    external_status=ticket_result.get("status"),
                    external_url=ticket_result.get("url"),
                    submission_attempts=1,
                )
                db.add(ticket)
                
                # Update detection
                detection.status = DetectionStatus.SUBMITTED
                detection.ticketing_ticket_id = ticket_result.get("id")
                detection.submitted_at = datetime.utcnow()
                
                db.commit()
                db.refresh(detection)
                
                logger.info(f"Submitted detection {detection_id} to ticketing system: {ticket.external_ticket_id}")
                
            except Exception as e:
                logger.error(f"Failed to submit to ticketing system: {e}")
                # Don't fail the approval, just log the error
                # Ticket can be retried later
        
        return DetectionResponse.from_orm(detection)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{detection_id}/reject", response_model=DetectionResponse)
def reject_detection(
    detection_id: str,
    reject_data: DetectionReject,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(require_reviewer),
):
    """Reject a detection with reason."""
    try:
        detection = detection_service.reject_detection(
            db=db,
            detection_id=detection_id,
            user_id=user.user_id,
            reject_data=reject_data,
        )
        
        if not detection:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Detection not found: {detection_id}"
            )
        
        return DetectionResponse.from_orm(detection)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{detection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_detection(
    detection_id: str,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(require_admin),
):
    """Delete a detection (admin only)."""
    detection = detection_service.get_detection(db, detection_id)
    
    if not detection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Detection not found: {detection_id}"
        )
    
    db.delete(detection)
    db.commit()
    
    logger.info(f"Deleted detection: {detection_id}")
