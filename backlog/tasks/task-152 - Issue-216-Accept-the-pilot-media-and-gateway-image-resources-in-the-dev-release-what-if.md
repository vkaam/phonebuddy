---
id: TASK-152
title: >-
  Issue 216 - Accept the pilot media and gateway-image resources in the dev
  release what-if
status: To Do
assignee: []
created_date: '2026-12-11T08:46:00Z'
labels: []
dependencies: []
ordinal: 125000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Issue: https://github.com/vkaam/phonebuddy/issues/216
Branch: agent/gh-216-whatif-pilot-ignores
Scope: scripts/check_bicep.py; tests/test_bicep_preflight.py; tests/test_bicep_ci_boundary.py
Verify: python3 -B -m unittest tests.test_bicep_preflight tests.test_bicep_ci_boundary; python3 -B scripts/quality.py

The dev release deploy fails at the Bicep what-if check ("Unexpected ignored resource") because the TASK-115 pilot created resources in rg-pb-dev-francecentral-foundation that the hosting template does not manage, and validate_what_if fails closed on any Ignore outside its allowlist. The pilot families are the media VM vm-pb-dev-media with its OS disk, NIC, NSG and public IPs (pip-pb-dev-media, pip-pb-dev-media-be); Bastion bas-pb-dev-media, pip-pb-dev-bastion and vnet-pb-dev-media; the compute gallery with image phonebuddy-gateway and its versions; identity id-pb-dev-gateway-image-builder; and aib-phonebuddy-* image templates. Dev releases stay blocked until the check accepts exactly these as ignorable while still rejecting everything else.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 validate_what_if accepts Ignore changes for each listed pilot resource family (media VM, OS disk, NIC, NSG, the two media public IPs, Bastion, its public IP, media vnet, compute gallery, phonebuddy-gateway image and versions, gateway image builder identity, aib-phonebuddy-* image templates) in the dev France Central foundation group
- [ ] #2 Ignore changes for any other resource, resource type, name, environment or resource group are still rejected with the existing error
- [ ] #3 Ignore matching is exact on subscription, resource group and resource type, with no loose prefix or substring matches beyond the aib-phonebuddy- template prefix and gateway image versions
- [ ] #4 Unit tests cover each accepted family and negative cases for near-miss names, wrong group and wrong type
- [ ] #5 The Verify commands pass
<!-- AC:END -->
