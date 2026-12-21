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
