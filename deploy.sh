#!/bin/bash

# Road Detection System - Automated Deployment Script
# This script handles the complete deployment to Azure

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Functions
print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

# Check prerequisites
check_prerequisites() {
    print_header "Checking Prerequisites"
    
    # Check Azure CLI
    if ! command -v az &> /dev/null; then
        print_error "Azure CLI not found. Please install: https://docs.microsoft.com/cli/azure/install-azure-cli"
        exit 1
    fi
    print_success "Azure CLI installed"
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 not found. Please install Python 3.10 or later"
        exit 1
    fi
    print_success "Python 3 installed"
    
    # Check Node.js
    if ! command -v npm &> /dev/null; then
        print_error "Node.js/npm not found. Please install Node.js 18+"
        exit 1
    fi
    print_success "Node.js/npm installed"
    
    # Check Azure Functions Core Tools
    if ! command -v func &> /dev/null; then
        print_warning "Azure Functions Core Tools not found"
        print_info "Install with: brew tap azure/functions && brew install azure-functions-core-tools@4"
        read -p "Continue without Functions deployment? (y/n) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    else
        print_success "Azure Functions Core Tools installed"
    fi
}

# Azure login
azure_login() {
    print_header "Azure Authentication"
    
    # Check if already logged in
    if az account show &> /dev/null; then
        CURRENT_USER=$(az account show --query user.name -o tsv)
        print_success "Already logged in as: $CURRENT_USER"
        read -p "Continue with this account? (y/n) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            az logout
            az login
        fi
    else
        print_info "Opening browser for Azure login..."
        az login
    fi
    
    # Select subscription
    print_info "\nAvailable subscriptions:"
    az account list --output table
    
    read -p "Enter subscription ID (or press Enter to use default): " SUB_ID
    if [ ! -z "$SUB_ID" ]; then
        az account set --subscription "$SUB_ID"
        print_success "Subscription set: $SUB_ID"
    fi
}

# Resource group selection/creation
setup_resource_group() {
    print_header "Resource Group Setup"
    
    print_info "Available resource groups:"
    az group list --output table
    
    echo -e "\nOptions:"
    echo "1. Use existing resource group"
    echo "2. Create new resource group"
    read -p "Choose option (1 or 2): " RG_OPTION
    
    if [ "$RG_OPTION" == "1" ]; then
        read -p "Enter existing resource group name: " RESOURCE_GROUP
        if ! az group show --name "$RESOURCE_GROUP" &> /dev/null; then
            print_error "Resource group '$RESOURCE_GROUP' not found"
            exit 1
        fi
        print_success "Using existing resource group: $RESOURCE_GROUP"
    else
        read -p "Enter new resource group name [roaddetect-dev-rg]: " RESOURCE_GROUP
        RESOURCE_GROUP=${RESOURCE_GROUP:-roaddetect-dev-rg}
        
        read -p "Enter location [eastus]: " LOCATION
        LOCATION=${LOCATION:-eastus}
        
        print_info "Creating resource group: $RESOURCE_GROUP in $LOCATION..."
        az group create --name "$RESOURCE_GROUP" --location "$LOCATION"
        print_success "Resource group created"
    fi
    
    export RESOURCE_GROUP
    export LOCATION=${LOCATION:-eastus}
}

# Deploy infrastructure
deploy_infrastructure() {
    print_header "Deploying Azure Infrastructure"
    
    cd infrastructure
    
    # Generate deployment name
    DEPLOYMENT_NAME="roaddetect-$(date +%Y%m%d-%H%M%S)"
    
    print_info "Deploying Bicep templates..."
    print_info "Deployment name: $DEPLOYMENT_NAME"
    print_warning "This may take 10-15 minutes..."
    
    az deployment sub create \
        --location "$LOCATION" \
        --template-file main.bicep \
        --parameters parameters.dev.json \
        --parameters location="$LOCATION" resourceGroupName="$RESOURCE_GROUP" \
        --name "$DEPLOYMENT_NAME"
    
    print_success "Infrastructure deployed successfully!"
    
    # Get outputs
    print_info "Retrieving deployment outputs..."
    
    IOT_HUB_NAME=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.iotHubName.value -o tsv)
    SQL_SERVER=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.sqlServerName.value -o tsv)
    STORAGE_ACCOUNT=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.storageAccountName.value -o tsv)
    APP_SERVICE=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.appServiceName.value -o tsv)
    FUNCTION_APP=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.functionAppName.value -o tsv)
    KEY_VAULT=$(az deployment sub show --name "$DEPLOYMENT_NAME" --query properties.outputs.keyVaultName.value -o tsv)
    
    export IOT_HUB_NAME SQL_SERVER STORAGE_ACCOUNT APP_SERVICE FUNCTION_APP KEY_VAULT
    
    print_success "Resource names retrieved"
    
    cd ..
}

# Setup SQL Database
setup_database() {
    print_header "Setting Up SQL Database"
    
    # Set SQL admin password
    read -sp "Enter SQL admin password (min 12 chars, mix of upper/lower/numbers/symbols): " SQL_PASSWORD
    echo
    
    print_info "Storing password in Key Vault..."
    az keyvault secret set \
        --vault-name "$KEY_VAULT" \
        --name "sql-admin-password" \
        --value "$SQL_PASSWORD"
    
    export SQL_PASSWORD
    
    # Run schema
    print_info "Creating database schema..."
    print_warning "Make sure sqlcmd is installed or use Azure Data Studio manually"
    
    read -p "Deploy schema now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        sqlcmd -S "${SQL_SERVER}.database.windows.net" \
            -d road-detection-db \
            -U sqladmin \
            -P "$SQL_PASSWORD" \
            -i backend-api/database/schema.sql
        print_success "Database schema created"
    else
        print_warning "Skipped. Run manually: sqlcmd -S ${SQL_SERVER}.database.windows.net -d road-detection-db -U sqladmin -i backend-api/database/schema.sql"
    fi
}

# Deploy Backend API
deploy_backend_api() {
    print_header "Deploying Backend API"
    
    cd backend-api
    
    # Get Azure AD info
    print_info "Enter Azure AD application details (from Azure Portal):"
    read -p "Azure AD Tenant ID: " TENANT_ID
    read -p "Azure AD Client ID: " CLIENT_ID
    read -p "Ticketing System API Key (optional): " SCF_API_KEY
    
    # Configure app settings
    print_info "Configuring App Service settings..."
    az webapp config appsettings set \
        --name "$APP_SERVICE" \
        --resource-group "$RESOURCE_GROUP" \
        --settings \
            DATABASE_URL="mssql+pyodbc://sqladmin:${SQL_PASSWORD}@${SQL_SERVER}.database.windows.net/road-detection-db?driver=ODBC+Driver+18+for+SQL+Server" \
            AZURE_STORAGE_ACCOUNT_NAME="$STORAGE_ACCOUNT" \
            AZURE_AD_TENANT_ID="$TENANT_ID" \
            AZURE_AD_CLIENT_ID="$CLIENT_ID" \
            TICKETING_API_KEY="$SCF_API_KEY"
    
    # Deploy code
    print_info "Deploying API code..."
    zip -r ../api-deploy.zip . -x "*.pyc" -x "__pycache__/*" -x "venv/*" -x ".env"
    
    az webapp deployment source config-zip \
        --name "$APP_SERVICE" \
        --resource-group "$RESOURCE_GROUP" \
        --src ../api-deploy.zip
    
    rm ../api-deploy.zip
    
    API_URL="https://${APP_SERVICE}.azurewebsites.net"
    print_success "Backend API deployed: $API_URL/api/docs"
    
    export API_URL TENANT_ID CLIENT_ID
    
    cd ..
}

# Deploy Azure Functions
deploy_functions() {
    print_header "Deploying Azure Functions"
    
    if ! command -v func &> /dev/null; then
        print_warning "Azure Functions Core Tools not found. Skipping..."
        return
    fi
    
    cd backend-functions
    
    # Get Event Hub connection string
    EVENT_HUB_CONN=$(az eventhub namespace authorization-rule keys list \
        --resource-group "$RESOURCE_GROUP" \
        --namespace-name "${RESOURCE_GROUP}-eventhub" \
        --name RootManageSharedAccessKey \
        --query primaryConnectionString -o tsv)
    
    # Configure function app settings
    print_info "Configuring Function App settings..."
    az functionapp config appsettings set \
        --name "$FUNCTION_APP" \
        --resource-group "$RESOURCE_GROUP" \
        --settings \
            SqlConnectionString="Driver={ODBC Driver 18 for SQL Server};Server=${SQL_SERVER}.database.windows.net;Database=road-detection-db;Uid=sqladmin;Pwd=${SQL_PASSWORD};Encrypt=yes" \
            StorageAccountName="$STORAGE_ACCOUNT" \
            EventHubConnectionString="$EVENT_HUB_CONN"
    
    # Deploy functions
    print_info "Publishing functions..."
    func azure functionapp publish "$FUNCTION_APP" --python
    
    print_success "Azure Functions deployed"
    
    cd ..
}

# Deploy Frontend
deploy_frontend() {
    print_header "Deploying Frontend Dashboard"
    
    cd frontend
    
    # Install dependencies
    print_info "Installing npm dependencies..."
    npm install
    
    # Create production env file
    cat > .env.production << EOF
VITE_API_URL=${API_URL}/api
VITE_AZURE_AD_CLIENT_ID=${CLIENT_ID}
VITE_AZURE_AD_TENANT_ID=${TENANT_ID}
VITE_AZURE_AD_REDIRECT_URI=${API_URL}
EOF
    
    # Build
    print_info "Building frontend..."
    npm run build
    
    # Deploy to Static Web App
    print_info "Deploying to Azure Static Web Apps..."
    
    # Create static web app if needed
    SWA_NAME="${RESOURCE_GROUP}-dashboard"
    if ! az staticwebapp show --name "$SWA_NAME" --resource-group "$RESOURCE_GROUP" &> /dev/null; then
        az staticwebapp create \
            --name "$SWA_NAME" \
            --resource-group "$RESOURCE_GROUP" \
            --source ./dist \
            --location "$LOCATION" \
            --branch main \
            --app-location "/" \
            --output-location "dist"
    fi
    
    DASHBOARD_URL=$(az staticwebapp show --name "$SWA_NAME" --resource-group "$RESOURCE_GROUP" --query defaultHostname -o tsv)
    
    print_success "Frontend deployed: https://$DASHBOARD_URL"
    
    print_warning "\nIMPORTANT: Update Azure AD redirect URI to: https://$DASHBOARD_URL"
    
    cd ..
}

# Create IoT device
create_iot_device() {
    print_header "Creating IoT Device"
    
    read -p "Enter device ID [truck-001]: " DEVICE_ID
    DEVICE_ID=${DEVICE_ID:-truck-001}
    
    print_info "Creating device: $DEVICE_ID"
    az iot hub device-identity create \
        --hub-name "$IOT_HUB_NAME" \
        --device-id "$DEVICE_ID"
    
    # Get connection string
    DEVICE_CONN=$(az iot hub device-identity connection-string show \
        --hub-name "$IOT_HUB_NAME" \
        --device-id "$DEVICE_ID" \
        --query connectionString -o tsv)
    
    # Save to edge device .env
    cat > edge-device/.env << EOF
# IoT Hub Connection
IOT_HUB_CONNECTION_STRING=${DEVICE_CONN}

# Detection Settings
MODEL_PATH=yolov8n.pt
CONFIDENCE_THRESHOLD=0.65
CATEGORIES=pothole,debris,flooding,sign_damage,pavement_crack,dumping

# Camera Settings
CAMERA_INDEX=0
FRAME_WIDTH=1280
FRAME_HEIGHT=720
FPS=10

# GPS Settings (optional)
GPS_ENABLED=false

# Privacy Settings
REDACT_FACES=true
REDACT_PLATES=true
EOF
    
    print_success "Device created: $DEVICE_ID"
    print_success "Configuration saved to: edge-device/.env"
}

# Summary
print_summary() {
    print_header "Deployment Complete! 🎉"
    
    echo -e "${GREEN}All components deployed successfully!${NC}\n"
    
    echo "📝 Resource Summary:"
    echo "  • Resource Group: $RESOURCE_GROUP"
    echo "  • IoT Hub: $IOT_HUB_NAME"
    echo "  • SQL Server: $SQL_SERVER"
    echo "  • Storage Account: $STORAGE_ACCOUNT"
    echo "  • Backend API: $API_URL/api/docs"
    echo "  • Dashboard: https://$DASHBOARD_URL"
    echo ""
    
    echo "🚀 Next Steps:"
    echo "  1. Visit dashboard: https://$DASHBOARD_URL"
    echo "  2. Sign in with Microsoft account"
    echo "  3. Test edge device: cd edge-device && python main.py"
    echo ""
    
    echo "📋 Important Files:"
    echo "  • Edge device config: edge-device/.env"
    echo "  • SQL password stored in: Azure Key Vault ($KEY_VAULT)"
    echo ""
    
    print_warning "Don't forget to:"
    echo "  • Update Azure AD redirect URI to: https://$DASHBOARD_URL"
    echo "  • Add yourself as Admin in Azure AD Enterprise App"
    echo "  • Create admin user in SQL database"
}

# Main execution
main() {
    clear
    print_header "Road Detection System - Automated Deployment"
    
    echo "This script will:"
    echo "  ✓ Check prerequisites"
    echo "  ✓ Login to Azure"
    echo "  ✓ Deploy infrastructure"
    echo "  ✓ Setup database"
    echo "  ✓ Deploy backend API"
    echo "  ✓ Deploy Azure Functions"
    echo "  ✓ Deploy frontend dashboard"
    echo "  ✓ Create IoT device"
    echo ""
    
    read -p "Continue? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 0
    fi
    
    check_prerequisites
    azure_login
    setup_resource_group
    deploy_infrastructure
    setup_database
    deploy_backend_api
    deploy_functions
    deploy_frontend
    create_iot_device
    print_summary
}

# Run main
main
