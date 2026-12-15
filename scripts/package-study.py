"""Build an allowlisted submission package, excluding local dependencies/history."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parent.parent
TOP = ['.gitignore', '.gitattributes', 'README.md', 'SOURCES.md', 'manifest.json',
       'package.json', 'biome.json', 'replay.ps1', 'run-personal.cmd']
FOLDERS = ['tests', 'scripts', 'fixtures', 'trace', 'patch', 'report', 'evidence']
TEXT = {'.json', '.txt', '.md', '.ps1', '.cmd', '.py', '.ts', '.log', '.patch'}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files():
    result = [ROOT / name for name in TOP]
    for folder in FOLDERS:
        result.extend(path for path in (ROOT / folder).rglob('*')
                      if path.is_file() and '__pycache__' not in path.parts
                      and path.suffix != '.pyc')
    manifest = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8-sig'))
    result.append(ROOT / manifest['deliverables']['report'])
    return sorted(set(result), key=lambda path: path.relative_to(ROOT).as_posix())


def sanitize(path):
    if path.suffix not in TEXT:
        return
    text = path.read_text(encoding='utf-8-sig')
    # Published runtime logs preserve events/assertions/exit codes. Only local paths
    # and terminal color escapes are replaced; personal names/IDs are intentional.
    original = text
    if path.is_relative_to(ROOT / 'evidence'):
        variants = [str(ROOT), str(ROOT).replace('\\', '\\\\'), ROOT.as_posix()]
        sibling = ROOT.parent / 'L6-agent-study'
        variants.extend([str(sibling), str(sibling).replace('\\', '\\\\'), sibling.as_posix()])
        for prefix in sorted(variants, key=len, reverse=True):
            text = text.replace(prefix, '<STUDY_ROOT>')
        # The student's saved console log contains a garbled non-ASCII folder
        # name. Match its known root marker rather than rewriting test output.
        text = re.sub(r'C:/Users/[^/\r\n]+/Documents/[^\r\n]*?L6-agent-study', '<STUDY_ROOT>', text)
        text = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', text)
    if text != original:
        path.write_text(text, encoding='utf-8', newline='\n')


def main():
    manifest = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8-sig'))
    for path in files():
        sanitize(path)
    delivery = ROOT / 'evidence/delivery-manifest.json'
    metadata = {
        'format': 1, 'archiveRoot': 'L6-P188-GitHub',
        'dialogueIncluded': False,
        'included': TOP + FOLDERS + [manifest['deliverables']['report']],
        'excluded': ['.git', 'vendor', '.runtime', 'node_modules', 'tmp',
                     'private dialogue records', 'course slide extracts', 'old reports and packages'],
        'redactions': ['workspace absolute prefix -> <STUDY_ROOT> in runtime logs',
                       'terminal ANSI color sequences removed'],
        'qualityNote': 'personal-local.log retains the original console encoding corruption; numeric test summary is readable.',
        'limits': 'Dependency installation needs network; no clean-machine installation claim.'
    }
    delivery.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    checksum = ROOT / 'evidence/SHA256SUMS.txt'
    payload = [path for path in files() if path != checksum]
    checksum.write_text(''.join(f'{sha256(path)}  {path.relative_to(ROOT).as_posix()}\n'
                                for path in payload), encoding='utf-8')
    archive = ROOT / manifest['deliverables']['codePackage']
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
        for path in files():
            bundle.write(path, 'L6-P188-GitHub/' + path.relative_to(ROOT).as_posix())
    archive.with_suffix('.zip.sha256').write_text(sha256(archive) + '  ' + archive.name + '\n', encoding='utf-8')
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.testzip() is None
    print(f'Packaged {len(files())} files: {archive.name} ({archive.stat().st_size} bytes)')


if __name__ == '__main__':
    main()
