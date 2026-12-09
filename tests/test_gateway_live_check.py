"""The controlled-call runner must not print credential-bearing failures."""
import io
from pathlib import Path
import subprocess
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gateway_live_check  # noqa: E402


class LiveCheckTests(unittest.TestCase):
    def test_subprocess_failure_does_not_expose_output(self):
        failure = subprocess.CalledProcessError(1, 'test', output=b'private-test-credential')
        with mock.patch.object(sys, 'argv', ['gateway_live_check.py', '--resource-group', 'test', '--vm', 'test']), \
             mock.patch.dict('os.environ', {'PHONEBUDDY_TEST_MODULES': '/tmp/modules'}), \
             mock.patch.object(gateway_live_check, 'run', side_effect=failure), \
             mock.patch('sys.stdout', new_callable=io.StringIO) as stdout:
            with self.assertRaises(SystemExit) as result:
                gateway_live_check.main()
        self.assertNotIn('private-test-credential', str(result.exception))
        self.assertNotIn('private-test-credential', stdout.getvalue())


if __name__ == '__main__':
    unittest.main()
