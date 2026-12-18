"""Assemble the verified desktop artifacts, source and catalog into a candidate."""
from hashlib import file_digest
from pathlib import Path
import argparse
import shutil
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / 'VERSION').read_text(encoding='ascii').strip()
WINDOWS = 'Farahat-Pattern-Digitizer-Setup-x64.exe'
LINUX = f'farahat-pattern-digitizer_{VERSION}_amd64.deb'


def sha256(file):
    with file.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def extract_verified(path, name, output):
    destination = output / name
    temporary = destination.with_suffix('.tmp')
    try:
        with ZipFile(path) as archive:
            checksums = dict(line.split(maxsplit=1)[::-1]
                             for line in archive.read('releases/SHA256SUMS').decode('ascii').splitlines() if line)
            with archive.open('releases/' + name) as source, temporary.open('wb') as target:
                shutil.copyfileobj(source, target)
        if sha256(temporary) != checksums.get(name):
            raise ValueError(f'SHA-256 mismatch for {name}')
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    return destination


def main():
    parser = argparse.ArgumentParser()
    for label in ('windows', 'linux', 'evidence', 'output'):
        parser.add_argument(label, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    windows = extract_verified(args.windows, WINDOWS, output)
    linux = extract_verified(args.linux, LINUX, output)
    source = output / f'farahat-pattern-digitizer-v{VERSION}-source.zip'
    subprocess.run(['git', 'archive', '--format=zip', f'--output={source}',
                    f'--prefix=farahat-pattern-digitizer-v{VERSION}/', 'HEAD'], cwd=ROOT, check=True)
    evidence = output / f'farahat-pattern-digitizer-v{VERSION}-evidence.zip'
    with ZipFile(evidence, 'w', compression=ZIP_DEFLATED) as archive:
        for document in sorted(args.evidence.rglob('*')):
            if document.is_file():
                archive.write(document, document.relative_to(args.evidence))
        archive.write(ROOT / 'docs/desktop-v130-acceptance.md', 'desktop-v130-acceptance.md')
    for bundle in (source, evidence):
        with ZipFile(bundle) as archive:
            if archive.testzip():
                raise ValueError(f'Corrupt bundle: {bundle}')
    lines = ''.join(f'{sha256(file)}  {file.name}\n' for file in (windows,linux,source,evidence))
    (output / f'SHA256SUMS-v{VERSION}.txt').write_text(lines, encoding='ascii')
    print(lines, end='')


if __name__ == '__main__':
    main()
