# Azure Functions - Detection Processing Pipeline

Serverless functions for processing road detections from IoT devices.

## Functions

### 1. ProcessDetectionFromIoTHub
**Trigger**: Event Hub (IoT Hub messages)
**Purpose**: Process incoming detections from edge devices

**Flow**:
1. Receives detection from Event Hub
2. Validates data and checks confidence threshold
3. Uploads image to Blob Storage
4. Checks for duplicates (geospatial, within 50m and 7 days)
5. Inserts into SQL database if not duplicate
6. Updates device statistics

### 2. SyncDeviceTelemetry
**Trigger**: Timer (every 5 minutes)
**Purpose**: Update device status based on activity

**Flow**:
1. Marks devices offline if no activity in 10 minutes
2. Marks devices online if recent activity
3. Updates telemetry metrics (CPU, memory, disk)

### 3. ReprocessDetection
**Trigger**: HTTP (admin only)
**Purpose**: Manual reprocessing of detections

## Setup

### Prerequisites
- Python 3.10+
- Azure Functions Core Tools
- Azure subscription with deployed infrastructure

### Local Development

```bash
# Install Azure Functions Core Tools
# macOS:
brew tap azure/functions
brew install azure-functions-core-tools@4

# Windows:
# Download from https://docs.microsoft.com/azure/azure-functions/functions-run-local

# Install dependencies
pip install -r requirements.txt

# Configure local settings
cp local.settings.json.example local.settings.json
# Edit local.settings.json with your connection strings

# Run locally
func start
```

### Testing Event Hub Trigger Locally

The Event Hub trigger requires actual Azure Event Hub. You can:
1. Use Azure Storage Queue emulator for local testing
2. Connect to real Event Hub with connection string
3. Use HTTP trigger wrapper for testing

## Deployment

### Via Azure CLI

```bash
# Login
az login

# Get function app name from infrastructure
FUNCTION_APP=$(az deployment sub show --name roaddetect-dev-deployment --query properties.outputs.functionAppName.value -o tsv)

# Deploy
func azure functionapp publish $FUNCTION_APP
```

### Via GitHub Actions

See `.github/workflows/backend-functions.yml` for CI/CD pipeline.

## Configuration

All configuration is via environment variables / App Settings:

| Variable | Description | Example |
|----------|-------------|---------|
| SqlConnectionString | SQL Server connection string | Driver={ODBC...} |
| EventHubConnectionString | IoT Hub-compatible Event Hub | Endpoint=sb://... |
| StorageAccountName | Azure Storage account name | mystorageaccount |
| StorageContainerName | Blob container for images | detections |
| DeduplicationRadiusMeters | Duplicate detection radius | 50 |
| DeduplicationWindowDays | Duplicate detection window | 7 |
| MinConfidenceThreshold | Minimum confidence score | 0.65 |

## Monitoring

- **Application Insights**: Automatic telemetry collection
- **Metrics**: Function execution count, duration, failures
- **Logs**: All logs sent to App Insights
- **Alerts**: Configure in Azure Monitor

## Error Handling

- Failed detections are logged but not reprocessed automatically
- Consider implementing dead letter queue for critical failures
- HTTP trigger allows manual reprocessing

## Performance

- **Throughput**: Scales automatically with Event Hub partitions
- **Latency**: Typically <2 seconds per detection
- **Cost**: Pay only for executions (Consumption plan)

## Security

- Managed Identity for Azure resources (no connection strings needed in production)
- Function keys required for HTTP trigger
- Event Hub uses SAS token authentication
- SQL connection encrypted by default

## Testing

```bash
# Unit tests
pytest tests/

# Integration tests (requires Azure resources)
pytest tests/integration/
```

## Troubleshooting

### Function not triggering
- Check Event Hub connection string
- Verify consumer group exists
- Check Application Insights for errors

### Database connection failures
- Verify SQL connection string
- Check firewall rules (allow Azure services)
- Ensure ODBC Driver 18 is installed

### Image upload failures
- Verify storage account name
- Check managed identity permissions
- Ensure container exists

## License

[Add license]
