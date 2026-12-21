import sqlite3,json,os,uuid,zipfile,time,threading
from pathlib import Path
from contextlib import closing, contextmanager
from calibration import default,corners
from geometry import evaluate,polygon
root=Path(os.environ.get('FARAHAT_DATA','storage')).resolve()
root.mkdir(parents=True,exist_ok=True)
mutex=threading.RLock()

@contextmanager
def transaction():
    with mutex:
        con=sqlite3.connect(root/'library.db')
        try:
            with con: yield con
        finally: con.close()

with transaction() as c:
    c.executescript('''
    CREATE TABLE IF NOT EXISTS config (id INTEGER PRIMARY KEY,value TEXT);
    CREATE TABLE IF NOT EXISTS original (id TEXT PRIMARY KEY,value TEXT);
    CREATE TABLE IF NOT EXISTS history (id TEXT,version INTEGER,value TEXT,summary TEXT,PRIMARY KEY(id,version));
    CREATE TABLE IF NOT EXISTS studies (id TEXT PRIMARY KEY,name TEXT,created REAL,body TEXT);
    CREATE TABLE IF NOT EXISTS seam_pairs (a TEXT,b TEXT,id TEXT PRIMARY KEY,value TEXT);
    CREATE TABLE IF NOT EXISTS dxf_sources (digest TEXT PRIMARY KEY, content BLOB NOT NULL);
    CREATE TABLE IF NOT EXISTS counts (job TEXT PRIMARY KEY, total INTEGER, checked REAL);
    PRAGMA user_version=2;
    ''')

def pack(d): return json.dumps(d,allow_nan=False,ensure_ascii=False)

def settings(d=None):
    with transaction() as c:
        if d:
            corners(d['board'])
            if not 110<=d['threshold']<=245 or not 0<=d['t']<=5: raise ValueError('Threshold 110–245, tolerance 0–5')
            c.execute('REPLACE INTO config VALUES (1,?)',(pack(d),))
        row=c.execute('SELECT value FROM config').fetchone()
        return json.loads(row[0]) if row else dict(board=default,t=1,threshold=145,profiles=[],profile=None)

def create(parts,report,source,job,settings):
    ids=[]
    with transaction() as c:
        for i,a in enumerate(parts):
            key=uuid.uuid4().hex
            ids.append(key)
            original=dict(id=key,fine_features=a.pop('fine_features',[]),refinement_mm=a.pop('refinement_mm'),refined=a.pop('refined'),extracted=a.pop('extracted'),repair=a.pop('repair'),raw=a.pop('raw'),calibration=report,source=source,job=job,created=time.time(),threshold=settings['threshold'],strokes=settings.get('strokes',[]))
            c.execute('INSERT INTO original VALUES (?,?)',(key,pack(original)))
            record(c,dict(a,**original,version=0,lines=[],name=f'{job[:6].upper()} / {i+1:02}',meta={},archived=False))
    return ids

def create_manual(nodes,name):
    from cad_geometry import validate_path
    if not isinstance(name,str) or not name.strip() or len(name)>160:
        raise ValueError('Enter a pattern name / أدخل اسم الباترون')
    validate_path(nodes,True)
    return create_vector([nodes],name)

def create_vector(paths,name,source=None,provenance=None):
    if not isinstance(name,str) or not name.strip() or len(name)>160:
        raise ValueError('Enter a pattern name / أدخل اسم الاسطمبة')
    with transaction() as c:
        return dict(id=insert_vector(c,paths,name,source,provenance))


def insert_vector(c,paths,name,source,provenance):
    key=uuid.uuid4().hex
    original=dict(id=key,origin='manual',source=None,job=None,raw=None,calibration=None,created=time.time())
    if provenance:
        original['dxf']=provenance
        c.execute('INSERT OR IGNORE INTO dxf_sources VALUES (?,?)',(provenance['sha256'],source))
    c.execute('INSERT INTO original VALUES (?,?)',(key,pack(original)))
    record(c,dict(original,paths=paths,name=name.strip(),version=0,lines=[],meta={},
                  archived=False,tolerance=1,reviewed=False,physical={}))
    return key


def import_set(pieces,name,source,info):
    if not isinstance(name,str) or not name.strip() or len(name)>150:
        raise ValueError('Enter a name up to 150 characters / أدخل اسمًا حتى ١٥٠ حرفًا')
    ids=[]
    with transaction() as c:
        for i,piece in enumerate(pieces,1):
            ref=dict(info,index=i,total=len(pieces),**{k:piece[k] for k in ('bounds','width','height','hole_count')})
            ids.append(insert_vector(c,piece['paths'],f'{name} / {i:02}',source,ref))
    return dict(id=ids[0],ids=ids)


def record(c,a):
    import math
    dims=a.get('dimensions',[])
    if not isinstance(dims,list) or len(dims)>256:
        raise ValueError('Dimension limit / تجاوز عدد الأبعاد')
    for entry in dims:
        if (not isinstance(entry,dict) or entry.get('kind') not in ('length','distance','x','y','angle','radius','diameter')
                or any(type(entry.get(k))!=int or entry[k]<0 for k in ('r','i','count'))
                or any(type(entry.get(k)) not in (int,float) or not math.isfinite(entry[k]) for k in ('dx','dy'))
                or entry.get('unit') not in ('mm','px')):
            raise ValueError('Invalid dimension / قياس غير صالح')
    meta=a.get('meta',{})
    qty=str(meta.get('requiredQty',1))
    if not qty.isascii() or not qty.isdecimal() or not 1<=len(qty)<=4 or int(qty)<1:
        raise ValueError('Quantity must be 1–9999 / أدخل كمية صحيحة من ١ إلى ٩٩٩٩')
    if meta.get('grainRule','') not in ('','half','any') or meta.get('mirrorRule','') not in ('','allow'):
        raise ValueError('Check material restrictions / راجع قيود الخامة')
    if 'construction' in a:
        from cad_geometry import validate_entities
        validate_entities(a['construction'])
    if a.get('origin')=='manual':
        a['physical']={}
    if a.get('paths'):
        from curves import flatten
        a['rings']=[flatten(path) for path in a['paths']]
    a['metrics']=m=evaluate(a)
    a['version']+=1
    a['modified']=time.time()
    p=polygon(a['rings'])
    q=p.simplify(2)
    summary={k:a[k] for k in ('id','name','meta','modified','archived','version','source')}
    summary.update(bounds=p.bounds,preview=[list(l.coords) for l in [q.exterior,*q.interiors]],**{k:m[k] for k in ('width','height','status')})
    if (a.get('calibration') or {}).get('units')=='px': summary['units']='px'
    data={k:a[k] for k in ('rules','dimensions','paths','construction','edge_allowances','fallback','rings','lines','name','meta','version','modified','metrics','tolerance','offset','archived','physical','reviewed') if k in a}
    if a.get('transformed'):
        for key in ('transformed','calibration','job','raw','extracted','fine_features'):
            if key in a:
                data[key]=a[key]
    c.execute('INSERT INTO history VALUES (?,?,?,?)',(a['id'],a['version'],pack(data),pack(summary)))
    return dict(version=a['version'],metrics=m,rings=a['rings'])

def get(key,v=None):
    with transaction() as c:
        orig,data=c.execute('SELECT o.value,h.value FROM original o JOIN history h USING(id) WHERE id=? AND (? IS NULL OR version=?) ORDER BY version DESC LIMIT 1',(key,v,v)).fetchone()
        a=json.loads(orig)|json.loads(data)
        row=c.execute('SELECT total,checked FROM counts WHERE job=?',(a['job'],)).fetchone()
        if v is None and any(active_marks(c,key,a['version'])):
            a['linked_marks']=True
            a['assembly_marks']=[dict(code=pair['code'],distance=pair['distance'],edge=ref['edge'],count=ref.get('count',1),
                                      reverse=ref['reverse'],mismatch=pair['mismatch'],point=ref['point'],pair_id=pair['id'])
                                 for pair,ref in active_marks(c,key,a['version'])]
        if 'validation' not in a['metrics']: a['metrics']=evaluate(a)
        if row: a['count_check']=dict(total=row[0],checked=row[1])
        return a

def confirm(key,total,separate):
    with transaction() as c:
        a=get(key)
        expected=a['calibration']['components']['count']
        if separate is not True or total!=expected:
            raise ValueError('Count or separation mismatch. Check mask or retake.')
        c.execute('REPLACE INTO counts VALUES (?,?,?)',(a['job'],expected,time.time()))
    return get(key)['count_check']

def save(d):
    with transaction() as c:
        a=get(d['id'])
        if 'expected_version' in d and d['expected_version'] != a['version']:
            raise ValueError('Another window saved this pattern. Reopen it before editing / حُفظ الباترون في نافذة أخرى. أعد فتحه قبل التعديل')
        if any(k in d and d[k]!=a.get(k) for k in ('calibration','source','job')):
            raise ValueError('Calibration is immutable. Reprocess this source.')
        if 'rings' in d and 'paths' not in d and d['rings']!=a['rings']:
            a.pop('paths',None)
        if 'paths' in d and d['paths'] is None: a.pop('paths',None)
        changed=any(k in d and d[k]!=a.get(k) for k in ('rings','paths','lines','tolerance'))
        changed=changed or ('construction' in d and (d['construction'] or [])!=(a.get('construction') or []))
        changed=changed or ('edge_allowances' in d and (d['edge_allowances'] or [])!=(a.get('edge_allowances') or []))
        changed=changed or ('offset' in d and (d['offset'] or 0)!=(a.get('offset') or 0))
        if d.get('rules') and (d['rules']!=a.get('rules') or d.get('paths',a.get('paths'))!=a.get('paths')):
            from construction_rules import preview
            if preview(a,d['rules'])['paths']!=d.get('paths'):
                raise ValueError('Preview rules again / أعد معاينة العلاقات')
        for k in ('rules','dimensions','paths','construction','edge_allowances','fallback','rings','lines','name','meta','tolerance','offset','archived','physical','reviewed'):
            if k in d:a[k]=d[k]
        if changed:
            a.update(reviewed=False,physical={})
        return record(c,a)

def listing():
    with transaction() as c:
        return [json.loads(row[0]) for row in c.execute('SELECT summary FROM history WHERE rowid IN (SELECT max(rowid) FROM history GROUP BY id) ORDER BY rowid DESC')]

def versions(key):
    with transaction() as c:
        return [row[0] for row in c.execute('SELECT version FROM history WHERE id=? ORDER BY version DESC',(key,))]

def backup():
    dest=root/'backup.zip'
    with transaction() as c:
        temp=root/'backup.tmp'
        with zipfile.ZipFile(temp,'w',zipfile.ZIP_STORED,allowZip64=True) as z:
            for f in root.iterdir():
                if f.suffix in ('.db','.photo','.png'): z.write(f,f.name)
        temp.replace(dest)
    return dest

def restore(path,destination):
    import re
    dest=Path(destination)
    dest.mkdir(exist_ok=False)
    with zipfile.ZipFile(path) as z:
        if 'library.db' not in z.namelist() or z.testzip(): raise ValueError('Archive')
        for f in z.infolist():
            if not re.fullmatch(r'library\.db|[a-f0-9]{64}\.photo|[a-f0-9]{32}(-undistorted)?\.png',f.filename): raise ValueError('Unsafe path')
            z.extract(f,dest)
    with closing(sqlite3.connect(dest/'library.db')) as c:
        if c.execute('pragma integrity_check').fetchone()!=('ok',): raise ValueError('Database')
        for data, in c.execute('SELECT value FROM original'):
            a=json.loads(data)
            from desktop_recovery import verify_source
            verify_source(c,a)
            from cad_geometry import image_assets
            if not all((dest/n).is_file() for n in image_assets(a)): raise ValueError('Missing assets')
if __name__=='__main__':
    import sys
    restore(*sys.argv[1:])

def duplicate(key):
    a=get(key)
    new=uuid.uuid4().hex
    a.update(id=new,name=a['name']+' • 2',version=0,created=time.time(),archived=False,physical={},reviewed=False)
    with transaction() as c:
        original={k:a[k] for k in ('id','origin','dxf','fine_features','refinement_mm','refined','extracted','repair','raw','calibration','source','job','created','threshold','strokes') if k in a}
        c.execute('INSERT INTO original VALUES (?,?)',(new,pack(original)))
        record(c,a)
    return dict(id=new)


def commit_transform(piece, expected):
    with transaction() as c:
        current = get(piece['id'])
        if current['version'] != expected:
            raise ValueError('Reopen the latest revision / افتح آخر نسخة')
        piece.update(version=expected, reviewed=False, physical={})
        record(c,piece)
    return get(piece['id'])


def seam_pair(data):
    from math import isfinite
    from upholstery import match_edge
    refs=data['refs']
    if len(refs)!=2 or refs[0]['id']==refs[1]['id']:
        raise ValueError('Select two pieces / اختر قطعتين')
    with transaction() as c:
        parts=[get(ref['id']) for ref in refs]
        keys=sorted(a['id'] for a in parts)
        if data.get('history'):
            rows=c.execute('SELECT value FROM seam_pairs WHERE a=? AND b=? ORDER BY rowid DESC',keys)
            versions={a['id']:a['version'] for a in parts}
            records=[]
            for row, in rows:
                record=json.loads(row)
                record['stale']=any(versions[r['id']]!=r['version'] for r in record['refs'])
                records.append(record)
            return dict(records=records)
        distance,ease,tolerance=(data[k] for k in ('distance','ease','tolerance'))
        code=data['code']
        if (not all(type(v) in (int,float) and isfinite(v) for v in (distance,ease,tolerance))
                or min(distance,tolerance)<0 or not isinstance(code,str) or not 1<=len(code.strip())<=40):
            raise ValueError('Check code and distances / راجع الرمز والمسافات')
        edges=[match_edge(a,r,distance) for a,r in zip(parts,refs)]
        # Only derived marks may depend on edges. Source edges never depend on marks.
        for edge,part in zip(edges,parts):
            edge['edge_ids']=chain_keys(part,edge)
            edge['edge_id']=edge['edge_ids'][0]
        delta=edges[1]['length']-edges[0]['length']
        result=dict(refs=edges,distance=distance,code=code.strip(),ease=ease,tolerance=tolerance,
                    delta=delta,mismatch=abs(delta-ease)>tolerance)
        if data.get('save') is True:
            result['id']=uuid.uuid4().hex
            c.execute('INSERT INTO seam_pairs VALUES (?,?,?,?)',(*keys,result['id'],pack(result)))
        return result


def edge_key(part,index):
    """Exact unchanged exterior spans survive reindexing. Never guess after an edit."""
    nodes=part.get('paths')
    if nodes:
        path=nodes[0]
        node,end=path[index],path[(index+1)%len(path)]['p']
    else:
        ring=part['rings'][0]
        node,end=dict(k='L',p=ring[index]),ring[(index+1)%len(ring)]
    def point(p): return [float(v) or 0. for v in p]
    signature=[node['k'],point(end),*[point(node[k]) for k in ('p','c','d','e') if k in node],
               float(node.get('b',0))]
    return uuid.uuid5(uuid.UUID(part['id']),pack(signature)).hex


def chain_keys(part,ref):
    size=len((part.get('paths') or part['rings'])[0])
    return [edge_key(part,(ref['edge']+i)%size) for i in range(ref.get('count',1))]


def active_marks(c,key,version):
    for row, in c.execute('SELECT value FROM seam_pairs WHERE a=? OR b=?',(key,key)):
        pair=json.loads(row)
        local,other=sorted(pair['refs'],key=lambda r:r['id']!=key)
        if local['version']!=version:
            continue
        latest=c.execute('SELECT max(version) FROM history WHERE id=?',(other['id'],)).fetchone()[0]
        if latest==other['version']:
            yield pair,local


def change_preview(d):
    with transaction() as c:
        current=get(d['id'])
        if current['version']!=d['expected_version']:
            raise ValueError('Reopen the current revision / أعد فتح النسخة الحالية')
        proposed=dict(current,paths=d['paths'])
        ids={edge_key(proposed,i) for i in range(len(proposed['paths'][0]))}
        marks=[]
        for pair,ref in active_marks(c,current['id'],current['version']):
            keys=chain_keys(current,ref)
            marks.append(dict(code=pair['code'],edge_id=keys[0],changed=not ids.issuperset(keys)))
        return dict(marks=marks)


def classify(refs,fields):
    allowed={'make','model','year','generation','seat','component','assembly','material','requiredQty','grainRule','mirrorRule'}
    if (not isinstance(refs,list) or not 1<=len(refs)<=50 or not isinstance(fields,dict)
            or not fields or fields.keys()-allowed or any(not isinstance(v,str) or len(v)>160 for v in fields.values())):
        raise ValueError('Check grouping fields / راجع بيانات المجموعة')
    with transaction() as c:
        c.execute('BEGIN IMMEDIATE')
        batch=[get(r['id']) for r in refs]
        if len(set(a['id'] for a in batch))!=len(refs) or any(
                a['version']!=r['version'] for a,r in zip(batch,refs)):
            raise ValueError('Refresh selection first / حدّث التحديد أولًا')
        count=0
        for a in batch:
            updated={**a['meta'],**fields}
            if updated!=a['meta']:
                a['meta']=updated
                record(c,a)
                count+=1
    return dict(count=count)

def construction_log(key):
    with transaction() as c:
        entries=[]
        previous={}
        for version,value in c.execute('SELECT version,value FROM history WHERE id=? ORDER BY version',(key,)):
            data=json.loads(value)
            changes=[field for field in ('paths','rules','offset','edge_allowances','lines','construction','dimensions','meta','reviewed')
                     if data.get(field)!=previous.get(field)]
            entries.append(dict(version=version,changes=changes,rules=data.get('rules',[])))
            previous=data
        return entries
