"""One-call loopback SIP/RTP echo peer for the controlled gateway exercise.

This process binds only to localhost. It is not a general SIP server and must
only run during the isolated pilot test.
"""
import select
import socket
import time

HOST = '127.0.0.1'
SIP_PORT = 5066
RTP_PORT = 22000


def response(request, status, body=''):
    lines = request.split('\r\n')
    headers = {}
    for line in lines[1:]:
        if not line:
            break
        if ':' in line:
            key, value = line.split(':', 1)
            headers.setdefault(key.lower(), []).append(value.strip())
    for name in ('via', 'from', 'to', 'call-id', 'cseq'):
        if name not in headers:
            raise ValueError(f'Missing SIP {name} header')
    to = headers['to'][0]
    if ';tag=' not in to.lower():
        to += ';tag=phonebuddy-controlled-peer'
    result = [f'SIP/2.0 {status}']
    result.extend(f'Via: {via}' for via in headers['via'])
    result.extend([f'From: {headers["from"][0]}', f'To: {to}',
                   f'Call-ID: {headers["call-id"][0]}', f'CSeq: {headers["cseq"][0]}',
                   f'Contact: <sip:controlled-peer@{HOST}:{SIP_PORT}>'])
    if body:
        result.append('Content-Type: application/sdp')
    result.append(f'Content-Length: {len(body.encode("utf-8"))}')
    return ('\r\n'.join(result) + '\r\n\r\n' + body).encode('utf-8')


def main():
    sdp = ('v=0\r\no=phonebuddy 1 1 IN IP4 127.0.0.1\r\ns=Controlled echo\r\n'
           'c=IN IP4 127.0.0.1\r\nt=0 0\r\nm=audio 22000 RTP/AVP 0\r\n'
           'a=rtpmap:0 PCMU/8000\r\na=sendrecv\r\n')
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sip, \
         socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as rtp:
        sip.bind((HOST, SIP_PORT))
        rtp.bind((HOST, RTP_PORT))
        deadline = time.monotonic() + 180
        packets = 0
        while time.monotonic() < deadline:
            readable, _, _ = select.select([sip, rtp], [], [], 1)
            for sock in readable:
                payload, address = sock.recvfrom(65535)
                if address[0] != HOST:
                    continue
                if sock is rtp:
                    sock.sendto(payload, address)
                    packets += 1
                    continue
                try:
                    request = payload.decode('utf-8')
                    method = request.split(' ', 1)[0]
                    if method == 'INVITE':
                        sip.sendto(response(request, '200 OK', sdp), address)
                    elif method in ('BYE', 'CANCEL', 'OPTIONS'):
                        sip.sendto(response(request, '200 OK'), address)
                        if method == 'BYE':
                            print(f'Controlled SIP call completed; echoed RTP packets: {packets}', flush=True)
                            return
                except (UnicodeDecodeError, ValueError):
                    continue
        raise TimeoutError('Controlled SIP peer did not complete a call')


if __name__ == '__main__':
    main()
