# Road Vision Pilot — Edge AI for Infrastructure Inspection

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Azure](https://img.shields.io/badge/Azure-Cloud-blue)](https://azure.microsoft.com)
[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://www.python.org)
[![Node.js](https://img.shields.io/badge/Node.js-18+-green)](https://nodejs.org)

A pilot-oriented prototype exploring edge-based detection of road issues, an Azure event-processing pipeline and a human review dashboard. Intended for controlled evaluation; no municipal deployment, detection accuracy, service-level agreement or regulatory certification is asserted.

## Key Features

- **Edge AI Detection** - YOLOv8-based real-time detection on Jetson Nano/Orin
- **Cloud-Native Architecture** - Event-driven Azure services (IoT Hub → Functions → SQL)
- **Review Dashboard** - React-based web UI for staff to review and approve detections
- **Ticketing Integration** - Automated ticket creation with any ticketing platform
- **Privacy-First** - On-device face and license plate redaction
- **Analytics** - Geographic heatmaps and detection insights

## Quick Start

### Option 1: Azure Developer CLI (Recommended)

The fastest way to deploy everything to Azure:

```bash
# Install Azure Developer CLI
curl -fsSL https://aka.ms/install-azd.sh | bash

# Login to Azure
azd auth login

# Deploy everything with one command
azd up
```

This will:
- Create all Azure resources (IoT Hub, SQL, Storage, Functions, App Service)
- Deploy backend API and frontend
- Configure networking and security
- Set up monitoring with Application Insights

**Estimated setup time:** 15–20 minutes; depends on the environment and Azure provisioning.

### Option 2: Automated Deployment Script

```bash
# Clone repository
git clone https://github.com/sandeeplingam1/road-vision-pilot.git
cd road-vision-pilot

# Run deployment script
./deploy.sh
```

### Option 3: Manual Deployment

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed step-by-step instructions.

## Documentation

**New to this project? Start here:** → **[GETTING_STARTED.md](GETTING_STARTED.md)** ← Complete beginner's guide

### Quick Links
- [Quick Start](GETTING_STARTED.md#quick-start-choose-your-path) - Setup options
- [Full Deployment Guide](DEPLOYMENT_GUIDE.md) - Step-by-step instructions  
- [Troubleshooting](GETTING_STARTED.md#troubleshooting) - Common issues & solutions
- [Contributing](CONTRIBUTING.md) - How to contribute
- [Security](SECURITY.md) - Report vulnerabilities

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
git clone https://github.com/sandeeplingam1/road-vision-pilot.git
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

The design considers privacy and operational security. Regulatory compliance, SOC 2 alignment and municipal deployment requirements require formal assessment; this repository does not establish certification.

## Illustrative Cost Estimates

These are planning assumptions, not verified current Azure pricing or realized operating costs.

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

## Proposed Project Timeline

The following describes a planning roadmap, not a verified production rollout.

- **Phase 1-2**: Infrastructure and Core Pipeline
- **Phase 3**: Cloud Backend Development (Complete)
- **Phase 4**: Frontend Dashboard (Complete)
- **Phase 5**: Testing and Hardening (4 weeks)
- **Phase 6**: Pilot Deployment (3 trucks, 4 weeks)
- **Phase 7**: Production Rollout (20 weeks)

**Illustrative roadmap:** 28 weeks, subject to testing, approval and field results.

## Support and Maintenance

### Technical Support

For technical support and system administration questions, contact your IT department or system administrator.

### Issue Reporting

For bugs or feature requests, use your organization's issue tracking system or repository issues.

## License

MIT — see [LICENSE](LICENSE).
