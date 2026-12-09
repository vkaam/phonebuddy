#!/bin/bash
# Runs only in the Azure Image Builder staging VM. Versions are required inputs.
set -euo pipefail

: "${ASTERISK_VERSION:?missing Asterisk package version}"
: "${COTURN_VERSION:?missing coturn package version}"
: "${CERTBOT_VERSION:?missing Certbot package version}"
: "${OPENSSL_VERSION:?missing OpenSSL package version}"

export DEBIAN_FRONTEND=noninteractive
# Package installation must never expose unconfigured services during the build.
if [ -e /usr/sbin/policy-rc.d ]; then
  echo 'Refusing to overwrite an existing service-start policy' >&2
  exit 1
fi
printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d
chmod 755 /usr/sbin/policy-rc.d
trap 'rm -f /usr/sbin/policy-rc.d' EXIT
apt-get update
apt-get install -y --no-install-recommends \
  "asterisk=${ASTERISK_VERSION}" "coturn=${COTURN_VERSION}" "certbot=${CERTBOT_VERSION}" \
  "openssl=${OPENSSL_VERSION}"
systemctl disable asterisk.service coturn.service certbot.timer
install -d -m 0755 /opt/phonebuddy
groupadd --system phonebuddy-tls
usermod -a -G phonebuddy-tls asterisk
usermod -a -G phonebuddy-tls turnserver
install -d -m 0755 /etc/letsencrypt/renewal-hooks/deploy
install -m 0755 /opt/phonebuddy/source/deploy-certificate.sh \
  /etc/letsencrypt/renewal-hooks/deploy/phonebuddy-certificate
install -d -m 0755 /etc/systemd/system/asterisk.service.d /etc/systemd/system/coturn.service.d
install -m 0644 /opt/phonebuddy/source/phonebuddy-bootstrap.service /etc/systemd/system/phonebuddy-bootstrap.service
install -m 0644 /opt/phonebuddy/source/asterisk-phonebuddy.conf /etc/systemd/system/asterisk.service.d/phonebuddy.conf
install -m 0644 /opt/phonebuddy/source/coturn-phonebuddy.conf /etc/systemd/system/coturn.service.d/phonebuddy.conf
systemctl enable phonebuddy-bootstrap.service asterisk.service coturn.service certbot.timer
dpkg-query -W -f='${Package} ${Version}\n' | LC_ALL=C sort > /opt/phonebuddy/package-versions.txt
