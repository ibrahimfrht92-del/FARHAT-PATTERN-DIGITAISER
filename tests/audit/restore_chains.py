"""Local-only full SQLite backup and desktop activation of two DXF references."""
import io
import os
import sys
import tempfile
from pathlib import Path

import ezdxf

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from desktop_recovery import recover_archive

with tempfile.TemporaryDirectory() as temp:
    home=Path(temp)
    os.environ['FARAHAT_DATA']=str(home/'library')
    import app
    client=app.app.test_client()
    doc=ezdxf.new('R2010',units=4)
    doc.modelspace().add_polyline2d([(0,0),(100,0),(100,80),(0,80)],close=True,dxfattribs={'layer':'CUT'})
    doc.modelspace().add_circle((20,30),5,dxfattribs={'layer':'HOLE'})
    dest=io.StringIO()
    doc.write(dest)
    body=dict(text=dest.getvalue())
    def post(action,data):
        res=client.post('/api/'+action,json=data,headers={'X-Farahat':'1'})
        assert res.status_code==200,res.data
        return res.json
    preview=post('dxf-preview',body)
    keys=[post('dxf-import',dict(body,proof=preview['proof'],confirmed=True,name=name))['id']
          for name in ('Side','Back')]
    refs=[dict(id=key,version=1,edge=3,count=2,reverse=bool(i)) for i,key in enumerate(keys)]
    pair=post('seam-pair',dict(refs=refs,code='T1',save=True,distance=30,tolerance=.1,ease=0))
    assert pair['refs'][0]['point']==[0,-50] and pair['refs'][1]['point']==[70,0]
    archive=app.db.backup()
    app.db.save(dict(id=keys[1],name='Changed'))
    assert post('seam-pair',dict(refs=refs,history=True))['records'][0]['stale']
    prior=recover_archive(home,archive)
    assert (prior/'library.db').is_file()
    assert not post('seam-pair',dict(refs=refs,history=True))['records'][0]['stale']
    for key in keys:
        restored=app.db.get(key)
        assert restored['assembly_marks'][0]['count']==2
        assert restored['paths']==preview['paths']
        assert client.get('/original-dxf/'+key).data==body['text'].encode()
    print('PASS desktop activation, old library retained, two DXF sources, hole arcs, seam chain across index zero')
    with app.db.transaction() as db:
        db.execute("UPDATE dxf_sources SET content=x'00'")
    try:
        recover_archive(home,app.db.backup())
    except ValueError as e:
        assert 'DXF' in str(e)
    else:
        raise AssertionError('damaged source accepted')
    print('PASS corrupted DXF rejected before activation')
