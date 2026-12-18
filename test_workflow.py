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
    def test_legacy_and_invalidation(self):
        import json
        rings=[[[0,0],[60,0],[60,40],[0,40]]]
        a=dict(name='V1',meta={},version=1,archived=False,modified=0,rings=rings,lines=[],
               reviewed=True,tolerance=1,metrics={'status':'dimensions_passed'},
               physical={'width':60,'height':40,'limit':1})
        key='e'*32
        original=dict(id=key,job='d'*32,raw=rings,created=0,
                      source=self.headers['X-Digest']+'.photo',calibration=dict(board=app.default))
        (db.root/original['source']).write_bytes(self.data)
        (db.root/(original['job']+'.png')).write_bytes(self.data)
        with db.transaction() as c:
            c.execute('INSERT INTO original VALUES (?,?)',(key,json.dumps(original)))
            c.execute('INSERT INTO history VALUES (?,?,?,?)',(key,1,json.dumps(a),'{}'))
        doc=db.get(key)
        self.assertEqual(doc['metrics']['validation']['full'],'pending')
        self.assertTrue(doc['metrics']['validation']['dimensions'])
        doc['rings'][0][0]=[1,1]
        db.save(doc)
        self.assertEqual(db.get(key)['physical'],{})
        self.assertFalse(db.get(key)['reviewed'])
        self.assertEqual(db.get(key,1)['rings'],rings)
        with self.assertRaises(ValueError):db.save({'id':key,'calibration':{}})
    def test_invalidating_native_edits(self):
        from curves import line_nodes
        rings=[[[100,100],[150,100],[150,200],[100,200]]]
        a=dict(extracted=rings,refinement_mm=0,refined=False,repair=None,raw=rings,
               rings=rings,paths=[line_nodes(rings[0])],tolerance=1)
        name=self.headers['X-Digest']+'.photo'
        (db.root/name).write_bytes(self.data)
        job='c'*32
        (db.root/(job+'.png')).write_bytes(self.data)
        key=db.create([a],dict(board=app.default),name,job,db.settings())[0]
        d=db.get(key)
        d.update(reviewed=True,physical=dict(width=50,height=100,limit=1))
        self.assertTrue(db.save(d)['metrics']['validation']['dimensions'])
        d['paths'][0][0].update(k='C',c=[105,90],d=[145,90])
        db.save(d)
        self.assertEqual(db.get(key)['metrics']['validation']['full'],'pending')
        self.assertEqual(db.get(key)['physical'],{})
        self.assertFalse(db.get(key)['reviewed'])
        self.assertTrue(db.get(key,2)['reviewed'])
        self.assertEqual(db.get(key)['raw'],rings)
