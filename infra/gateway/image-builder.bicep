targetScope = 'resourceGroup'

@description('Existing user-assigned identity authorized to publish to the gallery.')
param builderIdentityId string
@description('Existing Azure Compute Gallery image definition resource ID.')
param galleryImageId string
@description('Exact output image version in major.minor.patch format.')
@minLength(5)
param imageVersion string
@description('Exact Ubuntu 24.04 Gen2 marketplace image version.')
@minLength(10)
param baseImageVersion string
@description('Source commit associated with the embedded gateway files.')
@minLength(40)
@maxLength(40)
param sourceRevision string
@description('Exact Ubuntu package versions; update intentionally for security fixes.')
@minLength(1)
param asteriskVersion string
@minLength(1)
param coturnVersion string
@minLength(1)
param certbotVersion string
@minLength(1)
param opensslVersion string
@description('VM size used only while building; choose one available in the region.')
param builderVmSize string = 'Standard_B2ms'
param location string = resourceGroup().location

resource imageTemplate 'Microsoft.VirtualMachineImages/imageTemplates@2022-07-01' = {
  name: 'aib-phonebuddy-${take(sourceRevision, 12)}-${replace(imageVersion, '.', '-')}'
  location: location
  tags: { sourceRevision: sourceRevision }
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${builderIdentityId}': {}
    }
  }
  properties: {
    buildTimeoutInMinutes: 120
    vmProfile: { vmSize: builderVmSize }
    source: {
      type: 'PlatformImage'
      publisher: 'Canonical'
      offer: 'ubuntu-24_04-lts'
      sku: 'server'
      version: baseImageVersion
    }
    customize: [
      {
        type: 'Shell'
        name: 'InstallPinnedPackages'
        inline: [
          'install -d -m 0755 /opt/phonebuddy/source/asterisk /opt/phonebuddy/source/coturn'
          'echo ${base64(loadTextContent('./build-image.sh'))} | base64 -d > /tmp/phonebuddy-build-image.sh'
          'echo ${base64(loadTextContent('./deploy-certificate.sh'))} | base64 -d > /opt/phonebuddy/source/deploy-certificate.sh'
          'echo ${base64(loadTextContent('./bootstrap.py'))} | base64 -d > /opt/phonebuddy/source/bootstrap.py'
          'echo ${base64(loadTextContent('../../scripts/gateway_drain.py'))} | base64 -d > /opt/phonebuddy/source/gateway_drain.py'
          'echo ${base64(loadTextContent('./phonebuddy-bootstrap.service'))} | base64 -d > /opt/phonebuddy/source/phonebuddy-bootstrap.service'
          'echo ${base64(loadTextContent('./asterisk-phonebuddy.conf'))} | base64 -d > /opt/phonebuddy/source/asterisk-phonebuddy.conf'
          'echo ${base64(loadTextContent('./coturn-phonebuddy.conf'))} | base64 -d > /opt/phonebuddy/source/coturn-phonebuddy.conf'
          'echo ${base64(loadTextContent('./render_config.py'))} | base64 -d > /opt/phonebuddy/source/render_config.py'
          'echo ${base64(loadTextContent('./asterisk/http.conf.template'))} | base64 -d > /opt/phonebuddy/source/asterisk/http.conf.template'
          'echo ${base64(loadTextContent('./asterisk/pjsip.conf.template'))} | base64 -d > /opt/phonebuddy/source/asterisk/pjsip.conf.template'
          'echo ${base64(loadTextContent('./asterisk/extensions.conf'))} | base64 -d > /opt/phonebuddy/source/asterisk/extensions.conf'
          'echo ${base64(loadTextContent('./asterisk/modules.conf'))} | base64 -d > /opt/phonebuddy/source/asterisk/modules.conf'
          'echo ${base64(loadTextContent('./asterisk/rtp.conf'))} | base64 -d > /opt/phonebuddy/source/asterisk/rtp.conf'
          'echo ${base64(loadTextContent('./coturn/turnserver.conf.template'))} | base64 -d > /opt/phonebuddy/source/coturn/turnserver.conf.template'
          'export ASTERISK_VERSION=$(echo ${base64(asteriskVersion)} | base64 -d) COTURN_VERSION=$(echo ${base64(coturnVersion)} | base64 -d) CERTBOT_VERSION=$(echo ${base64(certbotVersion)} | base64 -d) OPENSSL_VERSION=$(echo ${base64(opensslVersion)} | base64 -d); bash /tmp/phonebuddy-build-image.sh'
          'rm -f /tmp/phonebuddy-build-image.sh'
        ]
      }
    ]
    distribute: [
      {
        type: 'SharedImage'
        galleryImageId: '${galleryImageId}/versions/${imageVersion}'
        replicationRegions: [location]
        runOutputName: 'phonebuddyGateway'
        artifactTags: { sourceRevision: sourceRevision }
      }
    ]
  }
}
