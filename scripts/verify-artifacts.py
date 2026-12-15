"""Verify the supplied publication snapshot; no model or network access."""
from pathlib import Path
import hashlib
import json
import sys
import zipfile

ROOT = Path(__file__).resolve().parent.parent


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def verify():
    checked = 0
    for line in (ROOT / 'evidence/SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        expected, relative = line.split('  ', 1)
        path = ROOT / relative
        if not path.resolve().is_relative_to(ROOT) or not path.is_file():
            raise ValueError('Missing or unsafe artifact: ' + relative)
        if sha256(path) != expected:
            raise ValueError('SHA-256 mismatch: ' + relative)
        checked += 1
    manifest = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8-sig'))
    archive = ROOT / manifest['deliverables']['codePackage']
    if archive.is_file():
        expected = archive.with_suffix('.zip.sha256').read_text(encoding='utf-8').split()[0]
        if sha256(archive) != expected:
            raise ValueError('Code package SHA-256 mismatch')
        with zipfile.ZipFile(archive) as bundle:
            if bundle.testzip() is not None:
                raise ValueError('Code package CRC mismatch')
    print(f'PASS: {checked} artifact hashes verified; no tests were run.')


if __name__ == '__main__':
    try:
        verify()
    except (ValueError, OSError) as error:
        print('FAIL:', error, file=sys.stderr)
        sys.exit(1)
