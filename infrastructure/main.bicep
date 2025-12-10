// Main infrastructure template for Midland Smart Road Detection System
targetScope = 'subscription'

@description('Environment name (dev, staging, prod)')
@allowed([
  'dev'
  'staging'
  'prod'
])
param environment string

@description('Primary Azure region')
param location string = 'eastus'

@description('Project name for resource naming')
param projectName string = 'roaddetect'

@description('Tags to apply to all resources')
param tags object = {
  Project: 'Smart Road Detection'
  Environment: environment
  ManagedBy: 'Bicep'
}

// Resource group
resource resourceGroup 'Microsoft.Resources/resourceGroups@2021-04-01' = {
  name: '${projectName}-${environment}-rg'
  location: location
  tags: tags
}

// Module: IoT Hub
module iotHub 'modules/iot-hub.bicep' = {
  scope: resourceGroup
  name: 'iotHubDeployment'
  params: {
    location: location
    environment: environment
    projectName: projectName
    tags: tags
  }
}

// Module: Event Hub
module eventHub 'modules/event-hub.bicep' = {
  scope: resourceGroup
  name: 'eventHubDeployment'
  params: {
    location: location
    environment: environment
    projectName: projectName
    tags: tags
  }
}

// Module: Storage Account
module storage 'modules/storage.bicep' = {
  scope: resourceGroup
  name: 'storageDeployment'
  params: {
    location: location
    environment: environment
    projectName: projectName
    tags: tags
  }
}

// Module: SQL Database
module sqlDatabase 'modules/sql-database.bicep' = {
  scope: resourceGroup
  name: 'sqlDatabaseDeployment'
  params: {
    location: location
    environment: environment
    projectName: projectName
    tags: tags
  }
}

// Module: Azure Functions
module functions 'modules/functions.bicep' = {
  scope: resourceGroup
  name: 'functionsDeployment'
  params: {
    location: location
    environment: environment
    projectName: projectName
    tags: tags
    storageAccountName: storage.outputs.storageAccountName
    eventHubNamespace: eventHub.outputs.namespaceName
    applicationInsightsKey: monitoring.outputs.instrumentationKey
  }
}

// Module: App Service (API)
module appService 'modules/app-service.bicep' = {
  scope: resourceGroup
  name: 'appServiceDeployment'
  params: {
    location: location
    environment: environment
    projectName: projectName
    tags: tags
    applicationInsightsKey: monitoring.outputs.instrumentationKey
  }
}

// Module: Key Vault
module keyVault 'modules/key-vault.bicep' = {
  scope: resourceGroup
  name: 'keyVaultDeployment'
  params: {
    location: location
    environment: environment
    projectName: projectName
    tags: tags
  }
}

// Module: Monitoring (Application Insights + Log Analytics)
module monitoring 'modules/monitoring.bicep' = {
  scope: resourceGroup
  name: 'monitoringDeployment'
  params: {
    location: location
    environment: environment
    projectName: projectName
    tags: tags
  }
}

// Module: Container Registry (for edge device images)
module containerRegistry 'modules/container-registry.bicep' = {
  scope: resourceGroup
  name: 'containerRegistryDeployment'
  params: {
    location: location
    environment: environment
    projectName: projectName
    tags: tags
  }
}

// Outputs
output resourceGroupName string = resourceGroup.name
output iotHubName string = iotHub.outputs.iotHubName
output eventHubNamespace string = eventHub.outputs.namespaceName
output storageAccountName string = storage.outputs.storageAccountName
output sqlServerName string = sqlDatabase.outputs.serverName
output sqlDatabaseName string = sqlDatabase.outputs.databaseName
output functionAppName string = functions.outputs.functionAppName
output appServiceName string = appService.outputs.appServiceName
output keyVaultName string = keyVault.outputs.keyVaultName
output applicationInsightsName string = monitoring.outputs.applicationInsightsName
output containerRegistryName string = containerRegistry.outputs.registryName
