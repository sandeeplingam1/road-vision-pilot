// Event Hub module for message queuing
param location string
param environment string
param projectName string
param tags object

var namespaceName = '${projectName}-${environment}-eventhub'
var eventHubName = 'detections'

resource eventHubNamespace 'Microsoft.EventHub/namespaces@2023-01-01-preview' = {
  name: namespaceName
  location: location
  tags: tags
  sku: {
    name: 'Standard'
    tier: 'Standard'
    capacity: 1
  }
  properties: {
    zoneRedundant: environment == 'prod' ? true : false
    isAutoInflateEnabled: true
    maximumThroughputUnits: 5
    minimumTlsVersion: '1.2'
  }
}

resource eventHub 'Microsoft.EventHub/namespaces/eventhubs@2023-01-01-preview' = {
  parent: eventHubNamespace
  name: eventHubName
  properties: {
    messageRetentionInDays: 3
    partitionCount: 4
  }
}

// Consumer group for Azure Functions
resource consumerGroup 'Microsoft.EventHub/namespaces/eventhubs/consumergroups@2023-01-01-preview' = {
  parent: eventHub
  name: 'functions-processor'
}

// Authorization rule for sending
resource sendAuthRule 'Microsoft.EventHub/namespaces/eventhubs/authorizationRules@2023-01-01-preview' = {
  parent: eventHub
  name: 'SendRule'
  properties: {
    rights: [
      'Send'
    ]
  }
}

// Authorization rule for listening
resource listenAuthRule 'Microsoft.EventHub/namespaces/eventhubs/authorizationRules@2023-01-01-preview' = {
  parent: eventHub
  name: 'ListenRule'
  properties: {
    rights: [
      'Listen'
    ]
  }
}

output namespaceName string = eventHubNamespace.name
output namespaceId string = eventHubNamespace.id
output eventHubName string = eventHub.name
output sendConnectionString string = sendAuthRule.listKeys().primaryConnectionString
output listenConnectionString string = listenAuthRule.listKeys().primaryConnectionString
