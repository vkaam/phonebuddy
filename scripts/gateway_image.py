"""Submit a source-bound gateway image template from a clean checkout."""
import argparse
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.run(['git', *args], cwd=ROOT, check=True, text=True,
                          capture_output=True).stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resource-group', required=True)
    parser.add_argument('--builder-identity-id', required=True)
    parser.add_argument('--gallery-image-id', required=True)
    parser.add_argument('--image-version', required=True)
    parser.add_argument('--base-version', required=True)
    parser.add_argument('--asterisk-version', required=True)
    parser.add_argument('--coturn-version', required=True)
    parser.add_argument('--certbot-version', required=True)
    parser.add_argument('--openssl-version', required=True)
    parser.add_argument('--builder-vm-size', default='Standard_B2ms')
    parser.add_argument('--location', help='Azure region for the build and image replica')
    args = parser.parse_args()
    if git('status', '--porcelain', '--untracked-files=normal'):
        parser.error('the checkout must be clean so the image matches its source revision')
    revision = git('rev-parse', 'HEAD')
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        parser.error('a full source commit SHA is required')
    if not re.fullmatch(r'\d+\.\d+\.\d+', args.image_version):
        parser.error('image version must be major.minor.patch')
    if not re.fullmatch(r'\d+\.\d+\.\d+', args.base_version):
        parser.error('base image version must be an exact marketplace version')
    for version in (args.asterisk_version, args.coturn_version,
                    args.certbot_version, args.openssl_version):
        if not re.fullmatch(r'[A-Za-z0-9.+:~_-]+', version) or version.lower() == 'latest':
            parser.error('each package must have an exact version')
    parameters = {
        'builderIdentityId': args.builder_identity_id,
        'galleryImageId': args.gallery_image_id,
        'imageVersion': args.image_version,
        'baseImageVersion': args.base_version,
        'sourceRevision': revision,
        'asteriskVersion': args.asterisk_version,
        'coturnVersion': args.coturn_version,
        'certbotVersion': args.certbot_version,
        'opensslVersion': args.openssl_version,
        'builderVmSize': args.builder_vm_size,
    }
    if args.location:
        parameters['location'] = args.location
    subprocess.run(['az', 'deployment', 'group', 'create', '--resource-group', args.resource_group,
                    '--name', 'gateway-image-template', '--template-file',
                    str(ROOT / 'infra/gateway/image-builder.bicep'), '--parameters',
                    *(f'{key}={value}' for key, value in parameters.items())], cwd=ROOT, check=True)
    print(f'Image template submitted for source {revision}; invoke its build and retain the run output.')


if __name__ == '__main__':
    main()
