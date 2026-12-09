#!/usr/bin/env python3
"""Start the pilot gateway only after its private configuration and TLS exist."""
import grp
import json
import os
from pathlib import Path
import pwd
import secrets
import subprocess
import tempfile

from render_config import render, runtime_values

SOURCE = Path(__file__).resolve().parent
IDENTITY = Path('/etc/phonebuddy/identity.json')
STATE = Path('/var/lib/phonebuddy')
RUNTIME = Path('/run/phonebuddy/runtime')


def credentials():
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(STATE, 0o700)
    path = STATE / 'credentials.json'
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    except FileExistsError:
        if path.is_symlink() or path.stat().st_mode & 0o077:
            raise ValueError('Gateway credentials must be a private regular file')
        return json.loads(path.read_text(encoding='utf-8'))
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        json.dump({'WEBRTC_TEST_PASSWORD': secrets.token_hex(32),
                   'TURN_SHARED_SECRET': secrets.token_hex(32)}, stream)
        stream.flush()
        os.fsync(stream.fileno())
    return json.loads(path.read_text(encoding='utf-8'))


def install_file(source, destination, user, group, mode):
    destination = Path(destination)
    fd, temporary = tempfile.mkstemp(prefix='.phonebuddy-', dir=destination.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(Path(source).read_bytes())
            stream.flush()
            os.fchmod(stream.fileno(), mode)
            os.fchown(stream.fileno(), pwd.getpwnam(user).pw_uid, grp.getgrnam(group).gr_gid)
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main():
    identity = json.loads(IDENTITY.read_text(encoding='utf-8'))
    values = runtime_values({**identity, **credentials()})
    render(RUNTIME, values)
    fqdn = values['GATEWAY_FQDN']
    subprocess.run(['certbot', 'certonly', '--standalone', '--preferred-challenges', 'http',
                    '--keep-until-expiring', '--non-interactive', '--agree-tos',
                    '--register-unsafely-without-email', '-d', fqdn], check=True)
    environment = dict(os.environ, RENEWED_LINEAGE=f'/etc/letsencrypt/live/{fqdn}')
    subprocess.run(['/etc/letsencrypt/renewal-hooks/deploy/phonebuddy-certificate'],
                   env=environment, check=True)
    for name in ('http.conf', 'pjsip.conf'):
        install_file(RUNTIME / name, Path('/etc/asterisk') / name, 'root', 'asterisk', 0o640)
    for name in ('extensions.conf', 'rtp.conf', 'modules.conf'):
        install_file(SOURCE / 'asterisk' / name, Path('/etc/asterisk') / name,
                     'root', 'asterisk', 0o640)
    install_file(RUNTIME / 'turnserver.conf', '/etc/turnserver.conf',
                 'root', 'turnserver', 0o640)


if __name__ == '__main__':
    main()
