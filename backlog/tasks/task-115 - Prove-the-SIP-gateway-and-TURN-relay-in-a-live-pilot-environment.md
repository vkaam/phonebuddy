---
id: TASK-115
title: Complete and prove the SIP gateway and TURN relay in a live pilot environment
status: In Progress
assignee:
  - '@claude'
created_date: '2026-11-19T04:16:00Z'
updated_date: '2026-12-09T21:06:00Z'
labels: []
dependencies:
  - TASK-65
references:
  - infra/media.bicep
  - infra/gateway/README.md
  - infra/gateway/render_config.py
  - infra/gateway/asterisk/rtp.conf
  - infra/gateway/coturn/turnserver.conf.template
  - tests/test_gateway_config.py
  - scripts/check_bicep.py
  - tests/test_bicep_preflight.py
  - infra/gateway/build-image.sh
  - infra/gateway/image-builder.bicep
  - infra/gateway/image-foundation.bicep
  - infra/gateway/deploy-certificate.sh
  - infra/gateway/bootstrap.py
  - infra/gateway/phonebuddy-bootstrap.service
  - infra/gateway/asterisk-phonebuddy.conf
  - infra/gateway/coturn-phonebuddy.conf
  - tests/test_gateway_bootstrap.py
  - scripts/gateway_image.py
  - tests/test_gateway_image.py
  - tests/gateway_call.mjs
  - tests/gateway_sip_peer.py
  - tests/test_gateway_sip_peer.py
  - infra/gateway/asterisk/pjsip.conf.template
  - infra/gateway/asterisk/extensions.conf
  - infra/gateway/asterisk/modules.conf
  - tests/gateway_prepare_peer.py
  - tests/gateway_live_check.py
  - tests/test_gateway_live_check.py
  - scripts/gateway_drain.py
  - tests/test_gateway_drain.py
modified_files:
  - infra/gateway/asterisk/rtp.conf
  - infra/gateway/coturn/turnserver.conf.template
  - tests/test_gateway_config.py
  - infra/gateway/README.md
  - infra/media.bicep
  - scripts/check_bicep.py
  - tests/test_bicep_preflight.py
  - infra/gateway/build-image.sh
  - infra/gateway/image-builder.bicep
  - infra/gateway/image-foundation.bicep
  - infra/gateway/deploy-certificate.sh
  - infra/gateway/bootstrap.py
  - infra/gateway/phonebuddy-bootstrap.service
  - infra/gateway/asterisk-phonebuddy.conf
  - infra/gateway/coturn-phonebuddy.conf
  - tests/test_gateway_bootstrap.py
  - scripts/gateway_image.py
  - tests/test_gateway_image.py
  - tests/gateway_call.mjs
  - tests/gateway_sip_peer.py
  - tests/test_gateway_sip_peer.py
  - infra/gateway/asterisk/pjsip.conf.template
  - infra/gateway/asterisk/extensions.conf
  - infra/gateway/asterisk/modules.conf
  - tests/gateway_prepare_peer.py
  - tests/gateway_live_check.py
  - tests/test_gateway_live_check.py
  - scripts/gateway_drain.py
  - tests/test_gateway_drain.py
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
1. Build a versioned Ubuntu 24.04 gateway image with Azure VM Image Builder, pinned Asterisk and coturn packages, source-bound configuration, and provenance in an Azure Compute Gallery.
2. Use the existing Azure public DNS name. Allow HTTP port 80 for Let's Encrypt HTTP-01 validation; renew automatically and reload Asterisk and coturn only after a successful renewal. Keep private keys and gateway credentials server-side with access restricted to the services.
3. Provision the existing Bicep media network and single gateway VM with private management. Partition Asterisk RTP and TURN relay ports, and test the rendered runtime configuration.
4. Exercise a controlled browser-to-SIP call with relay-only ICE, bidirectional audio, certificate and private management checks; test draining and image rollback and retain evidence.
5. Run required checks and independent review before finalizing.

6. Use Belgium Central for the pilot as authorized after France Central capacity was unavailable; preserve the existing France public IP.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claim verified on 2026-12-09; current Azure subscription resource inventory returned no virtual machines or Compute Galleries. Pilot subscription, resource group, gateway DNS/certificate and controlled SIP peer details requested before live verification.

Owner identified the existing project subscription and resource group for the pilot. Dev resource group is rg-pb-dev-francecentral-foundation; it has no gateway VM or Compute Gallery. Listing certificates in the dev Key Vault returned ForbiddenByRbac. Local baseline passed with Homebrew Bash and a temporary Playwright browser; Bicep baseline passed using the installed Bicep binary.

2026-12-09: Owner authorized Azure DNS and certificate without a custom-domain requirement. An incremental Bicep deployment matching the gateway public-IP resource in infra/media.bicep created pip-pb-dev-media in the dev foundation resource group. Azure reports pb-dev-ync4gkw5lgvn6.francecentral.cloudapp.azure.com -> 40.89.189.2 and public DNS resolution was verified. The unattached Standard public IP is billable. A publicly trusted certificate has not been issued: the gateway and an ACME validation/renewal endpoint do not yet exist; Key Vault certificate access previously returned ForbiddenByRbac. The temporary deployment source was an extracted equivalent of the checked-in public-IP resource; the complete media deployment must retain the existing DNS label and public IP.

Gateway review found Asterisk RTP and coturn relay both configured to bind UDP 10000-20000 on the same VM; partition the existing permitted range to avoid port conflicts. Azure VM Image Builder provider is not registered in the current subscription.

Enabled Microsoft.VirtualMachineImages provider registration for the authorized gateway image build. Proposed plan introduces HTTP port 80 for ACME validation and automated certificate renewal; this is a material network and operational design decision requiring review under the task-execution guide.

Owner approved the image and HTTP-01 renewal design on 2026-12-09; Azure VM Image Builder provider registration reached Registered.

Owner approved HTTP-01 on 2026-12-09. Microsoft.VirtualMachineImages and Microsoft.Compute providers are Registered; France Central reports four total and four B-series vCPUs available. Implemented distinct Asterisk RTP and TURN relay ranges, permitted TCP 80 in the opt-in media template, and updated the infrastructure policy tests. Full local baseline and Bicep checks passed. Gateway image, runtime bootstrap, certificate issuance and live verification remain outstanding.

Created Azure gallery pbdevgatewayync4gkw5lgvn6, image definition phonebuddy-gateway, and least-privilege image-builder identity via image-foundation.bicep; preview showed only those five resources. Added source-bound image template, package installation, first-boot credential/configuration and Certbot deploy hook. Pinned package installation and certificate/key mismatch behavior passed in disposable Ubuntu containers; focused tests, Bicep baseline and full local baseline passed. No image has yet been built or deployed; live acceptance remains outstanding.

First Azure image build failed before VM creation because Microsoft.ContainerInstance was unregistered; registered that provider. Local integration showed chan_sip claimed the SIP WebSocket protocol, so disabled it. With PJSIP WebSocket running, an Asterisk call to the loopback SIP peer completed and echoed 401 RTP packets. Added the browser relay-only call harness and controlled peer; focused, Bicep and full local baseline checks pass. Live Azure image and call are still pending.

Azure image build operation 7f51c68f-bba0-4747-a627-1221add5e006 failed at VM preflight: Standard_B2ms has France Central capacity restriction. The current subscription reports no unrestricted compatible x64 Gen2 VM under its current quota in that region. Added configurable builder size and a controlled live-call runner with ephemeral RSA-encrypted test credential transport. Local container tests verified Asterisk and coturn serve new certificates after reload without service restart, and verified the encrypted credential handoff. Full local baseline and Bicep baseline passed; live Azure acceptance remains unproven.

Owner authorized the easier region on 2026-12-09 after being informed that France Central has no compatible capacity; Belgium Central has suitable x64 VM quota and the pinned Ubuntu image. Proceed with Belgium resources in the existing dev resource group, preserving the existing France public IP until separately addressed.

Belgium gateway public IP pip-pb-dev-media-be was created in the existing dev resource group after an Azure what-if showed one new resource. Azure and public DNS resolve pb-dev-ync4gkw5lgvn6.belgiumcentral.cloudapp.azure.com to 74.152.66.73. The earlier France IP remains reserved. The image submitter now accepts a build region and media Bicep permits a distinct public IP resource name. Focused, Bicep and full local baseline checks pass.

Added a persistent Asterisk admission gate and a drain tool that blocks new controlled calls, waits for all active channels, and refuses an update while any remain. In an isolated Asterisk/SIP test, a first call remained active, a second was rejected during drain, and drain succeeded only after the controlled first call ended. Focused, Bicep and full local baseline checks pass. Belgium image build for the preceding source is running; a source-bound drain-enabled image remains to be built.

Belgium gateway image 1.0.0 from source 5800d3cb8bccf4ad8e4f14243f36db3ad63d244c built successfully and replicated to Belgium. Azure media what-if exposed three template defects: invalid cidrSubnet mask, an inbound priority below 100, and nonexistent AzurePlatformTime service tag. Fixed and covered the subnet and priority rules; the subsequent what-if succeeded with six expected creates and the existing Belgium IP retained. Full local and Bicep baselines pass. Drain-enabled image 1.0.1 from source 552a73e87aac0e5716ef95f685d75fb906ea0ce0 is building.

The first Belgium media deployment failed before creating the VM: Azure rejected Allow with AzurePlatformDNS and Bastion attempted to reference a not-yet-created VNet. Removed the unsupported rule (external NTP and DNS remain allowed; Azure platform DNS is available by default), added the Bastion VNet dependency, and added a regression check. The retry what-if succeeded against the partial deployment; only the Bastion public IP had been created. Full local baseline and Bicep baseline passed.
<!-- SECTION:NOTES:END -->
