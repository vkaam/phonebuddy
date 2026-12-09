"""Exercise gateway bootstrap without issuing a certificate or starting services."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'infra/gateway'))
import bootstrap  # noqa: E402


class GatewayBootstrapTests(unittest.TestCase):
    def test_credentials_are_private_and_reused(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(bootstrap, 'STATE', Path(tmp) / 'state'):
            first = bootstrap.credentials()
            self.assertEqual(first, bootstrap.credentials())
            self.assertEqual((bootstrap.STATE / 'credentials.json').stat().st_mode & 0o777, 0o600)
            self.assertNotEqual(first['WEBRTC_TEST_PASSWORD'], first['TURN_SHARED_SECRET'])

    def test_failed_certificate_prevents_service_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            identity = root / 'identity.json'
            identity.write_text(json.dumps({
                'GATEWAY_PRIVATE_IP': '10.65.0.4',
                'GATEWAY_PUBLIC_IP': '20.30.40.50',
                'GATEWAY_FQDN': 'media.example.test',
            }), encoding='utf-8')
            with mock.patch.object(bootstrap, 'IDENTITY', identity), \
                 mock.patch.object(bootstrap, 'STATE', root / 'state'), \
                 mock.patch.object(bootstrap, 'RUNTIME', root / 'runtime'), \
                 mock.patch.object(bootstrap.subprocess, 'run',
                                   side_effect=subprocess.CalledProcessError(1, 'certbot')), \
                 mock.patch.object(bootstrap, 'install_file') as install:
                with self.assertRaises(subprocess.CalledProcessError):
                    bootstrap.main()
                install.assert_not_called()


if __name__ == '__main__':
    unittest.main()
