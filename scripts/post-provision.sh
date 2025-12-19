#!/bin/bash
# Post-provision script for Azure Developer CLI

set -e

echo "Setting up database schema..."
# Get SQL server details from azd environment
SQL_SERVER=$(azd env get-values | grep AZURE_SQL_SERVER | cut -d'=' -f2)
SQL_DATABASE=$(azd env get-values | grep AZURE_SQL_DATABASE | cut -d'=' -f2)

if [ -n "$SQL_SERVER" ]; then
    echo "Database server: $SQL_SERVER"
    echo "Please run the database schema manually:"
    echo "  sqlcmd -S ${SQL_SERVER}.database.windows.net -d $SQL_DATABASE -U sqladmin -i backend-api/database/schema.sql"
fi

echo "Creating IoT device..."
IOT_HUB=$(azd env get-values | grep AZURE_IOT_HUB | cut -d'=' -f2)
if [ -n "$IOT_HUB" ]; then
    az iot hub device-identity create --hub-name "$IOT_HUB" --device-id "truck-001" || echo "Device may already exist"
    echo "Created device: truck-001"
fi

echo "Post-provision complete!"
echo ""
echo "Next steps:"
echo "1. Run database schema: backend-api/database/schema.sql"
echo "2. Configure Azure AD app registration"
echo "3. Update environment variables in .env files"
echo "4. Deploy edge device to vehicles"
