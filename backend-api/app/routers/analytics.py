"""Analytics API endpoints."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta
from typing import List

from app.database import get_db
from app.auth import get_current_user, AuthenticatedUser
from app.schemas import DetectionStats, CategoryStats, HeatmapPoint
from app.models import Detection, DetectionStatus
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=DetectionStats)
def get_summary_stats(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    """Get summary statistics for detections."""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    # Query stats
    total = db.query(func.count(Detection.detection_id)).filter(
        Detection.detected_at >= cutoff_date
    ).scalar()
    
    pending = db.query(func.count(Detection.detection_id)).filter(
        and_(
            Detection.detected_at >= cutoff_date,
            Detection.status == DetectionStatus.PENDING
        )
    ).scalar()
    
    approved = db.query(func.count(Detection.detection_id)).filter(
        and_(
            Detection.detected_at >= cutoff_date,
            Detection.status == DetectionStatus.APPROVED
        )
    ).scalar()
    
    rejected = db.query(func.count(Detection.detection_id)).filter(
        and_(
            Detection.detected_at >= cutoff_date,
            Detection.status == DetectionStatus.REJECTED
        )
    ).scalar()
    
    submitted = db.query(func.count(Detection.detection_id)).filter(
        and_(
            Detection.detected_at >= cutoff_date,
            Detection.status == DetectionStatus.SUBMITTED
        )
    ).scalar()
    
    avg_confidence = db.query(func.avg(Detection.confidence_score)).filter(
        Detection.detected_at >= cutoff_date
    ).scalar() or 0.0
    
    return DetectionStats(
        total=total,
        pending=pending,
        approved=approved,
        rejected=rejected,
        submitted=submitted,
        avg_confidence=float(avg_confidence),
    )


@router.get("/by-category", response_model=List[CategoryStats])
def get_category_stats(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    """Get statistics by category."""
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    results = db.query(
        Detection.category,
        func.count(Detection.detection_id).label('count'),
        func.avg(Detection.confidence_score).label('avg_confidence')
    ).filter(
        Detection.detected_at >= cutoff_date
    ).group_by(
        Detection.category
    ).all()
    
    return [
        CategoryStats(
            category=r.category,
            count=r.count,
            avg_confidence=float(r.avg_confidence)
        )
        for r in results
    ]


@router.get("/heatmap", response_model=List[HeatmapPoint])
def get_heatmap_data(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    """
    Get heatmap data for geographic visualization.
    Groups detections by approximate location.
    """
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    # Round coordinates to 4 decimal places (~11 meter precision)
    # to group nearby detections
    results = db.query(
        func.round(Detection.latitude, 4).label('lat'),
        func.round(Detection.longitude, 4).label('lng'),
        func.count(Detection.detection_id).label('count'),
        func.string_agg(Detection.category, ',').label('categories')
    ).filter(
        Detection.detected_at >= cutoff_date
    ).group_by(
        func.round(Detection.latitude, 4),
        func.round(Detection.longitude, 4)
    ).having(
        func.count(Detection.detection_id) >= 2  # Only clusters
    ).all()
    
    return [
        HeatmapPoint(
            latitude=float(r.lat),
            longitude=float(r.lng),
            count=r.count,
            categories=list(set(r.categories.split(','))) if r.categories else []
        )
        for r in results
    ]
