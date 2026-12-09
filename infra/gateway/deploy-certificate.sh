#!/bin/bash
# Certbot deploy hook: publish the matching certificate and key for the services.
set -euo pipefail
umask 077
: "${RENEWED_LINEAGE:?Certbot must supply the renewed certificate path}"

cert="$RENEWED_LINEAGE/fullchain.pem"
key="$RENEWED_LINEAGE/privkey.pem"
test -r "$cert" && test -r "$key"
cert_public=$(openssl x509 -in "$cert" -pubkey -noout | openssl pkey -pubin -outform DER | sha256sum)
key_public=$(openssl pkey -in "$key" -pubout -outform DER | sha256sum)
if [[ "$cert_public" != "$key_public" ]]; then
  echo 'Certificate and private key do not match' >&2
  exit 1
fi

install -d -o root -g root -m 0755 /run/phonebuddy
install -d -o root -g phonebuddy-tls -m 0750 /run/phonebuddy/certificates
temporary=$(mktemp -d /run/phonebuddy/certificate.XXXXXX)
trap 'rm -rf -- "$temporary"' EXIT
install -o root -g phonebuddy-tls -m 0640 "$cert" "$temporary/fullchain.pem"
install -o root -g phonebuddy-tls -m 0640 "$key" "$temporary/privkey.pem"
mv -f "$temporary/fullchain.pem" /run/phonebuddy/certificates/fullchain.pem
mv -f "$temporary/privkey.pem" /run/phonebuddy/certificates/privkey.pem

# Reload only services that are already running. A reload failure is visible to
# Certbot and must not silently fall back to restarting active calls.
if systemctl is-active --quiet asterisk.service; then
  systemctl reload asterisk.service
fi
if systemctl is-active --quiet coturn.service; then
  systemctl kill --kill-whom=main --signal=SIGUSR2 coturn.service
fi
