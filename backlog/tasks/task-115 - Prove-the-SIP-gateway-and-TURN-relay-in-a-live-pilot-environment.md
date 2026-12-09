---
id: TASK-115
title: Complete and prove the SIP gateway and TURN relay in a live pilot environment
status: In Progress
assignee:
  - '@claude'
created_date: '2026-11-19T04:16:00Z'
updated_date: '2026-12-09T17:54:00Z'
labels: []
dependencies:
  - TASK-65
references:
  - infra/media.bicep
  - infra/gateway/README.md
  - infra/gateway/render_config.py
priority: high
type: task
ordinal: 98000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/21
Branch: agent/gh-21-2-live-gateway-verification
Scope: infra/**; scripts/**; tests/**; .github/workflows/**; docs/quality-and-delivery.md; docs/azure-delivery-policy.md
Verify: python3 -B scripts/check.py; python3 -B scripts/check_bicep.py; in the authorized pilot environment, synthetic browser-to-SIP tests for both media directions, forced TURN, TLS, restricted management, drain and rollback, with retained evidence.

Split from TASK-65 on 2026-11-19 after its PR (#83) merged with only the Bicep provisioning criterion proven. The remaining criteria include build work (a reproducible, versioned gateway image with provenance, likely needing a workflow) as well as live proof in an authorized Azure environment, neither of which existed when TASK-65 merged. Split further at triage if it does not fit one reviewable PR.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Gateway software/configuration are reproducible and versioned; provider secrets stay server-side and controlled tests do not require Fonzer.
- [ ] #2 A synthetic browser-to-SIP call verifies both media directions, forced TURN, TLS and restricted management access.
- [ ] #3 Updates drain new calls; active-call limitations and compatible image/configuration rollback are documented and tested.
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Inspect the existing media infrastructure and select a reproducible, pinned Azure VM image build and protected runtime configuration compatible with the approved pilot.
2. Implement and test the gateway image and controlled test path within the recorded scope.
3. In the authorized pilot, retain evidence for forced-TURN bidirectional audio, TLS, private management, draining and rollback.
4. Run the required repository checks and independently review all acceptance evidence.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claim verified on 2026-12-09; current Azure subscription resource inventory returned no virtual machines or Compute Galleries. Pilot subscription, resource group, gateway DNS/certificate and controlled SIP peer details requested before live verification.

Owner identified the existing project subscription and resource group for the pilot. Dev resource group is rg-pb-dev-francecentral-foundation; it has no gateway VM or Compute Gallery. Listing certificates in the dev Key Vault returned ForbiddenByRbac. Local baseline passed with Homebrew Bash and a temporary Playwright browser; Bicep baseline passed using the installed Bicep binary.

2026-12-09: Owner authorized Azure DNS and certificate without a custom-domain requirement. An incremental Bicep deployment matching the gateway public-IP resource in infra/media.bicep created pip-pb-dev-media in the dev foundation resource group. Azure reports pb-dev-ync4gkw5lgvn6.francecentral.cloudapp.azure.com -> 40.89.189.2 and public DNS resolution was verified. The unattached Standard public IP is billable. A publicly trusted certificate has not been issued: the gateway and an ACME validation/renewal endpoint do not yet exist; Key Vault certificate access previously returned ForbiddenByRbac. The temporary deployment source was an extracted equivalent of the checked-in public-IP resource; the complete media deployment must retain the existing DNS label and public IP.
<!-- SECTION:NOTES:END -->
