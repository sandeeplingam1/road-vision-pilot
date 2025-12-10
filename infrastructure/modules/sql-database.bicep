// Azure SQL Database module
param location string
param environment string
param projectName string
param tags object

@secure()
@description('SQL Server administrator login (will be stored in Key Vault)')
param administratorLogin string = 'sqladmin'

@secure()
@description('SQL Server administrator password (will be stored in Key Vault)')
param administratorLoginPassword string

var serverName = '${projectName}-${environment}-sql'
var databaseName = '${projectName}-db'

resource sqlServer 'Microsoft.Sql/servers@2023-05-01-preview' = {
  name: serverName
  location: location
  tags: tags
  properties: {
    administratorLogin: administratorLogin
    administratorLoginPassword: administratorLoginPassword
    version: '12.0'
    minimalTlsVersion: '1.2'
    publicNetworkAccess: 'Enabled' // TODO: Disable in prod with Private Link
  }
}

// Firewall rule to allow Azure services
resource allowAzureServices 'Microsoft.Sql/servers/firewallRules@2023-05-01-preview' = {
  parent: sqlServer
  name: 'AllowAzureServices'
  properties: {
    startIpAddress: '0.0.0.0'
    endIpAddress: '0.0.0.0'
  }
}

// SQL Database
resource database 'Microsoft.Sql/servers/databases@2023-05-01-preview' = {
  parent: sqlServer
  name: databaseName
  location: location
  tags: tags
  sku: {
    name: environment == 'prod' ? 'S1' : 'S0'
    tier: 'Standard'
  }
  properties: {
    collation: 'SQL_Latin1_General_CP1_CI_AS'
    maxSizeBytes: 268435456000 // 250 GB
    catalogCollation: 'SQL_Latin1_General_CP1_CI_AS'
    zoneRedundant: environment == 'prod' ? true : false
    requestedBackupStorageRedundancy: environment == 'prod' ? 'Geo' : 'Local'
  }
}

// Automatic tuning
resource autoTuning 'Microsoft.Sql/servers/databases/automaticTuning@2023-05-01-preview' = {
  parent: database
  name: 'current'
  properties: {
    desiredState: 'Auto'
    options: {
      createIndex: {
        desiredState: 'On'
      }
      dropIndex: {
        desiredState: 'On'
      }
      forceLastGoodPlan: {
        desiredState: 'On'
      }
    }
  }
}

// Transparent data encryption
resource encryption 'Microsoft.Sql/servers/databases/transparentDataEncryption@2023-05-01-preview' = {
  parent: database
  name: 'current'
  properties: {
    state: 'Enabled'
  }
}

// Auditing
resource auditing 'Microsoft.Sql/servers/databases/auditingSettings@2023-05-01-preview' = {
  parent: database
  name: 'default'
  properties: {
    state: 'Enabled'
    retentionDays: 90
    auditActionsAndGroups: [
      'SUCCESSFUL_DATABASE_AUTHENTICATION_GROUP'
      'FAILED_DATABASE_AUTHENTICATION_GROUP'
      'BATCH_COMPLETED_GROUP'
    ]
    isAzureMonitorTargetEnabled: true
  }
}

output serverName string = sqlServer.name
output serverId string = sqlServer.id
output databaseName string = database.name
output databaseId string = database.id
output fullyQualifiedDomainName string = sqlServer.properties.fullyQualifiedDomainName
