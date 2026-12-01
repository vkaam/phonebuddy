# Dev Entra app registrations from the deployment

Decided by the owner on 2026-11-22 (issue 152, TASK-121): the deployment, not a
person by hand, creates the dev API and SPA app registrations in the
nonproduction tenant. This page describes that step and the one manual grant it
needs. It contains no secret and no real tenant or client ID.

## What runs

The manual workflow `Azure dev Entra registrations`
(`.github/workflows/azure-entra-dev.yml`) runs `scripts/entra_registrations.py`
on `main`, in the `dev` environment, as the dev deployment identity.

- **Idempotent.** Each registration is upserted through Microsoft Graph by a
  fixed unique name (`phonebuddy-api-dev`, `phonebuddy-web-dev`), so a rerun
  updates the same applications and never creates duplicates. Service principals
  are created only when missing.
- **API registration** (`PhoneBuddy API (dev)`): single tenant, identifier URI
  `api://<API client ID>`, one delegated scope `access`, access token version 2,
  and the SPA pre-authorized for that scope so no tenant-wide consent grant is
  needed.
- **SPA registration** (`PhoneBuddy web (dev)`): single tenant, single-page
  application redirect URIs for exactly the dev Static Web App origin and
  `http://localhost:5173` (local development), and permission to the API's
  `access` scope only.
- **No secret.** No client secret, certificate or key is created, read, stored or
  logged. The SPA is a public client (PKCE).

## Fails closed

The script refuses to write anything unless all of these hold:

1. The environment argument is `dev` (test and prod are refused outright).
2. `PHONEBUDDY_DEV_ENTRA_TENANT_ID` (the expected nonproduction tenant, set once
   by the owner) is a real GUID.
3. The tenant the deployment identity is signed in to (`az account show`) equals
   that value, so it cannot act in test, prod or a corporate tenant.
4. The web origin is an exact `https://*.azurestaticapps.net` origin with no path
   or trailing slash.

Graph writes use only the `Application.ReadWrite.OwnedBy` permission described
below, so the identity can change only applications it owns.

## Outputs

The step prints and records (job outputs, `GITHUB_OUTPUT` and the run summary)
four public values. Copy them into the repository Actions Variables:

| Output | Used for |
| --- | --- |
| `PHONEBUDDY_DEV_ENTRA_TENANT_ID` | Web variable and API `ENTRA_TENANT_ID` |
| `PHONEBUDDY_DEV_ENTRA_CLIENT_ID` | Web variable (SPA client ID) |
| `PHONEBUDDY_DEV_ENTRA_API_CLIENT_ID` | API `ENTRA_API_CLIENT_ID` |
| `PHONEBUDDY_DEV_API_SCOPE` | Web variable, `api://<API client ID>/access` |

`PHONEBUDDY_DEV_API_BASE_URL` is separate and is set after the first API release;
see [the dev sign-in runbook](dev-sign-in-runbook.md).

## One-time owner grant (manual)

The deployment identity has no directory permissions today. The owner grants it
exactly one, once, in the nonproduction tenant:

- **Microsoft Graph application permission `Application.ReadWrite.OwnedBy`**,
  with admin consent, on the dev deployment identity's service principal (the
  GitHub OIDC app used by the `dev` environment).

Not yet proven live: Microsoft's documentation for creating service principals
may list `Application.ReadWrite.All` as the least privileged permission rather
than `Application.ReadWrite.OwnedBy`. If the first run fails at the service
principal step with an authorization error, do not widen the grant silently: stop
and reconsider hand creation (runbook sections 1 and 2), or have the owner create
the two service principals by hand. TASK-123 records the live result.

Why `OwnedBy` is the intended least privilege: it lets the identity create applications and
service principals and then manage only those it owns. It cannot read or change
other applications, users, groups, roles, policies or consent grants. Do not grant
`Application.ReadWrite.All`, `Directory.ReadWrite.All`, any role assignment, or
`DelegatedPermissionGrant.ReadWrite.All` (not needed because the SPA is
pre-authorized). The permission is scoped to the tenant it is granted in, so it
cannot reach another tenant or the production tenant; the script's tenant check is
a second lock. If the owner cannot accept this scope, stop and reconsider hand
creation (runbook sections 1 and 2) instead of widening it.

Steps, in the Entra admin center of the nonproduction tenant:

1. Open **Enterprise applications**, find the dev deployment identity, and note
   its object ID.
2. Add the Microsoft Graph application permission `Application.ReadWrite.OwnedBy`
   and grant admin consent. (From a shell: `az ad app permission add` for the
   identity's app, then `az ad app permission admin-consent`.)
3. Set the `PHONEBUDDY_DEV_ENTRA_TENANT_ID` repository variable to the tenant ID.
4. Run the workflow from `main`.

Revoke it any time by removing that permission from the identity (Enterprise
applications, Permissions, remove it, or `az ad app permission delete`). Existing
registrations keep working; the next run then fails closed with a Graph
authorization error. To also hand ownership back, remove the identity as owner of
the two applications.

Registrations created this way are owned by the deployment identity. The owner
can add themself as an additional owner at any time. The workflow's name for each
application is fixed, so it will not adopt a differently named registration made
by hand; remove or rename a conflicting manual one first (a unique-name conflict
fails the step rather than overwriting it).
