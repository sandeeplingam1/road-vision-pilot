# Midland Smart Road Issue Detection System

An enterprise-grade AI-powered road issue detection system for the City of Midland. Automatically detects potholes, debris, illegal dumping, and infrastructure damage using cameras mounted on trash trucks, with automated SeeClickFix integration.

## 🏗️ System Architecture

- **Edge AI Devices**: YOLOv8-based detection running on Jetson Nano/Orin in city vehicles
- **Cloud Backend**: Event-driven Azure architecture (IoT Hub → Event Hub → Functions → SQL/Blob)
- **Staff Dashboard**: React-based web UI for detection review and approval
- **SeeClickFix Integration**: Automated ticket creation with retry logic and deduplication

## 📁 Project Structure

```
road-vision-pilot/
├── infrastructure/          # Azure Infrastructure as Code (Bicep)
├── edge-device/            # Edge AI detection system (Python)
├── backend-functions/      # Azure Functions for message processing
├── backend-api/           # FastAPI REST API for dashboard
├── frontend/              # React staff dashboard
├── mlops/                 # ML training and deployment pipelines
├── monitoring/            # Azure Monitor dashboards and alerts
├── e2e-tests/            # End-to-end tests (Playwright)
├── load-tests/           # Performance tests (K6)
├── docs/                 # Documentation
└── .github/workflows/    # CI/CD pipelines
```

## 🚀 Quick Start

### Prerequisites

- Azure subscription with owner permissions
- Python 3.10+
- Node.js 18+
- Docker
- Azure CLI

### Local Development Setup

```bash
# Clone repository
git clone <repository-url>
cd road-vision-pilot

# Set up infrastructure
cd infrastructure
az login
az deployment sub create --location eastus --template-file main.bicep --parameters parameters.dev.json

# Edge device development
cd ../edge-device
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Backend API
cd ../backend-api
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Frontend
cd ../frontend
npm install
npm start
```

## 🧪 Testing

```bash
# Run all tests
./scripts/test-all.sh

# Unit tests
cd edge-device && pytest tests/
cd backend-api && pytest tests/
cd frontend && npm test

# E2E tests
cd e2e-tests && npx playwright test

# Load tests
cd load-tests && k6 run device-load-test.js
```

## 📊 Monitoring

- **Operations Dashboard**: Azure Portal → Dashboards → "Road Detection Operations"
- **Application Insights**: Real-time telemetry and error tracking
- **Device Health**: IoT Hub → Devices → Monitor tab

## 🔒 Security

- Azure AD authentication for all user access
- RBAC with least privilege principle
- Data encryption at rest and in transit
- Privacy redaction on edge (faces, license plates)
- Full audit logging

## 📖 Documentation

- [Architecture Overview](docs/architecture.md)
- [API Reference](docs/api-reference.md)
- [Edge Device Setup Guide](docs/edge-device-setup.md)
- [Operations Runbook](docs/operations-runbook.md)
- [User Manual](docs/user-manual.md)
- [Security & Compliance](docs/security-compliance.md)

## 💰 Cost Estimate

- **Azure**: ~$321/month (IoT Hub, Functions, SQL, Storage, Monitoring)
- **Cellular**: ~$30/truck/month
- **Hardware**: ~$600/truck one-time

**Pilot (3 trucks)**: ~$411/month

## 📅 Project Timeline

- **Phase 1-2**: Foundation & Core Pipeline (7 weeks)
- **Phase 3-4**: Dashboard & Integration (6 weeks)
- **Phase 5**: Hardening & Testing (3 weeks)
- **Phase 6**: Production Rollout (4 weeks)

**Total**: 16-20 weeks to full production

## 👥 Team

Built for the City of Midland by [Your Team/Department Name]

## 📄 License

[Add appropriate license for city project]
