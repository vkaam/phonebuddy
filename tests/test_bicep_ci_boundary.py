"""Protect the Azure credential boundary in the Bicep validation workflows."""
from pathlib import Path
import re
import unittest

from scripts.check_bicep import validate_static_site_location, validate_what_if


class BicepWhatIfValidationTests(unittest.TestCase):
    def test_existing_france_data_foundations_are_known_hosting_preview_ignores(self):
        prefix = ('/subscriptions/43c19721-4a1d-49ed-954b-5e8a29b346b1/'
                  'resourceGroups/rg-pb-dev-francecentral-foundation/providers/')
        allowed = [
            'Microsoft.CognitiveServices/accounts/cs-pb-dev-3dg66adbcqbhw-foundry',
            'Microsoft.CognitiveServices/accounts/cs-pb-dev-3dg66adbcqbhw-foundry/projects/phonebuddy-dev',
            'Microsoft.ManagedIdentity/userAssignedIdentities/id-pb-dev-data',
            'Microsoft.Sql/servers/sql-pb-dev-3dg66adbcqbhw/databases/phonebuddy',
            'Microsoft.Storage/storageAccounts/pbdev3dg66adbcqbhw',
        ]
        result = {'status': 'Succeeded', 'changes': [
            {'changeType': 'Ignore', 'resourceId': prefix + resource}
            for resource in allowed
        ]}
        self.assertEqual(validate_what_if(result), result['changes'])
        scope = prefix.removesuffix('/providers/')
        self.assertEqual(validate_what_if(result, scope), result['changes'])
        for other_scope in (
                prefix.replace('rg-pb-dev-', 'rg-pb-test-'),
                prefix.replace('43c19721-4a1d-49ed-954b-5e8a29b346b1',
                               '00000000-0000-0000-0000-000000000000')):
            outside = {'status': 'Succeeded', 'changes': [{
                'changeType': 'Ignore',
                'resourceId': other_scope +
                'Microsoft.ManagedIdentity/userAssignedIdentities/id-pb-test-data',
            }]}
            with self.assertRaisesRegex(ValueError, 'outside the reviewed'):
                validate_what_if(outside, scope)
        result['changes'].append({'changeType': 'Ignore', 'resourceId':
                                  prefix + 'Microsoft.Storage/storageAccounts/unreviewed'})
        with self.assertRaisesRegex(ValueError, 'Unexpected ignored resource'):
            validate_what_if(result)

    def test_pilot_media_and_gateway_image_resources_are_known_ignores(self):
        prefix = ('/subscriptions/43c19721-4a1d-49ed-954b-5e8a29b346b1/'
                  'resourceGroups/rg-pb-dev-francecentral-foundation/providers/')
        allowed = [
            'Microsoft.Compute/disks/vm-pb-dev-media-os',
            'Microsoft.Compute/galleries/pbdevgatewayync4gkw5lgvn6',
            'Microsoft.Compute/galleries/pbdevgatewayync4gkw5lgvn6/images/phonebuddy-gateway',
            'Microsoft.Compute/galleries/pbdevgatewayync4gkw5lgvn6/images/phonebuddy-gateway/versions/1.0.1',
            'Microsoft.Compute/virtualMachines/vm-pb-dev-media',
            'Microsoft.ManagedIdentity/userAssignedIdentities/id-pb-dev-gateway-image-builder',
            'Microsoft.Network/bastionHosts/bas-pb-dev-media',
            'Microsoft.Network/networkInterfaces/vm-pb-dev-media-nic',
            'Microsoft.Network/networkSecurityGroups/nsg-pb-dev-media',
            'Microsoft.Network/publicIPAddresses/pip-pb-dev-bastion',
            'Microsoft.Network/publicIPAddresses/pip-pb-dev-media',
            'Microsoft.Network/publicIPAddresses/pip-pb-dev-media-be',
            'Microsoft.Network/virtualNetworks/vnet-pb-dev-media',
            'Microsoft.VirtualMachineImages/imageTemplates/aib-phonebuddy-552a73e87aac-1-0-1',
            'Microsoft.VirtualMachineImages/imageTemplates/aib-phonebuddy-gateway',
        ]
        result = {'status': 'Succeeded', 'changes': [
            {'changeType': 'Ignore', 'resourceId': prefix + resource} for resource in allowed]}
        self.assertEqual(validate_what_if(result), result['changes'])
        scope = prefix.removesuffix('/providers/')
        self.assertEqual(validate_what_if(result, scope), result['changes'])
        rejected = [
            prefix + 'Microsoft.Compute/virtualMachines/vm-pb-dev-other',
            prefix + 'Microsoft.Compute/virtualMachines/vm-pb-test-media',
            prefix + 'Microsoft.Compute/galleries/pbdevgatewayync4gkw5lgvn6/images/other',
            prefix + 'Microsoft.Compute/galleries/pbdevgatewayync4gkw5lgvn6/images/phonebuddy-gateway/versions/x',
            prefix + 'Microsoft.Network/publicIPAddresses/pip-pb-dev-other',
            prefix + 'Microsoft.Network/networkSecurityGroups/nsg-pb-dev-media/securityRules/x',
            prefix + 'Microsoft.ManagedIdentity/userAssignedIdentities/id-pb-dev-other',
            prefix + 'Microsoft.VirtualMachineImages/imageTemplates/unreviewed',
            prefix.replace('rg-pb-dev-francecentral', 'rg-pb-dev-westeurope')
            + 'Microsoft.Compute/virtualMachines/vm-pb-dev-media',
        ]
        for resource_id in rejected:
            with self.subTest(resource_id=resource_id):
                with self.assertRaisesRegex(ValueError, 'Unexpected ignored resource'):
                    validate_what_if({'status': 'Succeeded', 'changes': [
                        {'changeType': 'Ignore', 'resourceId': resource_id}]})

    def test_smart_detection_and_known_conditional_workload_resources_may_be_ignored(self):
        safe_result = {
            'status': 'Succeeded',
            'changes': [{
                'changeType': 'Ignore',
                'resourceId': ('/subscriptions/sub/resourceGroups/rg/providers/'
                               'Microsoft.Insights/actionGroups/Application Insights Smart Detection'),
            }, {
                'changeType': 'Ignore',
                'resourceId': ('/subscriptions/3787e2b4-802f-4b28-8793-1a32cc410b45/'
                               'resourceGroups/rg-pb-dev-westeurope-foundation/providers/'
                               'Microsoft.App/containerApps/ca-pb-dev-release-test'),
            }],
        }
        self.assertEqual(validate_what_if(safe_result), safe_result['changes'])

        unsafe_result = {
            'status': 'Succeeded',
            'changes': [{
                'changeType': 'Ignore',
                'resourceId': ('/subscriptions/sub/resourceGroups/rg/providers/'
                               'Microsoft.Insights/actionGroups/unreviewed-resource'),
            }],
        }
        with self.assertRaisesRegex(ValueError, 'Unexpected ignored resource'):
            validate_what_if(unsafe_result)


class BicepCiBoundaryTests(unittest.TestCase):
    def test_manual_recovery_uses_the_trusted_azure_login_commit(self):
        workflow_dir = Path(__file__).resolve().parents[1] / '.github/workflows'
        pins = {}
        for name in ('azure-deploy.yml', 'azure-recover.yml'):
            text = (workflow_dir / name).read_text()
            matches = re.findall(
                r'^\s*-\s*uses:\s*azure/login@([0-9a-f]{40})(?:\s+#.*)?$',
                text, re.MULTILINE,
            )
            self.assertEqual(len(matches), 1, f'{name} must pin one full Azure Login commit')
            pins[name] = matches[0]
        self.assertEqual(pins['azure-recover.yml'], pins['azure-deploy.yml'])

    def test_release_state_storage_pins_azure_defaults_that_what_if_would_delete(self):
        # Issue #136: omitted Storage defaults appear as What-If deletions and block releases.
        source = (Path(__file__).resolve().parents[1] / 'infra/hosting.bicep').read_text()
        template = '\n'.join(line.split('//', 1)[0] for line in source.splitlines())
        blob = template.split("resource releaseStateBlobService ", 1)[1].split('\n}\n', 1)[0]
        container = template.split("resource releaseStateContainer ", 1)[1].split('\n}\n', 1)[0]
        self.assertRegex(blob, r'deleteRetentionPolicy: \{[^}]*allowPermanentDelete: false')
        self.assertIn("defaultEncryptionScope: '$account-encryption-key'", container)
        self.assertIn('denyEncryptionScopeOverride: false', container)

    def test_storage_property_deletion_still_blocks_the_release(self):
        storage = ('/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg/providers/'
                   'Microsoft.Storage/storageAccounts/pbdevrel/blobServices/default')
        result = {'status': 'Succeeded', 'changes': [{
            'resourceId': storage, 'changeType': 'Modify',
            'delta': [{'path': 'properties.deleteRetentionPolicy.allowPermanentDelete',
                       'propertyChangeType': 'Delete', 'before': False}]}]}
        with self.assertRaisesRegex(ValueError, 'destructive'):
            validate_what_if(result)

    def test_static_site_location_rejects_wrong_default_or_resource_binding(self):
        parameters = {'staticSiteLocation': {'defaultValue': "[parameters('location')]"}}
        site = {'location': "[parameters('staticSiteLocation')]"}
        validate_static_site_location(parameters, site)
        for bad_parameters, bad_site in (
            ({'staticSiteLocation': {'defaultValue': 'westeurope'}}, site),
            (parameters, {'location': "[parameters('location')]"}),
            ({}, site),
        ):
            with self.subTest(parameters=bad_parameters, site=bad_site):
                with self.assertRaisesRegex(ValueError, 'Static Web App location'):
                    validate_static_site_location(bad_parameters, bad_site)

    def test_dev_static_site_location_is_identical_in_preview_and_apply(self):
        workflow = (Path(__file__).resolve().parents[1] / '.github/workflows/azure-deploy.yml').read_text()
        preview = workflow.split('      - name: Preview the exact Bicep release', 1)[1].split(
            '      - name: Apply the reviewed Bicep release', 1)[0]
        apply = workflow.split('      - name: Apply the reviewed Bicep release', 1)[1].split(
            '      - name: Verify the exact source image revision is active', 1)[0]
        for step in (preview, apply):
            self.assertIn('deployStaticSite=true staticSiteLocation=eastus2', step)
            self.assertIn('--resource-group "$RESOURCE_GROUP"', step)
        self.assertIn('RESOURCE_GROUP: rg-pb-dev-francecentral-foundation', workflow)
        self.assertIn('environment: dev', workflow)

    def test_existing_tag_lookup_requests_objects_before_filtering_by_name(self):
        workflow = (Path(__file__).resolve().parents[1] / '.github/workflows/azure-deploy.yml').read_text()
        lookup = workflow.split('existing_tag=$(az acr repository show-tags', 1)[1].split(')', 1)[0]
        self.assertIn('--detail', lookup)
        self.assertIn("[?name=='$RELEASE_SHA'].name | [0]", lookup)
        existing, absent = workflow.split('if [[ -n "$existing_tag"', 1)[1].split('          else', 1)
        self.assertIn('verify-existing-image', existing)
        self.assertNotIn('docker push', existing)
        self.assertIn('docker push', absent)

    def test_azure_identity_is_confined_to_trusted_main_workflows(self):
        root = Path(__file__).resolve().parents[1] / '.github/workflows'
        quality = (root / 'ci.yml').read_text()
        trusted = (root / 'azure-hosting-what-if.yml').read_text()
        deployment = (root / 'azure-deploy.yml').read_text()
        manual_recovery = (root / 'azure-recover.yml').read_text()
        self.assertNotIn('id-token: write', quality)
        self.assertNotIn('azure/login@', quality)
        self.assertIn('workflow_dispatch:', trusted)
        self.assertNotIn('pull_request:', trusted)
        self.assertNotIn('pull_request_target:', trusted)
        self.assertIn("github.repository == 'vkaam/phonebuddy' && github.ref == 'refs/heads/main'", trusted)
        self.assertIn('environment: dev', trusted)
        self.assertIn('id-token: write', trusted)
        self.assertIn('persist-credentials: false', trusted)
        self.assertIn('--quality-evidence', trusted)
        self.assertIn('az deployment group what-if', trusted)
        self.assertIn('--validation-level ProviderNoRbac', trusted)
        self.assertIn('rg-pb-dev-francecentral-foundation', trusted)
        self.assertIn('deployStaticSite=false', trusted)
        self.assertIn('--expected-scope', trusted)
        self.assertNotIn('az deployment group create', trusted)
        self.assertIn("github.event_name == 'push' && github.ref == 'refs/heads/main'", quality)
        self.assertIn('needs: quality', quality)
        self.assertIn('docker buildx build', quality)
        self.assertIn('actions/upload-artifact@', quality)
        self.assertIn("cancel-in-progress: ${{ github.event_name == 'pull_request' }}", quality)
        self.assertIn('Image publication is not applicable outside main pushes', quality)
        self.assertIn("if: github.event_name == 'push' && github.ref == 'refs/heads/main'", quality)
        self.assertNotIn('pull_request:', deployment)
        self.assertIn('workflow_run:', deployment)
        self.assertIn('branches: [main]', deployment)
        self.assertIn("github.event.workflow_run.event == 'push'", deployment)
        self.assertIn("github.event.workflow_run.conclusion == 'success'", deployment)
        self.assertIn('github.event.workflow_run.head_sha', deployment)
        self.assertIn('scripts/deployment_policy.py verify-current-source', deployment)
        self.assertIn('actions/download-artifact@', deployment)
        self.assertIn('run-id: ${{ github.event.workflow_run.id }}', deployment)
        self.assertIn('environment: dev', deployment)
        self.assertIn('id-token: write', deployment)
        self.assertIn('cancel-in-progress: false', deployment)
        self.assertIn("contains(@, 'release-test')", deployment)
        self.assertLess(deployment.index('repository_exists='),
                        deployment.index('existing_tag='))
        self.assertIn('managePullRoleAssignment=false', deployment)
        self.assertIn('az deployment group create', deployment)
        self.assertIn('scripts/deployment_policy.py ensure-active-revision', deployment)
        self.assertIn('scripts/deployment_policy.py recovery-revision-action', deployment)
        self.assertNotIn('az containerapp revision activate', deployment)
        self.assertIn('revisionSuffix="$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"', deployment)
        self.assertIn('Verify the exact source image revision is active', deployment)
        self.assertIn('$GITHUB_WORKSPACE/scripts/deployment_policy.py" verify-manifest', deployment)
        self.assertIn('scripts/deployment_policy.py verify-existing-image', deployment)
        manifest_step = deployment.split('      - name: Create immutable release manifest', 1)[1].split(
            '      - name: Preview the exact Bicep release', 1)[0]
        self.assertIn('if [[ -n "$static_site_name" ]]; then\n'
                      '              python3 -B scripts/release_recovery.py blob-put', manifest_step)
        self.assertIn('--blob "$manifest_blob" --file artifacts/release-manifest.json', manifest_step)
        self.assertIn('scripts/deployment_policy.py recovery-required', deployment)
        isolation = deployment.split('      - name: Isolate the failed candidate', 1)[1].split(
            '      - name: Redeploy the immutable last-known-good', 1)[0]
        self.assertIn('scripts/deployment_policy.py recovery-revision-action', isolation)
        self.assertIn('az containerapp revision deactivate', isolation)
        self.assertIn('--release-version "$RELEASE_SHA" --image-digest "$IMAGE_DIGEST"', isolation)
        self.assertNotIn('az containerapp revision deactivate', deployment.split(
            '      - name: Isolate the failed candidate', 1)[0])
        self.assertNotIn('az containerapp revision activate', deployment)
        self.assertIn('workflow_dispatch:', manual_recovery)
        self.assertIn("github.repository == 'vkaam/phonebuddy' && github.ref == 'refs/heads/main'",
                      manual_recovery)
        self.assertIn('environment: dev', manual_recovery)
        self.assertIn('id-token: write', manual_recovery)
        self.assertIn('group: azure-dev-release', manual_recovery)
        self.assertIn('manual-decision', manual_recovery)
        self.assertIn('Storage Blob Data Contributor',
                      (root.parent.parent / 'docs/quality-and-delivery.md').read_text())
        self.assertIn("steps.recovery-decision.outputs.required == 'true'", deployment)
        self.assertIn('id: observe', deployment)
        self.assertIn('Failed candidate isolated because no automatic fallback was safe.', deployment)
        self.assertLess(deployment.index('Preview the exact Bicep release'),
                        deployment.index('Apply the reviewed Bicep release'))
        self.assertLess(deployment.index('Verify the exact source image revision is active'),
                        deployment.index('Observe the deployed version'))
        self.assertLess(deployment.index('Observe the deployed version'),
                        deployment.index('Record successful release annotation'))

    def test_health_gate_is_manual_main_only_and_runs_before_annotation(self):
        root = Path(__file__).resolve().parents[1] / '.github/workflows'
        workflow = (root / 'azure-health-gate.yml').read_text()
        self.assertIn('workflow_dispatch:', workflow)
        self.assertNotIn('pull_request:', workflow)
        self.assertNotIn('pull_request_target:', workflow)
        self.assertIn("github.repository == 'vkaam/phonebuddy' && github.ref == 'refs/heads/main'", workflow)
        self.assertIn('options: [dev]', workflow)
        self.assertIn('id-token: write', workflow)
        self.assertIn('persist-credentials: false', workflow)
        self.assertIn('scripts/health_gate.py', workflow)
        self.assertIn('rg-pb-${TARGET_ENVIRONMENT}-francecentral-foundation', workflow)
        self.assertIn('scripts/release_annotation.py', workflow)
        self.assertIn('--workspace-id', workflow)
        self.assertIn('--app-name', workflow)
        self.assertLess(workflow.index('Run bounded readiness'),
                        workflow.index('Record successful release annotation'))
        self.assertNotIn('az deployment', workflow)

    def test_hosting_pull_role_assignment_can_be_prebootstrapped(self):
        source = (Path(__file__).resolve().parents[1] / 'infra/hosting.bicep').read_text()
        self.assertIn('param managePullRoleAssignment bool = true', source)
        self.assertIn("if (managePullRoleAssignment)", source)
        self.assertIn('dependsOn: managePullRoleAssignment ? [pull] : []', source)
