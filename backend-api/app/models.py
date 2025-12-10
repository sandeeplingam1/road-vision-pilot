"""Database models using SQLAlchemy."""
from datetime import datetime
from sqlalchemy import (
    Column, String, Float, DateTime, Integer, Boolean,
    ForeignKey, CheckConstraint, Index, Text, Enum as SQLEnum
)
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geography
import uuid
import enum

Base = declarative_base()


class DetectionStatus(str, enum.Enum):
    """Detection status enum."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUBMITTED = "submitted"


class DeviceStatus(str, enum.Enum):
    """Device status enum."""
    ONLINE = "online"
    OFFLINE = "offline"
    ERROR = "error"
    MAINTENANCE = "maintenance"


class UserRole(str, enum.Enum):
    """User role enum."""
    ADMIN = "admin"
    REVIEWER = "reviewer"
    VIEWER = "viewer"


class Detection(Base):
    """Detection model."""
    __tablename__ = "detections"
    
    detection_id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
    device_id = Column(String(50), ForeignKey("devices.device_id"), nullable=False)
    category = Column(String(50), nullable=False)
    confidence_score = Column(Float, nullable=False)
    
    # Geospatial
    location = Column(Geography(geometry_type='POINT', srid=4326), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Image
    image_url = Column(String(500), nullable=False)
    image_blob_path = Column(String(500), nullable=False)
    
    # Timestamps
    detected_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Review workflow
    status = Column(SQLEnum(DetectionStatus), nullable=False, default=DetectionStatus.PENDING)
    reviewed_by = Column(UNIQUEIDENTIFIER, ForeignKey("users.user_id"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    rejection_reason = Column(String(500), nullable=True)
    
    # External ticketing system
    ticketing_ticket_id = Column(String(100), nullable=True)
    submitted_at = Column(DateTime, nullable=True)
    
    # Relationships
    device = relationship("Device", back_populates="detections")
    reviewer = relationship("User", foreign_keys=[reviewed_by])
    ticket = relationship("TicketingSystemTicket", back_populates="detection", uselist=False)
    
    # Indexes
    __table_args__ = (
        Index('ix_detections_status', 'status', 'detected_at'),
        Index('ix_detections_device', 'device_id', 'detected_at'),
        Index('ix_detections_category', 'category', 'status'),
        CheckConstraint('confidence_score >= 0 AND confidence_score <= 1'),
    )


class Device(Base):
    """Device model."""
    __tablename__ = "devices"
    
    device_id = Column(String(50), primary_key=True)
    device_name = Column(String(100), nullable=False)
    truck_id = Column(String(50), nullable=False)
    
    # Status
    status = Column(SQLEnum(DeviceStatus), nullable=False, default=DeviceStatus.OFFLINE)
    last_seen = Column(DateTime, nullable=True)
    
    # Configuration
    model_version = Column(String(50), nullable=True)
    configuration = Column(Text, nullable=True)  # JSON
    
    # Metrics
    total_detections = Column(Integer, nullable=False, default=0)
    last_detection_at = Column(DateTime, nullable=True)
    
    # Telemetry
    cpu_percent = Column(Float, nullable=True)
    memory_percent = Column(Float, nullable=True)
    disk_percent = Column(Float, nullable=True)
    
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    detections = relationship("Detection", back_populates="device")
    
    __table_args__ = (
        Index('ix_devices_status', 'status', 'last_seen'),
    )


class User(Base):
    """User model."""
    __tablename__ = "users"
    
    user_id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
    email = Column(String(255), nullable=False, unique=True)
    full_name = Column(String(100), nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False)
    
    # Azure AD
    azure_ad_oid = Column(String(100), unique=True, nullable=True)
    
    # Status
    is_active = Column(Boolean, nullable=False, default=True)
    
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    __table_args__ = (
        Index('ix_users_role', 'role', 'is_active'),
    )


class TicketingSystemTicket(Base):
    """External ticketing system ticket model."""
    __tablename__ = "ticketing_system_tickets"
    
    ticket_id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
    detection_id = Column(UNIQUEIDENTIFIER, ForeignKey("detections.detection_id", ondelete="CASCADE"), nullable=False)
    
    # External ticketing system data
    external_ticket_id = Column(String(100), nullable=True)
    external_status = Column(String(50), nullable=True)
    external_url = Column(String(500), nullable=True)
    
    # Retry logic
    submission_attempts = Column(Integer, nullable=False, default=0)
    last_attempt_at = Column(DateTime, nullable=True)
    last_error = Column(Text, nullable=True)
    
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    detection = relationship("Detection", back_populates="ticket")
    
    __table_args__ = (
        Index('ix_tickets_detection', 'detection_id'),
        Index('ix_tickets_external_id', 'external_ticket_id'),
    )


class AuditLog(Base):
    """Audit log model."""
    __tablename__ = "audit_log"
    
    log_id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
    user_id = Column(UNIQUEIDENTIFIER, ForeignKey("users.user_id"), nullable=False)
    
    action = Column(String(50), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(String(100), nullable=False)
    
    changes = Column(Text, nullable=True)  # JSON
    
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    ip_address = Column(String(45), nullable=True)
    
    __table_args__ = (
        Index('ix_audit_timestamp', 'timestamp'),
        Index('ix_audit_user', 'user_id', 'timestamp'),
    )
