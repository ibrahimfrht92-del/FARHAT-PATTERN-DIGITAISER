"""Build the native distribution from the pinned application environment."""
import argparse
import os
from pathlib import Path
import shutil
import struct
import sys

from PyInstaller.__main__ import run

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / ".build")
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 12) or struct.calcsize("P") != 8:
        raise SystemExit("Build with 64-bit CPython 3.12")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    os.chdir(ROOT)
    options = [
        "--noconfirm", "--clean", "--onedir", "--noupx", "--name=FarahatPatternDigitizer",
        f"--distpath={output / 'dist'}", f"--workpath={output / 'work'}", f"--specpath={output}",
        f"--add-data={ROOT / 'web'}:web", f"--add-data={ROOT / 'tests/sample.png'}:tests",
        f"--add-data={ROOT / 'VERSION'}:.",
        "--collect-data=reportlab", "--collect-data=ezdxf",
        "--copy-metadata=flask", "--copy-metadata=waitress", str(ROOT / "desktop.py"),
    ]
    if sys.platform == "win32":
        options[0:0] = ["--windowed", f"--icon={ROOT / 'packaging/icon.ico'}"]
    else:
        options[0:0] = ["--exclude-module=tkinter"]
    run(options)
    bundled = output / "dist" / "FarahatPatternDigitizer" / "licenses"
    bundled.mkdir(exist_ok=True)
    shutil.copy(ROOT / "LICENSE", bundled / "Farahat-LICENSE")
    shutil.copy(ROOT / "packaging" / "licenses.md", bundled / "manifest.md")
    # Redistribute license notices available in the wheel's installed metadata.
    import importlib.metadata
    for requirement in (ROOT / "requirements.txt").read_text().splitlines():
        if "==" not in requirement:
            continue
        name = requirement.split("==")[0]
        try:
            dist = importlib.metadata.distribution(name)
        except importlib.metadata.PackageNotFoundError:
            continue
        for file in dist.files or ():
            if ".dist-info" in str(file) and ("license" in str(file).lower() or file.name == "METADATA"):
                target = bundled / name / Path(*file.parts[1:])
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(dist.locate_file(file), target)
    for base in (Path(sys.base_prefix), Path(sys.base_prefix) / "share" / "doc"):
        for name in ("LICENSE.txt", "LICENSE", "python3.12/copyright"):
            path = base / name
            if path.is_file():
                shutil.copy(path, bundled / "Python-LICENSE")
                return


if __name__ == "__main__":
    main()
