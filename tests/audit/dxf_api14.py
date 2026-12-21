"""Test the loopback preview endpoint in an isolated library."""
import os
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from test_dxf_import import document, shape, text, RECT

with tempfile.TemporaryDirectory() as temp:
    os.environ["FARAHAT_DATA"]=temp
    import app
    client=app.app.test_client()
    headers={"X-Farahat":"1"}
    before=app.db.listing()
    doc=document()
    shape(doc,RECT)
    body={"text":text(doc)}
    response=client.post("/api/dxf-preview",json=body,headers=headers)
    assert response.status_code==200,response.get_data(as_text=True)
    out=response.json
    assert out["width"]==100 and out["height"]==50 and out["preview_only"]
    assert client.post("/api/dxf-preview",json={**body,"unit":"cm"},headers=headers).status_code==400
    assert client.post("/api/dxf-preview",json=body).status_code!=200
    assert app.db.listing()==before
    print("PASS isolated loopback endpoint: preview, unit rejection, header check, no library writes")
    approved=dict(body,proof=out['proof'],confirmed=True,name='Import')
    for change in [dict(confirmed=False),dict(hole_layer='OTHER'),dict(text=body['text']+'\n')]:
        assert client.post('/api/dxf-import',json={**approved,**change},headers=headers).status_code==400
    assert app.db.listing()==before
    saved=client.post('/api/dxf-import',json=dict(approved,reviewed=True,paths=[]),headers=headers)
    key=saved.json['id']
    part=app.db.get(key)
    assert part['paths']==out['paths'] and not part['reviewed']
    assert client.get('/original-dxf/'+key).data==body['text'].encode()
    try:
        app.check_export(part,'dxf')
    except ValueError as exc:
        assert 'Review' in str(exc)
    else:
        raise AssertionError('Unreviewed export')
    print('PASS confirmation, stale inputs, server geometry, source bytes, export gate')
    import sqlite3
    duplicate=app.db.duplicate(key)
    assert client.get('/original-dxf/'+duplicate['id']).data==body['text'].encode()
    dest=Path(temp)/'restore'
    app.db.restore(app.db.backup(),dest)
    with sqlite3.connect(dest/'library.db') as restored:
        assert restored.execute('SELECT content FROM dxf_sources').fetchall()==[(body['text'].encode(),)]
        assert restored.execute('SELECT count(*) FROM original').fetchone()[0]==2
    print('PASS duplicate provenance and restored SQLite DXF source deduplication')
