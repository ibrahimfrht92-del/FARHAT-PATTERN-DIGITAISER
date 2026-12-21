"""Integration check with local Caddy; never install a CA in the OS trust store."""
from pathlib import Path
import json, os, ssl, subprocess, sys, tempfile, time, urllib.request, urllib.error

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
with tempfile.TemporaryDirectory() as tmp:
    os.environ['FARAHAT_DATA']=tmp
    import app
    path=Path(tmp)/'Caddyfile'
    path.write_text('''{
    admin off
    skip_install_trust
    auto_https disable_redirects
}
https://127.0.0.1:8743 {
    bind 127.0.0.1
    tls internal
    reverse_proxy 127.0.0.1:8733
}
''')
    p=subprocess.Popen([sys.argv[1],'run','--config',str(path)],env=dict(os.environ,XDG_CONFIG_HOME=tmp,XDG_DATA_HOME=tmp))
    try:
        qr=app.phone('192.168.1.20',True)
        assert qr['url'].startswith('https://192.168.1.20:8743/capture/#')
        ca=Path(tmp)/'caddy/pki/authorities/local/root.crt'
        for _ in range(60):
            if ca.exists(): break
            time.sleep(.1)
        context=ssl.create_default_context(cafile=str(ca))
        url='https://127.0.0.1:8743/capture/'
        for i in range(30):
            try:
                assert b'Farhat Capture' in urllib.request.urlopen(url,context=context,timeout=2).read()
                break
            except urllib.error.URLError:
                if i==29: raise
                time.sleep(.1)
        key=qr['url'].split('#')[1]
        def denied():
            try: urllib.request.urlopen(url.replace('/capture/','/')+key+'/',context=context)
            except urllib.error.HTTPError: return True
            return False
        assert not denied()
        app.expires=0
        assert denied()
        app.phone('192.168.1.20',True)
        assert denied()
        assert json.load(urllib.request.urlopen(url+'app.webmanifest',context=context))['display']=='standalone'
        print('Trusted TLS, loopback proxy, manifest, QR generation, expiry and renewal OK')
    finally:
        app.stop_mobile()
        p.terminate()
        p.wait(timeout=10)
