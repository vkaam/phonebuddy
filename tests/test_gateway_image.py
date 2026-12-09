"""The image submitter must not mislabel dirty source or accept mutable versions."""
import sys
import unittest
from unittest import mock

from scripts import gateway_image


class GatewayImageSubmissionTests(unittest.TestCase):
    def arguments(self):
        return ['gateway_image.py', '--resource-group', 'test', '--builder-identity-id', '/identity',
                '--gallery-image-id', '/gallery/image', '--image-version', '1.2.3',
                '--base-version', '24.04.202612030', '--asterisk-version', '1:20.6.0-1',
                '--coturn-version', '4.6.1-1', '--certbot-version', '2.9.0-1',
                '--openssl-version', '3.0.13-1']

    def test_dirty_source_is_never_submitted(self):
        with mock.patch.object(sys, 'argv', self.arguments()), \
             mock.patch.object(gateway_image, 'git', return_value=' M gateway.py'), \
             mock.patch.object(gateway_image.subprocess, 'run') as run, \
             mock.patch('sys.stderr'):
            with self.assertRaises(SystemExit):
                gateway_image.main()
            run.assert_not_called()

    def test_exact_source_revision_is_attached_to_submission(self):
        revision = 'a' * 40
        with mock.patch.object(sys, 'argv', self.arguments()), \
             mock.patch.object(gateway_image, 'git', side_effect=['', revision]), \
             mock.patch.object(gateway_image.subprocess, 'run') as run, \
             mock.patch('builtins.print'):
            gateway_image.main()
        self.assertIn('sourceRevision=' + revision, run.call_args.args[0])


if __name__ == '__main__':
    unittest.main()
