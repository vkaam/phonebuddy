# Gateway and TURN runtime contract

`../media.bicep` provisions the pilot media network and a single Linux VM. It
defaults to `deployMedia=false`; a group deployment creates no media resources
unless an operator explicitly opts in. It is separate from the foundation and
hosting deployments and has not been deployed by this change.

## Network and access boundary

The template allocates one environment VNet with separate gateway and
`AzureBastionSubnet` subnets. Supply a non-overlapping IPv4 VNet prefix. The VM
has a static public IPv4 address for media and a static private address for
internal control. Public inbound is limited to:

| Protocol and port | Purpose |
| --- | --- |
| TCP 80 | Let's Encrypt HTTP-01 validation and renewal |
| TCP 443 | Asterisk secure WebSocket signaling and TLS |
| UDP/TCP 3478 | TURN allocations |
| UDP/TCP 5349 | TURN over TLS |
| UDP 10000–20000 | Asterisk RTP (10000–14999) and TURN relay (15000–20000) |

SSH is permitted only from the VNet's Bastion subnet. The VM has no public SSH
rule; ARI and other control endpoints must remain private in the selected
gallery image. Bastion is a billable service and the VM is always on. Review
current prices, quota and the deployment preview before enabling media capacity.

Use the generated Azure DNS label as `gatewayFqdn` unless a custom name is
configured. At first boot the gateway obtains a Let's Encrypt certificate by
HTTP-01 validation; Certbot renews it and a deploy hook makes the certificate
and key available to services under `/run/phonebuddy/certificates/`. Private
keys never appear in template parameters or repository files.

## Versioned image and runtime configuration

`image-foundation.bicep` creates the Compute Gallery, image definition and a
restricted image-builder identity. `image-builder.bicep` embeds gateway source
from the checkout and accepts an exact Ubuntu marketplace version, exact package
versions, output gallery version and source revision. Build from a clean checkout
at that revision, retain the Azure build run and gallery image version, and
verify the image before deploying it. All installed package versions are recorded
in `/opt/phonebuddy/package-versions.txt`. The media template takes the gallery
name, image definition and exact version; set `releaseVersion` to the source
revision. No credentials belong in the image.

After deploying the image foundation, obtain its `builderIdentityId` and
`galleryImageId` outputs. On a clean checkout, submit the image template with
`scripts/gateway_image.py`; run `--help` for all required identifiers and pinned
versions. For the initial pilot, the reviewed versions are Ubuntu marketplace
`24.04.202612030`, Asterisk `1:20.6.0~dfsg+~cs6.13.40431414-2build5`, coturn
`4.6.1-1build4`, Certbot `2.9.0-1`, and OpenSSL `3.0.13-0ubuntu3.18`. The
submitter rejects a dirty checkout or mutable versions. Invoke the resulting
`aib-phonebuddy-<first-12-commit-characters>-<image-version-with-dashes>`
template's `Run` action, retain its run output and the exact gallery version,
and inspect image build logs before deploying it.

The Asterisk templates expose one test-only WebRTC endpoint, an Echo extension
(`700`) and a controlled SIP peer route (`701`) bound to loopback; no Fonzer
account is needed. The coturn template uses
time-limited shared-secret authentication, quota limits, the fixed media range,
TLS 1.2 or newer, and peer-address restrictions. At first boot the gateway
generates a test password and TURN shared secret in a root-only state file. VM
custom data supplies the public deployment identity; credentials are not passed
there. Bootstrap renders configuration without printing secrets and starts the
services only after certificate issuance. Never place credentials in Bicep
parameters, command-line arguments, CI artifacts or source control. Production
provider credentials are not part of this test.

Before accepting a release, validate the rendered Asterisk configuration with
`asterisk -C <rendered-config-dir> -rx 'core show settings'`, check that the WSS
listener is on 443 and ARI is loopback/private, and validate the TURN config
with `turnserver --check-config --config <rendered-turnserver.conf>` using the
selected image's supported command. Exact command support depends on the pinned
upstream releases.

## Controlled call and forced TURN

Run `tests/gateway_sip_peer.py` temporarily on the VM; it listens only on
loopback and exits after one call. `tests/gateway_call.mjs` uses a browser with
synthetic audio, registers the test endpoint over WSS, calls extension 701 and
forces relay-only ICE over TURN/TLS. It checks sent and received RTP, the relay
candidate and non-silent received audio. Install pinned test-only dependencies
outside the repository with `npm install --prefix /tmp/phonebuddy-gateway-test
playwright@1.65.1 sip.js@0.21.2`; set `PHONEBUDDY_TEST_MODULES` to its
`node_modules` directory. `tests/gateway_live_check.py` starts the peer and
uses an ephemeral RSA key to retrieve the test password and short-lived TURN
credential without exposing their plaintext in Azure Run Command output. It
passes credentials to the browser over stdin, never through command arguments
or retained artifacts. Capture
the certificate hostname, management boundary, source SHA, image version and
redacted test result. A passing unit test or Bicep deployment is not a
substitute for this call. This live call has not yet been run.

## Update, drain and rollback

Do not replace the VM image while calls are active. On the gateway run
`python3 -B /opt/phonebuddy/source/gateway_drain.py drain --timeout 300`.
It closes admission in the dialplan before counting channels. Exit 2 means calls
remain active: keep admission closed, stop the update and escalate rather than
forcing termination. Exit 0 confirms no channels remain. Registrations may
continue, but new controlled calls are rejected while draining. Retain the
result and release identity as evidence. After a successful update and checks,
run `python3 -B /opt/phonebuddy/source/gateway_drain.py resume` to reopen
admission. The pilot has one VM, so maintenance interrupts new calls and does
not provide transparent failover for active calls.

Deploy a new immutable image version only after the configuration and controlled
call checks pass. Keep the previous image version and deployment parameters.
On failed readiness or call checks, stop admission, restore the previous image
version through a reviewed redeployment, and repeat the full health and call
checks. Do not delete disks or shared resources as a rollback shortcut. These
steps describe the required operator procedure; automated drain orchestration
and an Azure execution have not been verified by this change.

## Validation

The repository Bicep check compiles `infra/media.bicep` and checks the opt-in
default, image version input, static IPs, reviewed ingress set, Bastion-only SSH,
Trusted Launch and secret-free outputs. Python tests validate the renderer's
input and file permissions. Azure what-if, image build provenance, certificate
readback, live forced-TURN call, and drain/rollback exercise remain external
acceptance gates.
