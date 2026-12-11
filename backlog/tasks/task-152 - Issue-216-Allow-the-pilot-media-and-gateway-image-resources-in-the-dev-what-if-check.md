---
id: TASK-152
title: >-
  Issue 216 - Allow the pilot media and gateway-image resources in the dev
  what-if check
status: Done
assignee:
  - '@claude'
created_date: '2026-12-11T08:45:00Z'
updated_date: '2026-12-11T08:54:00Z'
labels:
  - bug
dependencies: []
ordinal: 125000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/216
Branch: agent/gh-216-pilot-what-if-ignores
Scope: scripts/check_bicep.py; tests/test_bicep_ci_boundary.py
Verify: python3 -B scripts/run_required_unittests.py; python3 -B scripts/quality.py

The Azure release deployment to dev fails at the Bicep what-if check ("Unexpected ignored resource"). The TASK-115 pilot created media and gateway-image resources in the dev France Central foundation resource group that the hosting template does not manage, so what-if reports them as Ignore and the fail-closed allowlist in scripts/check_bicep.py rejects them. Names come from infra/media.bicep and infra/gateway/*.bicep.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 what-if Ignore entries for the exact pilot resource families (media VM, OS disk, NIC, NSG, VNet, Bastion and its public IPs, gateway public IPs, compute gallery with image and versions, image-builder identity and image templates) in rg-pb-dev|test-francecentral-foundation are accepted
- [x] #2 Resources with other names, other types, a different resource group or a different subscription scope are still rejected
- [x] #3 Unit tests in tests/test_bicep_ci_boundary.py cover accepted and rejected cases, and python3 -B scripts/run_required_unittests.py passes
<!-- AC:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Add exact-name matcher for pilot media/gateway-image families to check_bicep.py. 2. Add accept/reject tests.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Replayed the failing run's what-if.json (48480463162) through check_bicep.py: passes. 359 unit tests and quality.py pass.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Added is_france_pilot_media_ignore to scripts/check_bicep.py with exact-name matchers for the pilot media VM, Bastion, network, gallery, image-builder identity and image-template resources in the dev/test France Central foundation group; anything else still fails. Tests added in tests/test_bicep_ci_boundary.py. Live proof that the dev release deploys is a separate post-merge follow-up.
<!-- SECTION:FINAL_SUMMARY:END -->
