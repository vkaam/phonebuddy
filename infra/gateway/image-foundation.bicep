targetScope = 'resourceGroup'

@description('Unique Compute Gallery name for the gateway image.')
param galleryName string
param location string = resourceGroup().location

resource gallery 'Microsoft.Compute/galleries@2023-07-03' = {
  name: galleryName
  location: location
  properties: { description: 'PhoneBuddy gateway images' }
}

resource image 'Microsoft.Compute/galleries/images@2023-07-03' = {
  parent: gallery
  name: 'phonebuddy-gateway'
  location: location
  properties: {
    osType: 'Linux'
    osState: 'Generalized'
    hyperVGeneration: 'V2'
    identifier: {
      publisher: 'PhoneBuddy'
      offer: 'gateway'
      sku: 'ubuntu-24-04'
    }
    features: [{ name: 'SecurityType', value: 'TrustedLaunchSupported' }]
  }
}

resource builderIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: 'id-pb-dev-gateway-image-builder'
  location: location
}

resource imageWriterRole 'Microsoft.Authorization/roleDefinitions@2022-04-01' = {
  name: guid(resourceGroup().id, 'phonebuddy-gateway-image-writer')
  properties: {
    roleName: 'PhoneBuddy gateway image writer ${uniqueString(resourceGroup().id)}'
    description: 'Publish gateway image versions from Azure VM Image Builder.'
    type: 'CustomRole'
    assignableScopes: [resourceGroup().id]
    permissions: [{
      actions: [
        'Microsoft.Compute/images/read'
        'Microsoft.Compute/images/write'
        'Microsoft.Compute/images/delete'
        'Microsoft.Compute/galleries/read'
        'Microsoft.Compute/galleries/images/read'
        'Microsoft.Compute/galleries/images/versions/read'
        'Microsoft.Compute/galleries/images/versions/write'
      ]
      notActions: []
      dataActions: []
      notDataActions: []
    }]
  }
}

resource builderAssignment 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(resourceGroup().id, builderIdentity.id, imageWriterRole.id)
  properties: {
    principalId: builderIdentity.properties.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: imageWriterRole.id
  }
}

output galleryImageId string = image.id
output builderIdentityId string = builderIdentity.id
