// IoT Hub module
param location string
param environment string
param projectName string
param tags object

@description('IoT Hub SKU')
param skuName string = environment == 'prod' ? 'S1' : 'S1'

@description('IoT Hub capacity units')
param capacity int = environment == 'prod' ? 2 : 1

var iotHubName = '${projectName}-${environment}-iothub'

resource iotHub 'Microsoft.Devices/IotHubs@2023-06-30' = {
  name: iotHubName
  location: location
  tags: tags
  sku: {
    name: skuName
    capacity: capacity
  }
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    eventHubEndpoints: {
      events: {
        retentionTimeInDays: 1
        partitionCount: 4
      }
    }
    routing: {
      endpoints: {
        serviceBusQueues: []
        serviceBusTopics: []
        eventHubs: []
        storageContainers: []
      }
      routes: []
      fallbackRoute: {
        name: '$fallback'
        source: 'DeviceMessages'
        condition: 'true'
        endpointNames: [
          'events'
        ]
        isEnabled: true
      }
    }
    messagingEndpoints: {
      fileNotifications: {
        lockDurationAsIso8601: 'PT1M'
        ttlAsIso8601: 'PT1H'
        maxDeliveryCount: 10
      }
    }
    enableFileUploadNotifications: false
    cloudToDevice: {
      maxDeliveryCount: 10
      defaultTtlAsIso8601: 'PT1H'
      feedback: {
        lockDurationAsIso8601: 'PT1M'
        ttlAsIso8601: 'PT1H'
        maxDeliveryCount: 10
      }
    }
    features: 'None'
  }
}

// IoT Hub consumer group for Functions
resource consumerGroup 'Microsoft.Devices/IotHubs/eventHubEndpoints/ConsumerGroups@2023-06-30' = {
  parent: iotHub::eventsEndpoint
  name: 'functions-processor'
}

resource eventsEndpoint 'Microsoft.Devices/IotHubs/eventHubEndpoints@2023-06-30' existing = {
  parent: iotHub
  name: 'events'
}

output iotHubName string = iotHub.name
output iotHubId string = iotHub.id
output eventHubCompatibleEndpoint string = iotHub.properties.eventHubEndpoints.events.endpoint
output eventHubCompatibleName string = iotHub.properties.eventHubEndpoints.events.path
