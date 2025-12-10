# Backend API

FastAPI-based REST API for the Midland Smart Road Detection System.

## Features

- ✅ Azure AD authentication with RBAC
- ✅ RESTful endpoints for detections, devices, users
- ✅ Geospatial deduplication
- ✅ SeeClickFix integration
- ✅ Analytics and reporting
- ✅ OpenAPI documentation
- ✅ Azure Blob Storage integration

## Setup

### Prerequisites

- Python 3.10+
- SQL Server (Azure SQL)
- Azure Blob Storage
- Azure AD tenant

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Configuration

1. Copy `.env.example` to `.env`
2. Fill in your Azure credentials and database connection string

### Database Setup

```bash
# Run schema creation
# Connect to your SQL database and run:
cat database/schema.sql | sqlcmd -S your-server.database.windows.net -d your-database -U username -P password
```

### Run Development Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

## API Endpoints

### Authentication
All endpoints require Azure AD Bearer token in Authorization header:
```
Authorization: Bearer <your-token>
```

### Detections
- `GET /api/detections` - List detections (filterable by status, category, device)
- `GET /api/detections/{id}` - Get single detection
- `GET /api/detections/map` - Get detections in bounding box (for map view)
- `POST /api/detections/{id}/approve` - Approve detection (reviewer role)
- `POST /api/detections/{id}/reject` - Reject detection (reviewer role)
- `DELETE /api/detections/{id}` - Delete detection (admin only)

### Devices
- `GET /api/devices` - List all devices
- `GET /api/devices/{id}` - Get device details
- `PUT /api/devices/{id}` - Update device configuration (admin only)

### Analytics
- `GET /api/analytics/summary` - Summary statistics
- `GET /api/analytics/by-category` - Breakdown by category
- `GET /api/analytics/heatmap` - Heatmap data for geographic visualization

### Users
- `GET /api/users/me` - Get current user info
- `GET /api/users` - List all users (admin only)
- `POST /api/users` - Create user (admin only)
- `DELETE /api/users/{id}` - Deactivate user (admin only)

## Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html
```

## Deployment

### Azure App Service

```bash
# Login to Azure
az login

# Create App Service (if not using Bicep)
az webapp up --name your-api-name --resource-group your-rg --runtime "PYTHON:3.10"

# Configure app settings
az webapp config appsettings set --name your-api-name --resource-group your-rg --settings @appsettings.json
```

### Docker

```bash
# Build image
docker build -t road-detection-api .

# Run container
docker run -p 8000:8000 --env-file .env road-detection-api
```

## Architecture

- **FastAPI** - Modern async web framework
- **SQLAlchemy** - ORM for database operations
- **Pydantic** - Request/response validation
- **Azure SDK** - Integration with Azure services
- **MSAL** - Azure AD authentication

## Security

- Azure AD JWT token validation
- Role-based access control (Admin, Reviewer, Viewer)
- SQL injection protection (parameterized queries)
- CORS configuration
- Secrets in Azure Key Vault (production)

## Performance

- Connection pooling for database
- Async endpoints where applicable
- Geospatial indexes on location queries
- Image URLs with SAS tokens (no proxy needed)

## Logging

Application logs to stdout/stderr and optionally to Application Insights.

Configure log level via environment:
```bash
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
```

## License

[Add license]
