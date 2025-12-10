"""Device management API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.auth import get_current_user, require_admin, AuthenticatedUser
from app.schemas import DeviceResponse, DeviceUpdate
from app.models import Device
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("", response_model=List[DeviceResponse])
def list_devices(
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    """List all devices."""
    devices = db.query(Device).order_by(Device.device_name).all()
    return [DeviceResponse.from_orm(d) for d in devices]


@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(
    device_id: str,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    """Get device details."""
    device = db.query(Device).filter(Device.device_id == device_id).first()
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device not found: {device_id}"
        )
    
    return DeviceResponse.from_orm(device)


@router.put("/{device_id}", response_model=DeviceResponse)
def update_device(
    device_id: str,
    update: DeviceUpdate,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(require_admin),
):
    """Update device configuration (admin only)."""
    device = db.query(Device).filter(Device.device_id == device_id).first()
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device not found: {device_id}"
        )
    
    update_data = update.dict(exclude_unset=True)
    
    for field, value in update_data.items():
        if field == "configuration":
            import json
            setattr(device, field, json.dumps(value))
        else:
            setattr(device, field, value)
    
    db.commit()
    db.refresh(device)
    
    logger.info(f"Updated device: {device_id}")
    return DeviceResponse.from_orm(device)
