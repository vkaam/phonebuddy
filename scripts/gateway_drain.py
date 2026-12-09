"""Stop admitting controlled calls and wait for active channels to drain."""
import argparse
import json
import re
import subprocess
import time


def asterisk(command):
    result = subprocess.run(['/usr/sbin/asterisk', '-rx', command], check=True,
                            capture_output=True, text=True)
    return result.stdout.strip()


def set_admission(value):
    output = asterisk(f'database put phonebuddy admission {value}')
    if 'Updated database successfully' not in output:
        raise RuntimeError('Asterisk did not confirm the admission change')
    if asterisk('database get phonebuddy admission') != f'Value: {value}':
        raise RuntimeError('Asterisk admission state did not read back')


def active_channels():
    output = asterisk('core show channels count')
    match = re.search(r'(?m)^(\d+) active channels?\s*$', output)
    if not match:
        raise RuntimeError('Could not establish the active channel count')
    return int(match.group(1))


def drain(timeout):
    set_admission('draining')
    deadline = time.monotonic() + timeout
    while True:
        count = active_channels()
        if count == 0:
            return {'state': 'drained', 'activeChannels': 0}
        if time.monotonic() >= deadline:
            return {'state': 'draining', 'activeChannels': count}
        time.sleep(min(2, max(0, deadline - time.monotonic())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('drain', 'resume'))
    parser.add_argument('--timeout', type=int, default=0, help='seconds to wait for active channels')
    args = parser.parse_args()
    if not 0 <= args.timeout <= 3600:
        parser.error('timeout must be between 0 and 3600 seconds')
    try:
        if args.action == 'resume':
            set_admission('open')
            result = {'state': 'open'}
        else:
            result = drain(args.timeout)
        print(json.dumps(result))
        return 2 if result['state'] == 'draining' else 0
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(json.dumps({'state': 'error', 'error': str(error)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
