import tempfile,os,unittest,hashlib,time,zipfile
from pathlib import Path
tmp=tempfile.TemporaryDirectory()
os.environ['FARAHAT_DATA']=tmp.name
import app
from app import db
class Workflow(unittest.TestCase):
    def setUp(self):
        self.local=app.app.test_client()
        self.mobile=app.mobile.test_client()
        self.data=Path('tests/sample.png').read_bytes()
        self.headers={'X-Digest':hashlib.sha256(self.data).hexdigest(),'X-Farahat':'1'}
    def api(self,k,d):
        return self.local.post('/api/'+k,json=d,headers=self.headers)
    def test_phone(self):
        app.token='secure'
        app.expires=time.time()+60
        with self.mobile.get('/secure/') as response: self.assertEqual(response.status_code,200)
        for path in ['/secure/library.db','/secure/../backup','/api/list','/jobs','/other/']:
            self.assertGreaterEqual(self.mobile.get(path,follow_redirects=True).status_code,400)
        result=self.mobile.post('/secure/',data=self.data,headers=self.headers)
        self.assertEqual(result.status_code,200)
        j=app.jobs[result.json['job']]
        for _ in range(200):
            if j['state'] in ('done','error'):break
            time.sleep(.05)
        self.assertEqual(j['state'],'done',j)
        self.assertEqual(len(j['ids']),5)
        key=j['ids'][0]
        self.assertEqual((db.root/j['source']).read_bytes(),self.data)
        a=self.api('get',dict(id=key)).json
        a['name']='باترون';a['raw']=[]
        self.assertEqual(self.api('save',a).json['version'],2)
        self.assertTrue(db.get(key)['raw'])
        self.assertNotEqual(db.get(key,1)['name'],db.get(key)['name'])
        self.assertEqual(db.versions(key),[2,1])
        self.assertEqual(self.local.get('/export/dxf?id='+key).status_code,400)
        self.assertEqual(self.api('confirm',dict(id=key,total=6,separate=True)).status_code,400)
        self.assertEqual(self.api('confirm',dict(id=key,total=5,separate=True)).status_code,200)
        for fmt in ('pdf','svg','dxf','json','png'):
            r=self.local.get('/export/'+fmt+'?id='+key)
            self.assertEqual(r.status_code,200)
            r.close()
        db.restore(db.backup(),db.root/'recovered')
        self.assertTrue((db.root/'recovered'/j['source']).is_file())
        app.expires=0
        self.assertGreaterEqual(self.mobile.get('/secure/').status_code,400)
    def test_security(self):
        self.assertGreaterEqual(self.local.get('/',headers={'Host':'outside.org'}).status_code,400)
        self.assertGreaterEqual(self.local.post('/api/list',json={}).status_code,400)
        self.assertEqual(self.local.post('/upload',data=b'bad',headers=self.headers).status_code,400)
        self.headers['X-Digest']=hashlib.sha256(b'bad').hexdigest()
        self.assertEqual(self.local.post('/upload',data=b'bad',headers=self.headers).status_code,400)
        path=db.root/'bad.zip'
        with zipfile.ZipFile(path,'w') as z:
            z.writestr('../outside','');z.writestr('library.db','')
        with self.assertRaises(ValueError): db.restore(path,db.root/'fail')
