"""Exercise a V1.3.1 backup against desktop activation using real assets."""
from hashlib import sha256
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from desktop_recovery import recover_archive, resume_activation


def main():
    baseline = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(dir=Path("/dev/shm").resolve()) as temp:
        home = Path(temp)
        prior_source = home / "old"
        script = """
import json, time, hashlib
from pathlib import Path
import app
source=Path('tests/sample.png').read_bytes()
digest=hashlib.sha256(source).hexdigest()
client=app.app.test_client()
response=client.post('/upload', data=source, headers={'X-Farahat':'1','X-Digest':digest})
job=app.jobs[response.json['job']]
for _ in range(300):
    if job['state'] in ('done','error'): break
    time.sleep(.05)
assert job['state']=='done', job
part=job['ids'][0]
app.db.save({'id':part,'name':'ترحيل 1.3.1'})
profile={'name':'Historical Profile'}
prefs=app.db.settings()
prefs['profiles']=[profile]
app.db.settings(prefs)
print(part)
app.db.backup()
"""
        process = subprocess.run([sys.executable, "-c", script], cwd=baseline, check=True,
                                 stdout=subprocess.PIPE, text=True,
                                 env=dict(os.environ, FARAHAT_DATA=str(prior_source)))
        key = process.stdout.strip()
        current = home / "library"
        current.mkdir()
        (current / "preservation-marker").write_text("existing")
        backup = prior_source / "backup.zip"
        snapshot = recover_archive(home, backup)
        assert (snapshot / "preservation-marker").read_text() == "existing"
        assert not (current / "preservation-marker").exists()
        assert not (home / "restore-ready").exists() and resume_activation(home) is None
        assert (current / "library.db").read_bytes() == (prior_source / "library.db").read_bytes()
        for item in prior_source.glob("*.photo"):
            assert sha256(item.read_bytes()).digest() == sha256((current / item.name).read_bytes()).digest()
        with sqlite3.connect(current / "library.db") as db:
            rows = db.execute("SELECT value FROM history WHERE id=? ORDER BY version", (key,)).fetchall()
            assert len(rows) == 2 and "ترحيل 1.3.1" in rows[1][0]
            assert "Historical Profile" in db.execute("SELECT value FROM config").fetchone()[0]
        from zipfile import ZipFile
        damaged = home / "bad.zip"
        with ZipFile(damaged, "w") as z:
            z.writestr("library.db", b"corrupt")
        try:
            recover_archive(home, damaged)
        except sqlite3.DatabaseError:
            pass
        else:
            raise AssertionError("Corrupt library was accepted")
        assert (current / "library.db").read_bytes() == (prior_source / "library.db").read_bytes()
        print("V1.3.1 backup restored. Original photo bytes, calibration settings and both pattern revisions verified.")
        print("Existing library retained in a dated folder. Damaged backup left active library intact.")


if __name__ == "__main__":
    main()
