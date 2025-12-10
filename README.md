# Smart Road Issue Detection System

An enterprise-grade AI-powered road issue detection system for municipal governments. Automatically detects potholes, debris, illegal dumping, and infrastructure damage using cameras mounted on trash trucks, with automated ticketing system integration.

## System Architecture

- **Edge AI Devices**: YOLOv8-based detection running on Jetson Nano/Orin in city vehicles
- **Cloud Backend**: Event-driven Azure architecture (IoT Hub → Event Hub → Functions → SQL/Blob)
- **Staff Dashboard**: React-based web UI for detection review and approval
- **Ticketing System Integration**: Automated ticket creation with retry logic and deduplication

## Project Structure

```
road-vision-pilot/
├── infrastructure/          # Azure Infrastructure as Code (Bicep)
├── edge-device/            # Edge AI detection system (Python)
├── backend-functions/      # Azure Functions for message processing
├── backend-api/            # FastAPI REST API for dashboard
├── frontend/               # React staff dashboard
└── docs/                   # Documentation
```

## Quick Start

### Prerequisites

- Azure subscription with owner permissions
- Python 3.10+
- Node.js 18+
- Azure CLI
- Docker (optional)

### Automated Deployment

```bash
# Clone repository
git clone <repository-url>
cd road-vision-pilot

# Run automated deployment script
./deploy.sh
```

The deployment script will:
1. Verify prerequisites
2. Authenticate with Azure
3. Deploy all infrastructure
4. Configure services
5. Create test IoT device

### Manual Deployment

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed step-by-step instructions.

## Development Setup

### Edge Device

```bash
cd edge-device
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Backend API

```bash
cd backend-api
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Dashboard

```bash
cd frontend
npm install
npm run dev
```

## Testing

### Unit Tests

```bash
# Edge device
cd edge-device && pytest tests/

# Backend API
cd backend-api && pytest tests/

# Frontend
cd frontend && npm test
```

### Integration Tests

```bash
# Full system test
./scripts/integration-test.sh
```

## Monitoring and Operations

### Azure Resources

- **Application Insights**: Real-time telemetry and error tracking
- **IoT Hub**: Device connectivity and message routing
- **Azure Monitor**: Infrastructure metrics and alerts

### Dashboards

Access monitoring dashboards in Azure Portal:
- Operations Dashboard: Real-time system health
- Detection Analytics: Processing statistics
- Device Health: Edge device status and metrics

## Security

### Authentication and Authorization

- Azure AD integration for all user access
- Role-based access control (RBAC)
  - Admin: Full system access
  - Reviewer: Detection approval/rejection
  - Viewer: Read-only access

### Data Protection

- Encryption at rest: Azure SQL TDE, Blob Storage encryption
- Encryption in transit: TLS 1.2+ for all connections
- Privacy redaction: On-device face and license plate blurring
- Audit logging: Complete audit trail in Azure SQL

### Compliance

- GDPR-compliant data handling
- SOC 2 considerations
- Government security requirements

## Cost Estimates

### Development Environment

- Azure services: $150/month
- 3 test trucks: $90/month cellular
- **Total**: $240/month

### Production (30 trucks)

- Azure services: $320/month
- Cellular data: $900/month (30 trucks × $30)
- **Total**: $1,220/month

### One-Time Hardware Costs

- Per truck: $600-800
- 30 trucks: $18,000-$24,000

## Documentation

- [Deployment Guide](DEPLOYMENT_GUIDE.md) - Step-by-step deployment instructions
- [Quick Start Guide](QUICK_START.md) - Automated deployment with deploy.sh
- [Architecture Overview](docs/architecture.md) - System design and components
- [API Reference](docs/api-reference.md) - REST API documentation
- [Operations Runbook](docs/operations-runbook.md) - Day-to-day operations
- [Security and Compliance](docs/security-compliance.md) - Security controls

## Project Timeline

- **Phase 1-2**: Infrastructure and Core Pipeline (Complete)
- **Phase 3**: Cloud Backend Development (Complete)
- **Phase 4**: Frontend Dashboard (Complete)
- **Phase 5**: Testing and Hardening (4 weeks)
- **Phase 6**: Pilot Deployment (3 trucks, 4 weeks)
- **Phase 7**: Production Rollout (20 weeks)

**Total to Production**: 28 weeks

## Support and Maintenance

### Technical Support

For technical support and system administration questions, contact your IT department or system administrator.

### Issue Reporting

For bugs or feature requests, use your organization's issue tracking system or repository issues.

## License

Copyright © 2024 [Your Organization]. All rights reserved.

This is an open-source project template. Update license terms as needed for your organization.
