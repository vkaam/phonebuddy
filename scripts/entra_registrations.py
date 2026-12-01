"""Create or reuse the dev Entra app registrations (API and SPA) through Microsoft Graph.

Public identifiers only: no client secret or certificate is ever created, read or
printed. The step is idempotent (each registration is upserted by a fixed unique
name) and fails closed: it runs only for ``dev`` and only when the signed-in Azure
tenant equals the expected nonproduction tenant, so it cannot touch test, prod or
a corporate tenant. It needs only the Graph application permission
``Application.ReadWrite.OwnedBy``; see docs/infra-entra-dev.md.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.parse
import uuid

GRAPH = 'https://graph.microsoft.com/v1.0'
ENVIRONMENT = 'dev'
API_NAME = 'PhoneBuddy API (dev)'
SPA_NAME = 'PhoneBuddy web (dev)'
API_UNIQUE_NAME = 'phonebuddy-api-dev'
SPA_UNIQUE_NAME = 'phonebuddy-web-dev'
SCOPE_NAME = 'access'
# A fixed ID keeps the exposed scope stable across reruns and recreations.
SCOPE_ID = str(uuid.uuid5(uuid.NAMESPACE_URL, 'phonebuddy/dev/api-scope/access'))
LOCAL_REDIRECT_URI = 'http://localhost:5173'
_GUID = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}')
_WEB_ORIGIN = re.compile(r'https://[a-z0-9][a-z0-9.-]*\.azurestaticapps\.net')


class RegistrationError(Exception):
    """A guard or Graph step failed; the message is safe to print."""


def validate_target(environment, expected_tenant, signed_in_tenant, web_origin):
    """Return normalized (tenant, origin) or raise; the only gate before Graph writes."""
    if environment != ENVIRONMENT:
        raise RegistrationError(f'Refusing environment {environment!r}: only {ENVIRONMENT!r} is supported.')
    expected = (expected_tenant or '').strip().lower()
    actual = (signed_in_tenant or '').strip().lower()
    if not _GUID.fullmatch(expected) or set(expected) <= {'0', '-'}:
        raise RegistrationError('The expected dev tenant ID is missing or not a real GUID.')
    if actual != expected:
        raise RegistrationError('The signed-in Azure tenant is not the expected dev nonproduction tenant; nothing was changed.')
    origin = (web_origin or '').strip()
    if _WEB_ORIGIN.fullmatch(origin) is None:
        raise RegistrationError('The web origin must be an exact https Static Web App origin with no path or trailing slash.')
    return expected, origin


def api_scope_body():
    return {
        'adminConsentDescription': 'Allow the PhoneBuddy web app to call the PhoneBuddy API as the signed-in user.',
        'adminConsentDisplayName': 'Access the PhoneBuddy API',
        'id': SCOPE_ID,
        'isEnabled': True,
        'type': 'User',
        'userConsentDescription': 'Allow PhoneBuddy to call its API on your behalf.',
        'userConsentDisplayName': 'Access the PhoneBuddy API',
        'value': SCOPE_NAME,
    }


def api_application(api_client_id=None, spa_client_id=None):
    """Body for the API registration; identifierUris needs the client ID, known after creation."""
    api = {
        'requestedAccessTokenVersion': 2,
        'oauth2PermissionScopes': [api_scope_body()],
        'preAuthorizedApplications': (
            [{'appId': spa_client_id, 'delegatedPermissionIds': [SCOPE_ID]}] if spa_client_id else []),
    }
    body = {'displayName': API_NAME, 'signInAudience': 'AzureADMyOrg', 'api': api}
    if api_client_id:
        body['identifierUris'] = [f'api://{api_client_id}']
    return body


def spa_application(web_origin, api_client_id):
    return {
        'displayName': SPA_NAME,
        'signInAudience': 'AzureADMyOrg',
        'spa': {'redirectUris': [web_origin, LOCAL_REDIRECT_URI]},
        'requiredResourceAccess': [
            {'resourceAppId': api_client_id, 'resourceAccess': [{'id': SCOPE_ID, 'type': 'Scope'}]},
        ],
    }


def upsert_url(unique_name):
    return f"{GRAPH}/applications(uniqueName='{urllib.parse.quote(unique_name)}')"


def az_rest(method, url, body=None, create_if_missing=False):
    # Graph creates a missing application on a unique-name PATCH only with this header.
    headers = ['Content-Type=application/json'] + (['Prefer=create-if-missing'] if create_if_missing else [])
    command = ['az', 'rest', '--method', method, '--url', url, '--headers', *headers, '--output', 'json']
    if body is not None:
        command += ['--body', json.dumps(body)]
    result = subprocess.run(command, capture_output=True, text=True, timeout=120)
    if result.returncode:
        # Never echo az output: it can include request details.
        raise RegistrationError(f'Microsoft Graph {method} {url.split("?")[0]} failed (az exit {result.returncode}).')
    return json.loads(result.stdout) if result.stdout.strip() else {}


def upsert_application(rest, unique_name, body):
    """Create the application if its unique name is new, otherwise update it in place."""
    rest('PATCH', upsert_url(unique_name), body, create_if_missing=True)
    found = rest('GET', f"{upsert_url(unique_name)}?$select=id,appId")
    if not found.get('appId') or not _GUID.fullmatch(found['appId']):
        raise RegistrationError(f'Graph did not return an app ID for {unique_name}.')
    return found


def ensure_service_principal(rest, app_id):
    existing = rest('GET', f"{GRAPH}/servicePrincipals?$filter=appId eq '{app_id}'&$select=id")
    if existing.get('value'):
        return existing['value'][0]['id']
    return rest('POST', f'{GRAPH}/servicePrincipals', {'appId': app_id})['id']


def register(rest, web_origin):
    """Create or reuse both registrations and return the public outputs."""
    # The API is upserted twice: the identifier URI and the SPA pre-authorization
    # both depend on client IDs that only exist after the registrations do.
    api = upsert_application(rest, API_UNIQUE_NAME, api_application())
    api_client_id = api['appId']
    spa = upsert_application(rest, SPA_UNIQUE_NAME, spa_application(web_origin, api_client_id))
    spa_client_id = spa['appId']
    rest('PATCH', f"{GRAPH}/applications/{api['id']}", api_application(api_client_id, spa_client_id))
    ensure_service_principal(rest, api_client_id)
    ensure_service_principal(rest, spa_client_id)
    return {'api_client_id': api_client_id, 'spa_client_id': spa_client_id}


def outputs(tenant_id, ids):
    return {
        'PHONEBUDDY_DEV_ENTRA_TENANT_ID': tenant_id,
        'PHONEBUDDY_DEV_ENTRA_CLIENT_ID': ids['spa_client_id'],
        'PHONEBUDDY_DEV_ENTRA_API_CLIENT_ID': ids['api_client_id'],
        'PHONEBUDDY_DEV_API_SCOPE': f"api://{ids['api_client_id']}/{SCOPE_NAME}",
    }


def signed_in_tenant():
    result = subprocess.run(['az', 'account', 'show', '--query', 'tenantId', '--output', 'tsv'],
                            capture_output=True, text=True, timeout=60)
    if result.returncode:
        raise RegistrationError('Could not read the signed-in Azure tenant.')
    return result.stdout.strip()


def write_outputs(values, github_output, summary):
    lines = [f'{name}={value}' for name, value in values.items()]
    if github_output:
        with open(github_output, 'a', encoding='utf-8') as stream:
            stream.write('\n'.join(lines) + '\n')
    if summary:
        table = ['### Dev Entra registrations (public values, no secret)', '', '| Actions Variable | Value |', '| --- | --- |']
        table += [f'| `{name}` | `{value}` |' for name, value in values.items()]
        with open(summary, 'a', encoding='utf-8') as stream:
            stream.write('\n'.join(table) + '\n')
    print('\n'.join(lines))


def main(argv=None, rest=az_rest, tenant_reader=signed_in_tenant):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--web-origin', required=True)
    parser.add_argument('--expected-tenant-id', default=os.environ.get('ENTRA_TENANT_ID', ''))
    args = parser.parse_args(argv)
    try:
        tenant, origin = validate_target(args.environment, args.expected_tenant_id, tenant_reader(), args.web_origin)
        ids = register(rest, origin)
    except RegistrationError as error:
        print(f'error: {error}', file=sys.stderr)
        return 1
    write_outputs(outputs(tenant, ids), os.environ.get('GITHUB_OUTPUT'), os.environ.get('GITHUB_STEP_SUMMARY'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
