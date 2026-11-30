---
id: TASK-121
title: Issue 152 - Create the dev Entra app registrations from the deployment
status: Done
assignee:
  - '@claude'
created_date: '2026-11-22T09:31:00Z'
updated_date: '2026-11-30T15:10:00Z'
labels: []
dependencies: []
modified_files:
  - scripts/entra_registrations.py
  - .github/workflows/azure-entra-dev.yml
  - tests/test_entra_registrations.py
  - docs/infra-entra-dev.md
  - docs/azure-delivery-policy.md
  - apps/web/README.md
priority: high
ordinal: 104000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/152
Branch: agent/gh-152-3-entra-registrations
Scope: infra/**; .github/workflows/**; scripts/**; tests/**; docs/azure-delivery-policy.md; docs/infra-entra-dev.md; apps/web/README.md
Verify: python3 -B scripts/check.py; python3 -B scripts/run_required_unittests.py

The owner decided on 2026-11-22 that the deployment, not the owner by hand, creates the dev API and SPA app registrations in the nonproduction tenant. No registrations exist for dev, and the deployment identity may lack directory permissions. This task must state the minimum Microsoft Graph permission the owner has to grant once, as a documented manual step, and keep the identity from touching test, prod or any corporate tenant. If that permission cannot be scoped safely, stop and ask the owner to reconsider hand creation.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A repeatable deployment step creates or reuses the dev API registration (exposed scope) and the dev SPA registration (redirect URIs for the dev web origin and local development only) idempotently
- [x] #2 The step runs only against the dev nonproduction tenant and fails closed if run for test, prod or another tenant
- [x] #3 The tenant ID, SPA client ID, API client ID and API scope are published as non-secret outputs for the four web Actions Variables and the API settings; no client secret is created, stored or logged
- [x] #4 The one-time owner permission grant is documented with the least privilege required and how to revoke it
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Context 2026-11-22: the API settings preflight (scripts/api_settings.py) and the web config generator expect the registration outputs as public Actions Variables: PHONEBUDDY_DEV_ENTRA_TENANT_ID, PHONEBUDDY_DEV_ENTRA_API_CLIENT_ID (new, API app), PHONEBUDDY_DEV_ENTRA_CLIENT_ID (SPA), PHONEBUDDY_DEV_API_SCOPE, plus SQL ones. Until they exist, the main dev release stops at the settings preflight.

Added scripts/entra_registrations.py (Graph upsert by uniqueName, dev-only, tenant guard) and manual workflow azure-entra-dev.yml.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Added scripts/entra_registrations.py and the manual dev-only workflow azure-entra-dev.yml. The step upserts the dev API registration (v2 tokens, one 'access' scope, SPA pre-authorized) and SPA registration (redirects only to the dev Static Web App origin and http://localhost:5173) by fixed unique name, so reruns are idempotent. It refuses any environment other than dev and any signed-in tenant other than the expected nonproduction tenant, creates no secret or certificate, and publishes the four public values as step/job outputs and a run summary. docs/infra-entra-dev.md documents the one-time Application.ReadWrite.OwnedBy grant, why it is least privilege, and how to revoke it; the policy and web README link to it. Verification: 12 new tests (fake Graph, guards, idempotency, no-secret, workflow shape) pass; quality.py passes; run_required_unittests.py ran 282 tests with 3 errors, all in test_release_test.py failing to bind a local socket in this sandbox (unrelated). Not proven live: Graph behaviour (OwnedBy create/upsert/service principal) needs a real run, covered by TASK-123. Hand-made registrations with other names are not adopted.
<!-- SECTION:FINAL_SUMMARY:END -->
