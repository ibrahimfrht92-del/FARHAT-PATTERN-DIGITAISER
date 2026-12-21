"""Validate an exported library in isolation, then switch directories under the desktop lock."""
from contextlib import closing
import json
from pathlib import Path
import re
import shutil
import sqlite3
import uuid
import zipfile
from datetime import datetime

ASSET = re.compile(r"library\.db|[a-f0-9]{64}\.photo|[a-f0-9]{32}(-undistorted)?\.png")


def resume_activation(home):
    pending = home / "restore-ready"
    current = home / "library"
    if not pending.is_dir():
        return None
    previous = None
    if current.exists():
        date = datetime.now().strftime("%Y%m%d-%H%M%S")
        previous = home / f"library-before-restore-{date}-{uuid.uuid4().hex[:8]}"
        current.rename(previous)
    try:
        pending.rename(current)
    except OSError:
        if previous:
            previous.rename(current)
        raise
    return previous


def verify_source(db,record):
    if 'dxf' not in record:
        return
    from hashlib import sha256
    digest=record['dxf']['sha256']
    row=db.execute('SELECT content FROM dxf_sources WHERE digest=?',(digest,)).fetchone()
    if not row or sha256(row[0]).hexdigest()!=digest:
        raise ValueError("Missing or changed DXF source / ملف DXF الأصلي مفقود أو متغير")


def validate_library(directory):
    with closing(sqlite3.connect(f"{(directory / 'library.db').resolve().as_uri()}?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise ValueError("The backup database is damaged. قاعدة بيانات النسخة تالفة.")
        if db.execute("PRAGMA user_version").fetchone()[0] not in (1, 2):
            raise ValueError("Unsupported library version. إصدار المكتبة غير مدعوم.")
        for table in ("config", "original", "history"):
            for value, in db.execute(f"SELECT value FROM {table}"):
                record = json.loads(value)
                if table == "original":
                    verify_source(db,record)
                    from cad_geometry import image_assets
                    if not all((directory / name).is_file() for name in image_assets(record)):
                        raise ValueError("The backup is missing photographs or rectified images.")


def recover_archive(home, source):
    pending = home / "restore-ready"
    stage = home / ("restore-staging-" + uuid.uuid4().hex)
    stage.mkdir(mode=0o700)
    try:
        with zipfile.ZipFile(source) as backup:
            entries = backup.infolist()
            names = {e.filename for e in entries}
            if len(names) != len(entries) or "library.db" not in names or any(not ASSET.fullmatch(e.filename) for e in entries):
                raise ValueError("Choose a Farahat library backup ZIP. اختر نسخة مكتبة فرحات بصيغة ZIP.")
            if sum(e.file_size for e in entries) + 64 * 1024**2 > shutil.disk_usage(home).free:
                raise ValueError("Free more disk space before restoring. حرّر مساحة كافية على القرص.")
            for entry in entries:
                with backup.open(entry) as src, (stage / entry.filename).open("xb") as dst:
                    shutil.copyfileobj(src, dst)
        validate_library(stage)
        stage.rename(pending)
        return resume_activation(home)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
