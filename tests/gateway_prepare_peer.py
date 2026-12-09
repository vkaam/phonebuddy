"""Run on the gateway as root to start the peer and encrypt test credentials.

Arguments are a base64-encoded public key and compressed controlled peer source. Only
ciphertext is written to stdout, because Azure Run Command retains its output.
"""
import base64
import hashlib
import hmac
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa


def main():
    if len(sys.argv) != 3:
        raise ValueError('Expected an ephemeral public key and the controlled peer source')
    public_key = serialization.load_pem_public_key(base64.b64decode(sys.argv[1], validate=True))
    if not isinstance(public_key, rsa.RSAPublicKey) or public_key.key_size < 4096:
        raise ValueError('A 4096-bit or stronger RSA public key is required')
    peer_source = gzip.decompress(base64.b64decode(sys.argv[2], validate=True))
    peer_path = Path('/run/phonebuddy/controlled-peer.py')
    fd = os.open(peer_path, os.O_CREAT | os.O_TRUNC | os.O_WRONLY | os.O_NOFOLLOW, 0o700)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(peer_source)
    subprocess.run(['systemd-run', '--unit', 'phonebuddy-controlled-peer', '--collect',
                    '/usr/bin/python3', '-B', str(peer_path)], check=True,
                   stdout=subprocess.DEVNULL)
    identity = json.loads(Path('/etc/phonebuddy/identity.json').read_text(encoding='utf-8'))
    credentials = json.loads(Path('/var/lib/phonebuddy/credentials.json').read_text(encoding='utf-8'))
    username = f'{int(time.time()) + 900}:controlled'
    turn_password = base64.b64encode(hmac.new(credentials['TURN_SHARED_SECRET'].encode(),
                                              username.encode(), hashlib.sha1).digest()).decode()
    payload = json.dumps({'fqdn': identity['GATEWAY_FQDN'],
                          'password': credentials['WEBRTC_TEST_PASSWORD'],
                          'turnUsername': username, 'turnPassword': turn_password},
                         separators=(',', ':')).encode()
    ciphertext = public_key.encrypt(payload, padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    print('ENCRYPTED_TEST_CREDENTIALS:' + base64.b64encode(ciphertext).decode())


if __name__ == '__main__':
    main()
