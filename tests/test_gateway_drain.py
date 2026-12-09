"""Draining must block new calls before deciding whether an update is safe."""
import unittest
from unittest import mock

from scripts import gateway_drain


class GatewayDrainTests(unittest.TestCase):
    def test_idle_gateway_is_drained_only_after_admission_is_closed(self):
        with mock.patch.object(gateway_drain, 'asterisk', side_effect=[
                'Updated database successfully', 'Value: draining', '0 active channels\n0 active calls']
        ) as command:
            self.assertEqual(gateway_drain.drain(0), {'state': 'drained', 'activeChannels': 0})
        self.assertEqual(command.call_args_list[0].args[0], 'database put phonebuddy admission draining')
        self.assertEqual(command.call_args_list[-1].args[0], 'core show channels count')

    def test_active_call_remains_draining_and_is_not_terminated(self):
        with mock.patch.object(gateway_drain, 'asterisk', side_effect=[
                'Updated database successfully', 'Value: draining', '1 active channel\n1 active call']
        ) as command:
            self.assertEqual(gateway_drain.drain(0), {'state': 'draining', 'activeChannels': 1})
        self.assertFalse(any('hangup' in call.args[0] for call in command.call_args_list))

    def test_unconfirmed_admission_change_never_reports_drained(self):
        with mock.patch.object(gateway_drain, 'asterisk', return_value='Unable to connect'):
            with self.assertRaises(RuntimeError):
                gateway_drain.drain(0)


if __name__ == '__main__':
    unittest.main()
