"""Run the controlled browser call without exposing credentials in Azure logs."""
import argparse
import base64
import gzip
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(command, **kwargs):
    return subprocess.run(command, check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, **kwargs).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resource-group', required=True)
    parser.add_argument('--vm', required=True)
    args = parser.parse_args()
    if not os.environ.get('PHONEBUDDY_TEST_MODULES'):
        parser.error('PHONEBUDDY_TEST_MODULES must point to the pinned test dependencies')
    try:
        with tempfile.TemporaryDirectory(prefix='phonebuddy-call-') as tmp:
            key = Path(tmp) / 'key.pem'
            run(['openssl', 'genpkey', '-algorithm', 'RSA', '-pkeyopt', 'rsa_keygen_bits:4096',
                 '-out', str(key)])
            key.chmod(0o600)
            public = run(['openssl', 'pkey', '-in', str(key), '-pubout'])
            peer = (ROOT / 'tests/gateway_sip_peer.py').read_bytes()
            prepare = (ROOT / 'tests/gateway_prepare_peer.py').read_text(encoding='utf-8')
            remote = "python3 - \"$1\" \"$2\" <<'PHONEBUDDY_SCRIPT'\n" + prepare + '\nPHONEBUDDY_SCRIPT'
            output = run(['az', 'vm', 'run-command', 'invoke', '--resource-group', args.resource_group,
                          '--name', args.vm, '--command-id', 'RunShellScript', '--scripts', remote,
                          '--parameters', base64.b64encode(public).decode(),
                          base64.b64encode(gzip.compress(peer)).decode(),
                          '--query', 'value[0].message', '-o', 'tsv'])
            match = re.search(rb'ENCRYPTED_TEST_CREDENTIALS:([A-Za-z0-9+/=]+)', output)
            if not match:
                raise ValueError('Gateway did not return encrypted test credentials')
            plaintext = run(['openssl', 'pkeyutl', '-decrypt', '-inkey', str(key),
                             '-pkeyopt', 'rsa_padding_mode:oaep', '-pkeyopt', 'rsa_oaep_md:sha256',
                             '-pkeyopt', 'rsa_mgf1_md:sha256'], input=base64.b64decode(match.group(1)))
            result = run(['node', str(ROOT / 'tests/gateway_call.mjs')], input=plaintext)
            print(result.decode('utf-8').strip())
    except (OSError, ValueError, subprocess.CalledProcessError):
        # Never echo command output: it could contain test credentials.
        raise SystemExit('Controlled gateway verification failed; inspect redacted Azure and gateway diagnostics.')


if __name__ == '__main__':
    main()
