"""Check old backup bytes, optional construction data, and manual backup recovery."""
from contextlib import closing
from hashlib import sha256
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

from desktop_recovery import recover_archive

CREATE_RELEASE_BACKUP = """
from pathlib import Path
import time
import app
data=Path('tests/sample.png').read_bytes()
from hashlib import sha256
digest=sha256(data).hexdigest()
r=app.app.test_client().post('/upload',data=data,headers={'X-Digest':digest,'X-Farahat':'1'})
job=app.jobs[r.json['job']]
for attempt in range(300):
    if job['state'] in ('done','error'): break
    time.sleep(.05)
assert job['state']=='done',job
part=job['ids'][0]
app.db.save({'id':part,'name':'V1.2 saved pattern'})
app.db.backup()
print(part)
"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(baseline, work):
    legacy=work/'legacy'
    key=subprocess.check_output([sys.executable,'-c',CREATE_RELEASE_BACKUP],cwd=baseline,
                                env=dict(os.environ,FARAHAT_DATA=str(legacy)),text=True).strip()
    original_hash=digest(legacy/'library.db')
    home=work/'desktop'
    home.mkdir()
    recover_archive(home,legacy/'backup.zip')
    current=home/'library'
    assert digest(current/'library.db')==original_hash
    os.environ['FARAHAT_DATA']=str(current)
    import app
    db=app.db
    version=db.get(key)['version']
    original=db.get(key)
    assert original['name']=='V1.2 saved pattern' and 'construction' not in original
    mark={
        'id':uuid4().hex,'closed':False,'layer':'CONSTRUCTION',
        'nodes':[{'k':'L','p':[100,75]},{'k':'L','p':[120,85]}],
    }
    db.save({'id':key,'expected_version':version,'construction':[mark]})
    updated=db.get(key)
    assert updated['version']==version+1 and updated['construction']==[mark]
    assert db.get(key,version)==original
    for field in ('source','job','raw','extracted','calibration','paths','rings'):
        assert updated[field]==original[field],field
    for name in (original['source'],original['job']+'.png'):
        assert digest(current/name)==digest(legacy/name),name
    assert digest(legacy/'library.db')==original_hash
    print('PASS V1.2.0 backup restored without rewriting; original photos, references and old revision survive a construction edit')

    test_client=app.app.test_client()
    assert test_client.get(f'/export/dxf?id={key}').status_code==400
    box=[{'k':'L','p':p} for p in [[0,0],[100,0],[100,50],[0,50]]]
    manual_key=db.create_manual(box,'Manual test')['id']
    db.save({'id':manual_key,'reviewed':True,'physical':{'protocol':True,'record':'untrusted'}})
    manual=db.get(manual_key)
    assert manual['physical']=={} and manual['metrics']['validation']['full']=='pending'
    revision=manual['version']
    try:
        db.save({'id':manual_key,'construction':[mark,mark]})
    except ValueError:
        pass
    else:
        raise AssertionError('Duplicate construction ID accepted')
    assert db.get(manual_key)['version']==revision
    db.save({'id':manual_key,'construction':[mark]})
    assert not db.get(manual_key)['reviewed']
    assert test_client.get(f'/export/dxf?id={manual_key}').status_code==400
    backup=db.backup()
    restored=work/'restored'
    restored.mkdir()
    recover_archive(restored,backup)
    with closing(sqlite3.connect(restored/'library'/'library.db')) as conn:
        assert conn.execute('SELECT COUNT(*) FROM original').fetchone()[0]==6
        assert conn.execute('PRAGMA integrity_check').fetchone()==('ok',)
    assert digest(restored/'library'/'library.db')==digest(current/'library.db')
    print('PASS manual records and photos restore together; invalid construction is atomic and export review is enforced')


if __name__=='__main__':
    scratch=Path(os.getenv('FARAHAT_EVIDENCE_SCRATCH','.build')).resolve()
    with TemporaryDirectory(prefix='phase-d-',dir=scratch) as temporary:
        verify(Path(sys.argv[1]).resolve(),Path(temporary))
