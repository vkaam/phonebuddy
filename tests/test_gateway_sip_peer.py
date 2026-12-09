"""The controlled peer preserves dialog identifiers and rejects malformed SIP."""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gateway_sip_peer import response  # noqa: E402


class ControlledPeerTests(unittest.TestCase):
    def test_response_preserves_transaction_and_reports_sdp_size(self):
        request = ('INVITE sip:peer@127.0.0.1 SIP/2.0\r\n'
                   'Via: SIP/2.0/UDP 127.0.0.1;branch=z9hG4bK-1\r\n'
                   'From: <sip:gateway@localhost>;tag=client\r\n'
                   'To: <sip:peer@localhost>\r\n'
                   'Call-ID: controlled-call\r\nCSeq: 1 INVITE\r\n\r\n')
        result = response(request, '200 OK', 'v=0\r\n').decode()
        self.assertIn('branch=z9hG4bK-1', result)
        self.assertIn('Call-ID: controlled-call', result)
        self.assertIn('To: <sip:peer@localhost>;tag=phonebuddy-controlled-peer', result)
        self.assertIn('Content-Length: 5\r\n\r\nv=0\r\n', result)

    def test_missing_dialog_headers_are_rejected(self):
        with self.assertRaises(ValueError):
            response('INVITE sip:peer SIP/2.0\r\n\r\n', '200 OK')


if __name__ == '__main__':
    unittest.main()
