"""Run from repo root with the F02a commit available."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path.cwd()))
with tempfile.TemporaryDirectory() as root:
    os.environ['FARAHAT_DATA']=root
    old=Path(root)/'baseline.py'
    old.write_bytes(subprocess.check_output(['git','show','aba17e9:library.py']))
    script="""
import sys
sys.path.insert(0,sys.argv[1])
from baseline import *
nodes=[dict(k='L',p=p) for p in [[0,0],[45,0],[45,65],[0,65]]]
key=create_manual(nodes,'اختبار')['id']
save(dict(id=key,name='Seat cover',meta=dict(model='Example')))
print(pack([get(key),get(key,1),versions(key)]))
"""
    data=json.loads(subprocess.check_output([sys.executable,'-c',script,root]))
    import library as lib
    key=data[0]['id']
    assert [lib.get(key),lib.get(key,1),lib.versions(key)]==data
    print('PASS opening F02a SQLite from aba17e9, entire two revisions and metadata unchanged')
