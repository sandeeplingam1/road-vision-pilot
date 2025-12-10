"""User management API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.auth import get_current_user, require_admin, AuthenticatedUser
from app.schemas import UserResponse, UserCreate
from app.models import User
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
def get_current_user_info(
    user: AuthenticatedUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get current user information."""
    db_user = db.query(User).filter(User.azure_ad_oid == user.user_id).first()
    
    if not db_user:
        # User authenticated but not in database
        # This could auto-create the user or return minimal info
        return UserResponse(
            user_id=user.user_id,
            email=user.email,
            full_name=user.name,
            role="viewer",
            is_active=True,
            last_login=None,
        )
    
    # Update last login
    db_user.last_login = datetime.utcnow()
    db.commit()
    
    return UserResponse.from_orm(db_user)


@router.get("", response_model=List[UserResponse])
def list_users(
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(require_admin),
):
    """List all users (admin only)."""
    users = db.query(User).order_by(User.full_name).all()
    return [UserResponse.from_orm(u) for u in users]


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(require_admin),
):
    """Create a new user (admin only)."""
    # Check if user already exists
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User with email {user_data.email} already exists"
        )
    
    # Create user
    db_user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        role=user_data.role,
        azure_ad_oid=user_data.azure_ad_oid,
        is_active=True,
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    logger.info(f"Created user: {db_user.email}")
    return UserResponse.from_orm(db_user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    user: AuthenticatedUser = Depends(require_admin),
):
    """Delete a user (admin only)."""
    db_user = db.query(User).filter(User.user_id == user_id).first()
    
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User not found: {user_id}"
        )
    
    # Soft delete by marking inactive instead of actual deletion
    # to preserve audit trail
    db_user.is_active = False
    db.commit()
    
    logger.info(f"Deactivated user: {db_user.email}")
