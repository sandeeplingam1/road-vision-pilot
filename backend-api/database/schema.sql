-- Road Detection System Database Schema
-- Azure SQL Database

-- Enable spatial data types
-- Detections table
CREATE TABLE detections (
    detection_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    device_id NVARCHAR(50) NOT NULL,
    category NVARCHAR(50) NOT NULL,
    confidence_score DECIMAL(3,2) NOT NULL CHECK (confidence_score BETWEEN 0 AND 1),
    
    -- Geospatial data
    location GEOGRAPHY NOT NULL,  -- PostGIS-style geography type
    latitude DECIMAL(9,6) NOT NULL,
    longitude DECIMAL(9,6) NOT NULL,
    
    -- Image reference
    image_url NVARCHAR(500) NOT NULL,
    image_blob_path NVARCHAR(500) NOT NULL,
    
    -- Timestamps
    detected_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    updated_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    
    -- Review workflow
    status NVARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected', 'submitted')),
    reviewed_by UNIQUEIDENTIFIER NULL,
    reviewed_at DATETIME2 NULL,
    rejection_reason NVARCHAR(500) NULL,
    
    -- External ticketing system integration
    ticketing_ticket_id NVARCHAR(100) NULL,
    submitted_at DATETIME2 NULL,
    
    INDEX IX_detections_status (status, detected_at DESC),
    INDEX IX_detections_device (device_id, detected_at DESC),
    INDEX IX_detections_category (category, status),
    SPATIAL INDEX SI_detections_location (location)
);

-- Devices table
CREATE TABLE devices (
    device_id NVARCHAR(50) PRIMARY KEY,
    device_name NVARCHAR(100) NOT NULL,
    truck_id NVARCHAR(50) NOT NULL,
    
    -- Status
    status NVARCHAR(20) NOT NULL DEFAULT 'offline' CHECK (status IN ('online', 'offline', 'error', 'maintenance')),
    last_seen DATETIME2 NULL,
    
    -- Configuration
    model_version NVARCHAR(50) NULL,
    configuration NVARCHAR(MAX) NULL,  -- JSON
    
    -- Metrics
    total_detections INT NOT NULL DEFAULT 0,
    last_detection_at DATETIME2 NULL,
    
    -- Telemetry
    cpu_percent DECIMAL(5,2) NULL,
    memory_percent DECIMAL(5,2) NULL,
    disk_percent DECIMAL(5,2) NULL,
    
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    updated_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    
    INDEX IX_devices_status (status, last_seen DESC)
);

-- Users table
CREATE TABLE users (
    user_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    email NVARCHAR(255) NOT NULL UNIQUE,
    full_name NVARCHAR(100) NOT NULL,
    role NVARCHAR(20) NOT NULL CHECK (role IN ('admin', 'reviewer', 'viewer')),
    
    -- Azure AD integration
    azure_ad_oid NVARCHAR(100) UNIQUE NULL,
    
    -- Status
    is_active BIT NOT NULL DEFAULT 1,
    
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    last_login DATETIME2 NULL,
    
    INDEX IX_users_role (role, is_active)
);

-- External ticketing system tickets table
CREATE TABLE ticketing_system_tickets (
    ticket_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    detection_id UNIQUEIDENTIFIER NOT NULL,
    
    -- External ticketing system data
    external_ticket_id NVARCHAR(100) NULL,
    external_status NVARCHAR(50) NULL,
    external_url NVARCHAR(500) NULL,
    
    -- Retry logic
    submission_attempts INT NOT NULL DEFAULT 0,
    last_attempt_at DATETIME2 NULL,
    last_error NVARCHAR(MAX) NULL,
    
    created_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    updated_at DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    
    FOREIGN KEY (detection_id) REFERENCES detections(detection_id) ON DELETE CASCADE,
    INDEX IX_tickets_detection (detection_id),
    INDEX IX_tickets_external_id (external_ticket_id)
);

-- Audit log table
CREATE TABLE audit_log (
    log_id UNIQUEIDENTIFIER PRIMARY KEY DEFAULT NEWID(),
    user_id UNIQUEIDENTIFIER NOT NULL,
    
    action NVARCHAR(50) NOT NULL CHECK (action IN ('approve', 'reject', 'update', 'delete', 'create_user', 'update_device')),
    entity_type NVARCHAR(50) NOT NULL,
    entity_id NVARCHAR(100) NOT NULL,
    
    -- Changes (JSON)
    changes NVARCHAR(MAX) NULL,
    
    timestamp DATETIME2 NOT NULL DEFAULT GETUTCDATE(),
    ip_address NVARCHAR(45) NULL,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    INDEX IX_audit_timestamp (timestamp DESC),
    INDEX IX_audit_user (user_id, timestamp DESC)
);

-- Foreign key from detections to users
ALTER TABLE detections
ADD FOREIGN KEY (reviewed_by) REFERENCES users(user_id);

-- Create trigger to update updated_at timestamp
GO
CREATE TRIGGER trg_detections_updated
ON detections
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE detections
    SET updated_at = GETUTCDATE()
    FROM detections d
    INNER JOIN inserted i ON d.detection_id = i.detection_id;
END;
GO

CREATE TRIGGER trg_devices_updated
ON devices
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE devices
    SET updated_at = GETUTCDATE()
    FROM devices d
    INNER JOIN inserted i ON d.device_id = i.device_id;
END;
GO

-- Insert default admin user (update with actual Azure AD OID)
INSERT INTO users (email, full_name, role, azure_ad_oid)
VALUES ('admin@yourorganization.com', 'System Administrator', 'admin', NULL);

-- Create views for common queries
GO
CREATE VIEW vw_pending_detections AS
SELECT 
    d.detection_id,
    d.device_id,
    dv.device_name,
    dv.truck_id,
    d.category,
    d.confidence_score,
    d.latitude,
    d.longitude,
    d.image_url,
    d.detected_at,
    d.status
FROM detections d
INNER JOIN devices dv ON d.device_id = dv.device_id
WHERE d.status = 'pending';
GO

CREATE VIEW vw_detection_stats AS
SELECT 
    category,
    status,
    COUNT(*) as count,
    AVG(confidence_score) as avg_confidence,
    MIN(detected_at) as first_detection,
    MAX(detected_at) as last_detection
FROM detections
GROUP BY category, status;
GO

-- Sample geospatial query (find detections within 50 meters of a point)
-- SELECT * FROM detections
-- WHERE location.STDistance(geography::Point(31.9973, -102.0779, 4326)) < 50;
