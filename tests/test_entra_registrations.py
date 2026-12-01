"""Cover the dev Entra registration step: idempotency, fail-closed guards, no secrets."""

import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import entra_registrations as er  # noqa: E402

TENANT = '11111111-1111-4111-8111-111111111111'
OTHER_TENANT = '22222222-2222-4222-8222-222222222222'
ORIGIN = 'https://thankful-wave-01ad93d0f.3.azurestaticapps.net'
API_ID = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
SPA_ID = 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb'


class FakeGraph:
    """In-memory Graph: apps keyed by unique name, upsert semantics like the real API."""

    def __init__(self):
        self.apps = {}
        self.principals = set()
        self.calls = []

    def __call__(self, method, url, body=None, create_if_missing=False):
        self.calls.append((method, url, body))
        if "applications(uniqueName='" in url:
            name = url.split("uniqueName='")[1].split("'")[0]
            if method == 'PATCH':
                # Like Graph: a unique-name PATCH of a missing app 404s without the create header.
                if name not in self.apps and not create_if_missing:
                    raise er.RegistrationError('404 without Prefer: create-if-missing')
                app = self.apps.setdefault(name, {'id': f'obj-{name}', 'appId': {
                    er.API_UNIQUE_NAME: API_ID, er.SPA_UNIQUE_NAME: SPA_ID}[name]})
                app['body'] = body
                return {}
            return {'id': self.apps[name]['id'], 'appId': self.apps[name]['appId']}
        if method == 'PATCH' and '/applications/' in url:
            for app in self.apps.values():
                if url.endswith(app['id']):
                    app['body'] = body
            return {}
        if method == 'GET' and 'servicePrincipals' in url:
            app_id = url.split("appId eq '")[1].split("'")[0]
            return {'value': [{'id': 'sp'}] if app_id in self.principals else []}
        if method == 'POST' and url.endswith('/servicePrincipals'):
            self.principals.add(body['appId'])
            return {'id': 'sp'}
        raise AssertionError(f'unexpected call {method} {url}')


class GuardTests(unittest.TestCase):
    def test_accepts_dev_in_the_expected_tenant(self):
        self.assertEqual(er.validate_target('dev', TENANT, TENANT.upper(), ORIGIN), (TENANT, ORIGIN))

    def test_fails_closed_for_other_environments(self):
        for environment in ('test', 'prod', 'production', ''):
            with self.assertRaises(er.RegistrationError):
                er.validate_target(environment, TENANT, TENANT, ORIGIN)

    def test_fails_closed_for_another_tenant_or_missing_expectation(self):
        with self.assertRaises(er.RegistrationError):
            er.validate_target('dev', TENANT, OTHER_TENANT, ORIGIN)
        for expected in ('', 'not-a-guid', '00000000-0000-0000-0000-000000000000'):
            with self.assertRaises(er.RegistrationError):
                er.validate_target('dev', expected, expected, ORIGIN)

    def test_rejects_unsafe_web_origins(self):
        for origin in ('', 'http://x.azurestaticapps.net', ORIGIN + '/', ORIGIN + '/path',
                       'https://example.com', 'http://localhost:5173', '*'):
            with self.assertRaises(er.RegistrationError):
                er.validate_target('dev', TENANT, TENANT, origin)

    def test_main_does_not_call_graph_when_a_guard_fails(self):
        graph = FakeGraph()
        err = io.StringIO()
        with redirect_stderr(err):
            code = er.main(['--environment', 'prod', '--web-origin', ORIGIN, '--expected-tenant-id', TENANT],
                           rest=graph, tenant_reader=lambda: TENANT)
            wrong = er.main(['--environment', 'dev', '--web-origin', ORIGIN, '--expected-tenant-id', TENANT],
                            rest=graph, tenant_reader=lambda: OTHER_TENANT)
        self.assertEqual((code, wrong), (1, 1))
        self.assertEqual(graph.calls, [])


class RegistrationTests(unittest.TestCase):
    def test_creates_both_registrations_and_publishes_the_four_values(self):
        graph = FakeGraph()
        ids = er.register(graph, ORIGIN)
        self.assertEqual(ids, {'api_client_id': API_ID, 'spa_client_id': SPA_ID})
        self.assertEqual(er.outputs(TENANT, ids), {
            'PHONEBUDDY_DEV_ENTRA_TENANT_ID': TENANT,
            'PHONEBUDDY_DEV_ENTRA_CLIENT_ID': SPA_ID,
            'PHONEBUDDY_DEV_ENTRA_API_CLIENT_ID': API_ID,
            'PHONEBUDDY_DEV_API_SCOPE': f'api://{API_ID}/access',
        })

    def test_api_registration_exposes_one_v2_scope_and_preauthorizes_the_spa(self):
        graph = FakeGraph()
        er.register(graph, ORIGIN)
        body = graph.apps[er.API_UNIQUE_NAME]['body']
        self.assertEqual(body['identifierUris'], [f'api://{API_ID}'])
        self.assertEqual(body['signInAudience'], 'AzureADMyOrg')
        self.assertEqual(body['api']['requestedAccessTokenVersion'], 2)
        self.assertEqual([scope['value'] for scope in body['api']['oauth2PermissionScopes']], ['access'])
        self.assertEqual(body['api']['preAuthorizedApplications'],
                         [{'appId': SPA_ID, 'delegatedPermissionIds': [er.SCOPE_ID]}])

    def test_spa_redirects_only_to_the_dev_origin_and_local_development(self):
        graph = FakeGraph()
        er.register(graph, ORIGIN)
        body = graph.apps[er.SPA_UNIQUE_NAME]['body']
        self.assertEqual(body['spa']['redirectUris'], [ORIGIN, 'http://localhost:5173'])
        self.assertEqual(body['signInAudience'], 'AzureADMyOrg')
        self.assertEqual(body['requiredResourceAccess'][0]['resourceAppId'], API_ID)

    def test_rerun_is_idempotent(self):
        graph = FakeGraph()
        first = er.register(graph, ORIGIN)
        apps_after_first = json.dumps(graph.apps, sort_keys=True)
        second = er.register(graph, ORIGIN)
        self.assertEqual(first, second)
        self.assertEqual(json.dumps(graph.apps, sort_keys=True), apps_after_first)
        self.assertEqual(len(graph.apps), 2)
        posts = [call for call in graph.calls if call[0] == 'POST']
        self.assertEqual(len(posts), 2)  # one service principal per app, never repeated

    def test_upsert_sends_the_create_if_missing_header_to_az(self):
        captured = []

        class Done:
            returncode, stdout = 0, '{}'

        original = er.subprocess.run
        er.subprocess.run = lambda command, **kwargs: captured.append(command) or Done()
        try:
            er.az_rest('PATCH', er.upsert_url(er.API_UNIQUE_NAME), {}, create_if_missing=True)
            er.az_rest('GET', er.GRAPH + '/servicePrincipals')
        finally:
            er.subprocess.run = original
        self.assertIn('Prefer=create-if-missing', captured[0])
        self.assertNotIn('Prefer=create-if-missing', captured[1])

    def test_never_creates_a_secret_or_certificate(self):
        graph = FakeGraph()
        er.register(graph, ORIGIN)
        sent = json.dumps(graph.calls).lower()
        for forbidden in ('addpassword', 'passwordcredentials', 'keycredentials', 'addkey', 'secret'):
            self.assertNotIn(forbidden, sent)
        source = (ROOT / 'scripts/entra_registrations.py').read_text().lower()
        for forbidden in ('addpassword', 'passwordcredentials', 'keycredentials', 'addkey'):
            self.assertNotIn(forbidden, source.split('"""', 2)[2])

    def test_main_writes_outputs_without_secrets(self):
        graph = FakeGraph()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'out'
            summary = Path(tmp) / 'summary'
            import os
            old = {key: os.environ.get(key) for key in ('GITHUB_OUTPUT', 'GITHUB_STEP_SUMMARY')}
            os.environ['GITHUB_OUTPUT'], os.environ['GITHUB_STEP_SUMMARY'] = str(output), str(summary)
            try:
                with redirect_stdout(io.StringIO()):
                    code = er.main(['--environment', 'dev', '--web-origin', ORIGIN, '--expected-tenant-id', TENANT],
                                   rest=graph, tenant_reader=lambda: TENANT)
            finally:
                for key, value in old.items():
                    if value is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = value
            self.assertEqual(code, 0)
            written = output.read_text()
            self.assertIn(f'PHONEBUDDY_DEV_API_SCOPE=api://{API_ID}/access', written)
            self.assertIn(f'PHONEBUDDY_DEV_ENTRA_CLIENT_ID={SPA_ID}', written)
            self.assertIn('PHONEBUDDY_DEV_ENTRA_API_CLIENT_ID', summary.read_text())


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.workflow = (ROOT / '.github/workflows/azure-entra-dev.yml').read_text()

    def test_manual_main_only_dev_job_with_no_secret_output(self):
        self.assertIn('workflow_dispatch:', self.workflow)
        for trigger in ('pull_request:', 'pull_request_target:', 'push:', 'schedule:'):
            self.assertNotIn(trigger, self.workflow)
        self.assertIn("github.repository == 'vkaam/phonebuddy' && github.ref == 'refs/heads/main'", self.workflow)
        self.assertIn('environment: dev', self.workflow)
        self.assertIn('persist-credentials: false', self.workflow)
        self.assertIn('--environment dev', self.workflow)
        self.assertIn('vars.PHONEBUDDY_DEV_ENTRA_TENANT_ID', self.workflow)
        self.assertNotIn('secrets: inherit', self.workflow)
        self.assertNotIn('environment: test', self.workflow)
        self.assertNotIn('environment: prod', self.workflow)
        for name in ('TENANT_ID', 'ENTRA_CLIENT_ID', 'ENTRA_API_CLIENT_ID', 'API_SCOPE'):
            self.assertIn(f'PHONEBUDDY_DEV_{name}', self.workflow if name != 'TENANT_ID' else
                          self.workflow.replace('ENTRA_TENANT_ID', 'TENANT_ID'))


if __name__ == '__main__':
    unittest.main()
