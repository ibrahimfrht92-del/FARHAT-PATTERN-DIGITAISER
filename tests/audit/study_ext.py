import os,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
with tempfile.TemporaryDirectory() as t:
    home=Path(t)
    os.environ['FARAHAT_DATA']=str(home/'library')
    import app
    from desktop_recovery import recover_archive
    client=app.app.test_client()
    def post(action,d):
        return client.post('/api/'+action,json=d,headers={'X-Farahat':'1'})
    key=app.db.create_manual([dict(k='L',p=p) for p in [[0,0],[30,0],[30,20],[0,20]]],'Chair')['id']
    app.db.save(dict(id=key,reviewed=True))
    d=dict(name='Chair',refs=[dict(id=key,version=2)],stockRings=[],width=100,length=200,machine=90,
           rows=[],gap=5,margin=10,allowances=False,auto=True)
    sid=post('save-study',d).json
    snapshot=post('open-study',sid).json['snapshot']
    assert snapshot['rows'][0]['x']==10
    from vector_io import read_ascii
    cut,=read_ascii(post('layout-file',dict(sid,format='dxf')).data.decode())
    assert cut['closed'] and cut['layer']=='CUT' and min(x[0] for x in cut['points'])==10
    bad=post('save-study',dict(d,auto=False)).json
    assert post('layout-file',dict(bad,format='pdf')).status_code==400
    archive=app.db.backup()
    app.db.save(dict(id=key,name='Changed'))
    assert post('layout-study',snapshot).status_code==400
    assert post('layout-file',dict(sid,format='svg')).status_code==400
    recover_archive(home,archive)
    assert post('open-study',sid).json['snapshot']==snapshot
    assert post('layout-study',snapshot).json['valid']
    print('PASS stale study rejected and restored project revalidated')
