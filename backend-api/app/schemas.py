"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional
from enum import Enum


class DetectionStatus(str, Enum):
    """Detection status."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUBMITTED = "submitted"


class DetectionCategory(str, Enum):
    """Detection categories."""
    POTHOLE = "pothole"
    DEBRIS = "debris"
    FLOODING = "flooding"
    SIGN_DAMAGE = "sign_damage"
    PAVEMENT_CRACK = "pavement_crack"
    DUMPING = "dumping"


class UserRole(str, Enum):
    """User roles."""
    ADMIN = "admin"
    REVIEWER = "reviewer"
    VIEWER = "viewer"


# Detection schemas
class DetectionBase(BaseModel):
    """Base detection schema."""
    category: DetectionCategory
    confidence_score: float = Field(ge=0.0, le=1.0)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class DetectionCreate(DetectionBase):
    """Schema for creating detection."""
    device_id: str
    image_blob_path: str
    detected_at: Optional[datetime] = None


class DetectionUpdate(BaseModel):
    """Schema for updating detection."""
    category: Optional[DetectionCategory] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)


class DetectionResponse(DetectionBase):
    """Schema for detection response."""
    detection_id: str
    device_id: str
    device_name: Optional[str] = None
    truck_id: Optional[str] = None
    image_url: str
    detected_at: datetime
    created_at: datetime
    status: DetectionStatus
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    ticketing_ticket_id: Optional[str] = None
    
    class Config:
        from_attributes = True


class DetectionApprove(BaseModel):
    """Schema for approving detection."""
    category: Optional[DetectionCategory] = None  # Can correct category
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class DetectionReject(BaseModel):
    """Schema for rejecting detection."""
    reason: str = Field(min_length=1, max_length=500)


# Device schemas
class DeviceResponse(BaseModel):
    """Schema for device response."""
    device_id: str
    device_name: str
    truck_id: str
    status: str
    last_seen: Optional[datetime] = None
    model_version: Optional[str] = None
    total_detections: int
    last_detection_at: Optional[datetime] = None
    cpu_percent: Optional[float] = None
    memory_percent: Optional[float] = None
    disk_percent: Optional[float] = None
    
    class Config:
        from_attributes = True


class DeviceUpdate(BaseModel):
    """Schema for updating device."""
    device_name: Optional[str] = None
    truck_id: Optional[str] = None
    configuration: Optional[dict] = None


# User schemas
class UserResponse(BaseModel):
    """Schema for user response."""
    user_id: str
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    """Schema for creating user."""
    email: str = Field(pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    full_name: str = Field(min_length=1, max_length=100)
    role: UserRole
    azure_ad_oid: Optional[str] = None


# Analytics schemas
class DetectionStats(BaseModel):
    """Schema for detection statistics."""
    total: int
    pending: int
    approved: int
    rejected: int
    submitted: int
    avg_confidence: float


class CategoryStats(BaseModel):
    """Schema for category statistics."""
    category: str
    count: int
    avg_confidence: float


class HeatmapPoint(BaseModel):
    """Schema for heatmap data point."""
    latitude: float
    longitude: float
    count: int
    categories: list[str]


# Pagination schemas
class PaginatedResponse(BaseModel):
    """Schema for paginated responses."""
    items: list
    total: int
    page: int
    page_size: int
    total_pages: int


# External Ticketing System schemas
class TicketingSystemTicketResponse(BaseModel):
    """Schema for external ticketing system ticket response."""
    ticket_id: str
    detection_id: str
    external_ticket_id: Optional[str] = None
    external_status: Optional[str] = None
    external_url: Optional[str] = None
    submission_attempts: int
    last_error: Optional[str] = None
    
    class Config:
        from_attributes = True
