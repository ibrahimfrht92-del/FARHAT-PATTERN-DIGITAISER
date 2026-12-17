"""Isolated loopback listeners for automated tests only."""
import os,sys,time,tempfile,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
with tempfile.TemporaryDirectory() as data:
    os.environ['FARAHAT_DATA']=data
    import app
    from waitress import create_server
    app.token='test-only'
    app.expires=time.time()+180
    a=create_server(app.app,host='127.0.0.1',port=18731)
    b=create_server(app.mobile,host='127.0.0.1',port=18732)
    for s in (a,b): threading.Thread(target=s.run,daemon=True).start()
    print('ready',flush=True)
    sys.stdin.readline()
