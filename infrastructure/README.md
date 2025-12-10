# Infrastructure as Code

Azure infrastructure defined using Bicep templates for reproducible deployments.

## Prerequisites

- Azure CLI (`az`) installed and logged in
- Azure subscription with Owner or Contributor role
- Bicep CLI (comes with Azure CLI)

## Deployment

### Development Environment

```bash
# Login to Azure
az login

# Set subscription (if you have multiple)
az account set --subscription "your-subscription-id"

# Deploy infrastructure
az deployment sub create \
  --location eastus \
  --template-file main.bicep \
  --parameters parameters.dev.json \
  --name roaddetect-dev-deployment
```

### Staging Environment

```bash
az deployment sub create \
  --location eastus \
  --template-file main.bicep \
  --parameters parameters.staging.json \
  --name roaddetect-staging-deployment
```

### Production Environment

```bash
az deployment sub create \
  --location eastus \
  --template-file main.bicep \
  --parameters parameters.prod.json \
  --name roaddetect-prod-deployment \
  --confirm-with-what-if
```

## Post-Deployment Configuration

### 1. SQL Database Setup

After deployment, you need to set the SQL admin password in Key Vault and configure the database schema.

```bash
# Get Key Vault name from deployment outputs
KV_NAME=$(az deployment sub show --name roaddetect-dev-deployment --query properties.outputs.keyVaultName.value -o tsv)

# Set SQL admin password
az keyvault secret set --vault-name $KV_NAME --name "sql-admin-password" --value "YourSecurePassword123!"

# Get SQL connection string
SQL_SERVER=$(az deployment sub show --name roaddetect-dev-deployment --query properties.outputs.sqlServerName.value -o tsv)
echo "Server: ${SQL_SERVER}.database.windows.net"
```

### 2. IoT Hub Device Connection

```bash
# Get IoT Hub connection string for devices
IOT_HUB=$(az deployment sub show --name roaddetect-dev-deployment --query properties.outputs.iotHubName.value -o tsv)
az iot hub connection-string show --hub-name $IOT_HUB --policy-name iothubowner
```

### 3. Storage Access

```bash
# Get storage account name
STORAGE=$(az deployment sub show --name roaddetect-dev-deployment -o json --query properties.outputs.storageAccountName.value -o tsv)

# Get connection string
az storage account show-connection-string --name $STORAGE
```

## Resource Overview

The deployment creates the following resources:

| Resource Type | Purpose | Cost Impact |
|--------------|---------|-------------|
| IoT Hub (S1) | Device messaging | ~$25/month |
| Event Hub (Standard) | Message queuing | ~$25/month |
| Azure Functions (Consumption) | Serverless processing | ~$40/month |
| SQL Database (S0/S1) | Metadata storage | ~$15-150/month |
| Blob Storage | Image storage | ~$30/month |
| Application Insights | Monitoring | ~$30/month |
| Key Vault | Secrets management | ~$5/month |
| Container Registry | Docker images | ~$5/month |
| App Service (B1/P1v3) | API hosting | ~$13-200/month |

## Cleanup

To delete all resources:

```bash
# Get resource group name
RG_NAME=$(az deployment sub show --name roaddetect-dev-deployment --query properties.outputs.resourceGroupName.value -o tsv)

# Delete resource group (WARNING: This deletes everything!)
az group delete --name $RG_NAME --yes --no-wait
```

## Troubleshooting

### Deployment Fails with "Name already exists"

Some resource names must be globally unique (Storage, Container Registry, Key Vault). Modify `projectName` parameter to use a unique prefix.

### SQL Deployment Fails

Ensure you have Owner or Contributor + User Access Administrator roles on the subscription.

### Can't Access Key Vault

After deployment, grant yourself access:

```bash
az keyvault set-policy --name $KV_NAME --upn your-email@domain.com \
  --secret-permissions get list set delete
```

## Security Notes

- **Production Deployment**: Change network rules to deny public access and use Private Link
- **SQL Firewall**: Update firewall rules to allow only specific IP ranges
- **Storage Access**: Disable public blob access and use SAS tokens or managed identity
- **Key Vault**: Use RBAC with least privilege principle
