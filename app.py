from flask import Flask,request,send_file,abort,send_from_directory,Response
import io,hashlib,secrets,threading,shutil,ipaddress,qrcode,os,time,uuid,socket,zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps
from calibration import *
from alternative_calibration import METHODS, grid_proposal, rectify_alternative
from geometry import inspect,segment,evaluate,fit,quadratic
from exports import export
import library as db
from waitress import serve
root=db.root
app=Flask(__name__,static_folder=None)
mobile=Flask('phone',static_folder=None)
pool=ThreadPoolExecutor(1)
jobs={}
lock=threading.Lock()
token=''
expires=0
listener=None
mobile_server=None
ASSETS=Path(__file__).resolve().parent
VERSION=(ASSETS/'VERSION').read_text(encoding='ascii').strip()
limit=40*1024*1024
Image.MAX_IMAGE_PIXELS=51000000

def atomic(path,data):
    temp=root/(uuid.uuid4().hex+'.tmp')
    temp.write_bytes(data)
    temp.replace(path)

def fingerprint(data):
    with Image.open(io.BytesIO(data),formats=['JPEG','PNG','TIFF']) as im:
        tags=im.getexif()
        exif=tags.get_ifd(34665) if 34665 in tags else {}
        fields={'model':tags.get(272),'orientation':tags.get(274,1),
                'focal':exif.get(37386),'lens':exif.get(42036),
                'zoom':exif.get(41988),'equivalent':exif.get(41989)}
        return {k:str(v)[:120] for k,v in fields.items() if v is not None}

def decode(data):
    with Image.open(io.BytesIO(data),formats=['JPEG','PNG','TIFF']) as im:
        if im.width*im.height>50000000 or max(im.size)>15000 or min(im.size)<128 or getattr(im,'n_frames',1)!=1: raise ValueError('Image dimensions')
        return np.asarray(ImageOps.exif_transpose(im).convert('L'))

def error(e):
    return (str(e)[:160] if isinstance(e,ValueError) else 'Invalid file or request'),400

def secure(response):
    response.headers.update({'X-Content-Type-Options':'nosniff','Cache-Control':'no-store','Referrer-Policy':'no-referrer','Content-Security-Policy':"default-src 'self'; img-src 'self' blob: data:; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'"})
    return response

for server in [app,mobile]:
    server.config['MAX_CONTENT_LENGTH']=limit
    server.register_error_handler(Exception,error)
    server.after_request(secure)

@app.before_request
def local():
    if request.host.split(':')[0] not in ('localhost','127.0.0.1'): abort(403)
    if request.method=='POST' and request.headers.get('X-Farahat')!='1': abort(403)

@app.get('/')
def index(): return send_from_directory(ASSETS/'web','index.html')
@app.get('/web/<name>')
def asset(name): return send_from_directory(ASSETS/'web',name)
@app.get('/desktop-info')
def desktop_info():
    if not os.environ.get('FARAHAT_DESKTOP'): abort(404)
    return dict(data=str(root),version=VERSION)

@app.get('/sample')
def sample(): return send_file(ASSETS/'tests'/'sample.png')

def trace_image(image,report,settings,source):
    strokes=settings.get('strokes',[])
    def trace(channel):
        return segment(channel,report,settings['t'],settings['threshold'],strokes)
    if report.get('method')!='free' or report.get('paper_level') is not None:
        return trace(image)
    # Restrict ink proposals to cream paper on a neutral, bright surface.
    with Image.open(root/source) as photo:
        photo.draft('RGB',(200,200))
        photo.thumbnail((320,320))
        b=cv.cvtColor(np.asarray(photo.convert('RGB')),cv.COLOR_RGB2LAB)[:,:,2]
        rim=np.r_[b[0],b[-1],b[:,0],b[:,-1]]
        report['check_surface_ink']=bool(124<=np.median(rim)<=132 and 138<=np.percentile(b,90)<=155)
    try:
        return trace(image)
    except ValueError as error:
        report.pop('check_surface_ink',None)
        report.pop('exterior_review',None)
        from candidates import colour_evidence,warm_draft
        with Image.open(root/source) as photo:
            rgb=np.asarray(ImageOps.exif_transpose(photo).convert('RGB'))
        report['paper_level']=128
        draft=warm_draft(rgb,report,strokes)
        if draft is not None:
            return trace(draft)
        score=colour_evidence(rgb,report,strokes)
        if score is None:
            report['paper_level']=None
            raise error
        report['warnings'].append('colour_review')
        return trace(score)


def process(job,settings):
    j=jobs[job]
    def stage(s):
        if j.get('cancel'): raise ValueError('Cancelled')
        j['state']=s
    try:
        stage('inspect')
        data=(root/j['source']).read_bytes()
        g=decode(data)
        method=settings.get('method','aruco')
        if method=='auto':
            method='aruco' if detect(g) else 'free'
            settings=dict(settings,method=method)
            j['method']=method
        if method in METHODS and not settings.get('references') and not (method=='free' and settings.get('trace_mode')!='manual'):
            h,w=g.shape
            atomic(root/(job+'.png'),cv.imencode('.png',g)[1].tobytes())
            j.update(state='references',width=w,height=h,method=method,settings=settings)
            return
        if method in METHODS:
            im,r=rectify_alternative(g,method,settings.get('references',{}))
            corrected=None
            info=inspect(g,free=method=='free')
            if method=='free':
                r.update(region=settings.get('region'),paper_level=settings.get('paper_level'))
        else:
            info=inspect(g)
            stage('calibrate')
            im,r,corrected=rectify(g,settings['board'],settings.get('profile'),fingerprint(data))
        info['warnings'].extend(r['warnings'])
        if not r['profile']: info['warnings'].append('lens')
        if method=='aruco' and len(r['detected'])<12: info['warnings'].append('markers')
        r['inspection']=info
        if r['profile']: atomic(root/(job+'-undistorted.png'),cv.imencode('.png',corrected)[1].tobytes())
        del corrected,g,data
        stage('trace')
        atomic(root/(job+'.png'),cv.imencode('.png',im)[1].tobytes())
        j.update(rectified=True,inspection=info,settings=dict(settings,board=r['board']))
        try:
            parts=trace_image(im,r,settings,j['source'])
        finally:
            if method=='free':
                j['paper_level']=r.get('paper_level')
        if not parts: raise ValueError('No outline')
        j['components']=r['components']
        stage('store')
        j['ids']=db.create(parts,r,j['source'],job,settings)
        j['state']='done'
    except Exception as e:
        reason=error(e)[0]
        j.update(state='error',reason=reason)
        if reason=='Insufficient markers':
            j['missing_markers']=True

def upload(phone=False):
    with lock:
        if shutil.disk_usage(root).free<1500000000:
            raise ValueError('Free at least 1.5 GB of disk space / وفّر ١٫٥ جيجابايت على الأقل في مكان حفظ الصور')
        if (phone or request.args.get('trace')!='manual') and sum(j['state'] not in ('error','done','references') for j in jobs.values())>=6:
            raise ValueError('Wait for another photo to finish / انتظر انتهاء معالجة صورة أخرى')
        data=request.get_data()
        sha=hashlib.sha256(data).hexdigest()
        if request.headers.get('X-Digest')!=sha: raise ValueError('Checksum')
        decoded=decode(data)
        source=sha+'.photo'
        if not (root/source).exists(): atomic(root/source,data)
        if not phone and request.args.get('camera'): return dict(source=source,sha=sha)
        method='auto' if phone else request.args.get('method','auto')
        trace_mode='automatic' if phone else request.args.get('trace','automatic')
        if method not in METHODS|{'aruco','auto'} or trace_mode not in {'automatic','manual'} or (trace_mode=='manual' and method!='free'):
            raise ValueError('Invalid digitization mode / وضع رقمنة غير صالح')
        settings=dict(db.settings(),method=method,trace_mode=trace_mode)
        if trace_mode=='manual':
            job=uuid.uuid4().hex
            h,w=decoded.shape
            atomic(root/(job+'.png'),cv.imencode('.png',decoded)[1].tobytes())
            jobs[job]=dict(source=source,state='references',ids=[],method=method,settings=settings,
                           width=w,height=h,created=time.time(),direct=True)
            return dict(job=job,sha=sha)
        return enqueue(source,settings,sha)

def enqueue(source,s,sha=''):
    job=uuid.uuid4().hex
    jobs[job]=dict(source=source,state='queued',ids=[],method=s.get('method','aruco'),settings=s,created=time.time())
    pool.submit(process,job,s)
    return dict(job=job,sha=sha)

@app.post('/upload')
def receive(): return upload()
@app.get('/jobs')
def status(): return jobs
def asset_id(value):
    try:
        key=uuid.UUID(value)
    except ValueError:
        abort(404)
    if value.lower() not in (key.hex,str(key)):
        abort(404)
    return key.hex

@app.get('/image/<string:job>')
def rectified(job):
    key=asset_id(job)
    entry=jobs.get(key,{})
    if request.args.get('original') and entry.get('method')=='free':
        with Image.open(root/entry['source']) as im:
            if im.format=='JPEG':
                return send_from_directory(root,entry['source'],mimetype='image/jpeg')
    return send_from_directory(root,key+'.png')
@app.get('/original/<string:key>')
def original(key):
    source=db.get(asset_id(key))['source']
    if not source: abort(404)
    if request.args.get("preview"):
        with Image.open(root/source) as photo:
            if photo.format in ("JPEG","PNG"):
                return send_from_directory(root,source,mimetype=Image.MIME[photo.format])
        return rectified(db.get(asset_id(key))["job"])
    return send_from_directory(root,source,as_attachment=True)
@app.get('/original-dxf/<key>')
def original_dxf(key):
    from flask import Response
    digest=db.get(asset_id(key))['dxf']['sha256']
    with db.transaction() as c:
        row=c.execute('SELECT content FROM dxf_sources WHERE digest=?',(digest,)).fetchone()
    if not row or hashlib.sha256(row[0]).hexdigest()!=digest:
        raise ValueError('Source integrity error / تعذر التحقق من الملف الأصلي')
    return Response(row[0],mimetype='application/octet-stream',
                    headers={'Content-Disposition':f'attachment; filename="{digest}.dxf"'})

@app.post('/api/<action>')
def api(action):
    d=request.get_json()
    if action in ('dxf-preview','dxf-import'):
        from dxf_import import preview
        cut,hole=d.get('cut_layer','CUT'),d.get('hole_layer','HOLE')
        result=preview(d.get('text'),cut,hole,d.get('unit'),multiple=d.get('multiple') is True)
        source=d['text'].encode('utf-8')
        info=dict(sha256=hashlib.sha256(source).hexdigest(),cut_layer=cut,hole_layer=hole,
                  unit_override=d.get('unit'),**{k:result[k] for k in
                  ('source_unit','bounds','width','height','hole_count','excluded')})
        proof=hashlib.sha256(db.pack(info).encode()).hexdigest()
        if action=='dxf-preview':
            return dict(result,proof=proof)
        if d.get('confirmed') is not True or d.get('proof')!=proof:
            raise ValueError('Preview and confirm layers and size again / راجع الطبقات والمقاسات مجددًا')
        if len(result['pieces'])>1:
            return db.import_set(result['pieces'],d.get('name'),source,info)
        return db.create_vector(result['paths'],d.get('name'),source,info)
    if action in ('set-size','restore-drawing'):
        from dimensions import size
        piece=db.get(d['id'],d['version'] if action=='restore-drawing' else None)
        if not piece.get('source'):
            raise ValueError('Select an image pattern / اختر قطعة من صورة')
        if action=='set-size':
            size(piece,d)
        return db.commit_transform(piece,d['expected_version'])
    if action=='review-drawing':
        if d.get('points'):
            from shapely.geometry import Polygon
            from shapely.validation import explain_validity
            import re
            coords=np.asarray(d['points'],float)
            if coords.ndim!=2 or coords.shape[1]!=2 or not 3<=len(coords)<=5000 or not np.isfinite(coords).all():
                raise ValueError('Check corner coordinates / راجع إحداثيات الزوايا')
            outline=Polygon(coords)
            if not outline.is_valid or outline.area<=0:
                match=re.search(r'\[([^]]+)\]',explain_validity(outline))
                return dict(invalid=True,location=list(map(float,match[1].split())) if match else None)
            return dict(invalid=False)
        piece=db.get(d['id'])
        if piece['version']!=d['version']:
            raise ValueError('Reopen the latest revision / افتح آخر نسخة')
        piece['metrics']=evaluate(piece)
        try:
            check_export(piece,'dxf')
        except ValueError as issue:
            return dict(blocked=str(issue))
        return dict(blocked=None)
    if action=='practice':
        from cad_geometry import validate_entities, validate_path
        # The practice editor uses the real geometry engine without reading or writing a library record.
        paths=d['paths']
        if not isinstance(paths,list) or not 1<=len(paths)<=64 or any(not isinstance(path,list) for path in paths):
            raise ValueError('Invalid practice geometry / رسم تدريب غير صالح')
        rings=[validate_path([{k:v for k,v in node.items() if k not in ('corner','parent')}
                              if isinstance(node,dict) else node for node in path],True)
               for path in paths]
        validate_entities(d.get('construction',[]))
        geometry=dict(origin='manual',paths=paths,rings=rings,offset=d.get('offset',0),
                      edge_allowances=d.get('edge_allowances',[]))
        return dict(rings=rings,metrics=evaluate(geometry))
    if action in {'prepare-references','digitize-references','grid-proposal','recalibrate-draft','trace-pixel'}:
        if sum(j['state'] not in ('error','done','references') for j in jobs.values())>=6:
            raise ValueError('Queue full / قائمة المعالجة ممتلئة')
        return alternative_job(action,d)
    if action=='resume-photo':
        import re
        source=d.get('source','')
        if not re.fullmatch(r'[a-f0-9]{64}\.photo',source) or not (root/source).is_file():
            raise ValueError('Original photo missing / الصورة الأصلية غير موجودة')
        if sum(j['state'] not in ('error','done','references') for j in jobs.values())>=6:
            raise ValueError('Queue full / قائمة المعالجة ممتلئة')
        if hashlib.sha256((root/source).read_bytes()).hexdigest()!=source[:-6]:
            raise ValueError('Original photo changed / تغيرت الصورة الأصلية')
        return enqueue(source,dict(db.settings(),method='free',trace_mode='manual'))
    if action=='manual': return db.get(db.create_manual(d['nodes'],d['name'])['id'])
    if action=='confirm': return db.confirm(d['id'],d['total'],d['separate'])
    if action in ('dismiss-failures','retry-photo'):
        with lock:
            key=d.get('job')
            if action=='dismiss-failures':
                for k,j in list(jobs.items()):
                    if j['state']=='error' and (not key or key==k):
                        j['dismissed']=True
                return {}
            j=jobs[key]
            if j['state']!='error' or j.get('dismissed'):
                raise ValueError('Attempt already handled / تمت معالجة هذه المحاولة')
            if sum(x['state'] not in ('error','done','references') for x in jobs.values())>=6:
                raise ValueError('Queue full / انتظر انتهاء محاولة أخرى')
            result=enqueue(j['source'],dict(j['settings']))
            j['dismissed']=True
            return result
    if action=='cancel':
        jobs[d['job']]['cancel']=True
        return {}
    if action=='settings': return db.settings(d or None)
    if action=='camera':
        if not 8<=len(d['files'])<=25: raise ValueError('8–25 photos')
        identities=[]
        def images():
            for n in d['files']:
                if len(n)!=70 or not n.endswith('.photo') or not n[:64].isalnum(): raise ValueError('Filename')
                data=(root/n).read_bytes()
                identities.append(fingerprint(data))
                if identities[-1]!=identities[0]: raise ValueError('Mixed camera settings')
                yield decode(data)
        profile=pool.submit(camera,images(),db.settings()['board']).result()
        profile['name']=d['name']
        profile['identity']=identities[0]
        return profile
    if action=='phone': return phone(d['address'],d.get('capture') is True)
    if action=='duplicate': return db.duplicate(d['id'])
    if action=='studies':
        with db.transaction() as c:
            return dict(items=[dict(id=i,name=n,created=t) for i,n,t in c.execute(
                'SELECT id,name,created FROM studies ORDER BY created DESC')])
    if action=='open-study':
        with db.transaction() as c:
            row=c.execute('SELECT name,body FROM studies WHERE id=?',(d['id'],)).fetchone()
        if not row:
            raise ValueError('Unknown study / المشروع غير موجود')
        import json as decoder
        return dict(name=row[0],snapshot=decoder.loads(row[1]))
    if action in ('layout-study','save-study','layout-file'):
        if action=='layout-file':
            from exports import render_paths
            import json as decoder
            fmt=d['format']
            if fmt not in ('dxf','svg','pdf','a4','a3'):
                raise ValueError('Format')
            with db.transaction() as c:
                row=c.execute('SELECT body FROM studies WHERE id=?',(d['id'],)).fetchone()
            if not row:
                raise ValueError('Unknown layout / مشروع غير موجود')
            d=decoder.loads(row[0])
        from cutting_layout import layout
        if not isinstance(d['refs'],list) or not 1<=len(d['refs'])<=50:
            raise ValueError('Select 1–50 patterns / اختر من ١ إلى ٥٠ اسطمبة')
        parts=[]
        for ref in d['refs']:
            a=db.get(ref['id'])
            if a['version']!=ref['version']:
                raise ValueError('Changed revision. Reopen layout / تغيرت النسخة، أعد فتح الترتيب')
            check_export(a,'dxf')
            parts.append(a)
        result=layout(parts,d)
        if action=='layout-file':
            if not result['valid']:
                raise ValueError('Invalid or incomplete layout / ترتيب غير صالح أو غير مكتمل')
            paths=[('HOLE' if i else 'CUT',ring[:-1],True)
                   for rings in result['contours'].values() for i,ring in enumerate(rings)]
            if fmt in ('a4','a3') and d['width']*result['used']>100000000:
                raise ValueError('Too many pages / مساحة طباعة كبيرة')
            return attachment(render_paths(paths,fmt),'layout.'+('pdf' if fmt in ('a4','a3') else fmt))
        if action=='save-study':
            name=d.get('name')
            if not isinstance(name,str) or not 0<len(name.strip())<=120:
                raise ValueError('Enter a project name / أدخل اسم المشروع')
            snapshot={k:d[k] for k in ('refs','width','machine','length','gap','margin','stockRings','allowances')}
            snapshot.update(rows=result['rows'],auto=False)
            key=uuid.uuid4().hex
            with db.transaction() as c:
                c.execute('BEGIN IMMEDIATE')
                for ref in d['refs']:
                    if c.execute('SELECT max(version) FROM history WHERE id=?',(ref['id'],)).fetchone()[0]!=ref['version']:
                        raise ValueError('Revision changed / تغيّرت المراجعة')
                c.execute('INSERT INTO studies VALUES (?,?,?,?)',(key,name.strip(),time.time(),db.pack(snapshot)))
            return dict(id=key)
        return result
    if action=='length-preview':
        from construction_rules import preview
        piece=db.get(d['id'])
        if piece['version']!=d['version']:
            raise ValueError('Revision changed / تغيرت المراجعة')
        return preview(piece,d['rules'])
    if action=='construction-log':
        return dict(entries=db.construction_log(d['id']))
    if action=='classify': return db.classify(d['refs'],d['fields'])
    if action=='change-preview': return db.change_preview(d)
    if action=='seam-pair': return db.seam_pair(d)
    if action=='get': return db.get(d['id'],d.get('version'))
    if action=='curve': return quadratic(*d['points'],d['t'])
    if action in ('fit','reconstruct'):
        from curves import reconstruct
        a=db.get(d['id'])
        if a.get('origin')=='manual': raise ValueError('Manual patterns have no extracted boundary / لا توجد حدود مستخرجة')
        if action=='fit' and not a.get('fine_features'):return fit(a['raw'],d['t'])
        model=reconstruct(a['raw'],d['t'],a.get('fine_features',[]))
        if action=='reconstruct' and d.get('preview'):
            from geometry import polygon,metrics
            from shapely import hausdorff_distance
            current=polygon(a['rings'])
            proposed=polygon(model['rings'])
            delta=float(hausdorff_distance(current.boundary,proposed.boundary,densify=.25))
            return dict(model=model,version=a['version'],deviation=delta,**metrics(proposed))
        return model['rings'] if action=='fit' else model
    if action=='piece-disposition':
        piece=db.get(d['id'])
        reject=d.get('reject')
        if type(reject) is not bool or not piece.get('source'):
            raise ValueError('Select an extracted piece / اختر قطعة مستخرجة')
        return db.save(dict(id=piece['id'],expected_version=piece['version'],archived=reject,
                            reviewed=False,physical={},meta=dict(piece['meta'],extraction_rejected=reject)))
    if action=='save': return db.save(d)
    if action=='list': return db.listing()
    if action=='versions': return db.versions(d['id'])
    if action in ('repair','preview-mask'):
        j=jobs[d['job']]
        if not j.get('rectified'): raise ValueError('Calibration required')
        strokes=d['strokes']
        if len(strokes)>100 or any(not 1<=w<=50 or len(points)>10000 or not np.all((np.array(points)>=0)&(np.array(points)<=np.array([j['settings']['board']['width'],j['settings']['board']['height']]))) for points,w,_ in strokes): raise ValueError('Brush')
        settings=dict(j['settings'],strokes=strokes)
        if j['method']=='free':
            region=d.get('region')
            level=d.get('paper_level')
            if level is not None and (type(level)!=int or not 1<=level<=254):
                raise ValueError('Invalid paper level / راجع تمييز الورق')
            if region is not None and (not isinstance(region,list) or len(region)!=4 or
                                       not all(type(n)==int for n in region)):
                raise ValueError('Invalid selection / راجع التحديد')
            settings.update(region=region,paper_level=level)
            if action=='preview-mask':
                def preview():
                    image=cv.imread(str(root/(d['job']+'.png')),cv.IMREAD_GRAYSCALE)
                    _,report=rectify_alternative(image,'free',{})
                    report.update(region=region,paper_level=level)
                    alternative=False
                    try:
                        pieces=trace_image(image,report,settings,j['source'])
                    except ValueError as issue:
                        # Bright metal can cross the selected threshold at the ROI edge.
                        # Retry once using the normal pipeline, with the SAME region and strokes.
                        if level is None or not str(issue).startswith('Outline touches frame'):
                            raise
                        _,report=rectify_alternative(image,'free',{})
                        report.update(region=region,paper_level=None)
                        pieces=trace_image(image,report,dict(settings,paper_level=None),j['source'])
                        alternative=True
                    return dict(alternative=alternative,exterior_only=bool(report.get('exterior_review')),rings=[r for a in pieces for r in a['rings']],count=len(pieces))
                return pool.submit(preview).result()
        elif not strokes or action=='preview-mask':
            raise ValueError('Mark visible corrections / حدّد التصحيحات المرئية')
        result=enqueue(j['source'],settings)
        if j['state']=='error': j['dismissed']=True
        return result
    if action=='retry':
        a=db.get(d['id'])
        if (a.get('calibration') or {}).get('method') in METHODS:
            raise ValueError('Apply corrections from the processing job / طبّق التصحيح من شاشة المعالجة')
        return enqueue(a['source'],dict(db.settings(),board=a['calibration']['board'],profile=a['calibration']['profile'],strokes=d['strokes']))
    abort(404)

def alternative_job(action, data):
    if action=='recalibrate-draft':
        draft=db.get(data['id'])
        method=data['method']
        if (draft.get('calibration') or {}).get('units')!='px' or method not in METHODS-{'free'}:
            raise ValueError('Select a pixel draft and a calibration method / اختر مسودة وطريقة معايرة')
        return enqueue(draft['source'],dict(db.settings(),method=method,parent_draft=draft['id'],draft_version=draft['version']))
    job=jobs[data['job']]
    method=data.get('method',job.get('method'))
    if action=='prepare-references':
        if method not in METHODS|{'aruco'}:
            raise ValueError('Select a calibration method / اختر طريقة المعايرة')
        mode='manual' if method=='free' and data.get('manual') is True else 'automatic'
        result=enqueue(job['source'],dict(db.settings(),method=method,trace_mode=mode))
        if job['state']=='error': job['dismissed']=True
        return result
    if job['state']!='references':
        raise ValueError('Reference image is not ready / الصورة المرجعية غير جاهزة')
    if action=='grid-proposal':
        if method!='grid':
            raise ValueError('Select Grid calibration / اختر معايرة الشبكة')
        gray=decode((root/job['source']).read_bytes())
        return dict(proposal=pool.submit(grid_proposal,gray).result())
    if action=='digitize-references':
        if method not in METHODS-{'free'} or method!=job.get('method'):
            raise ValueError('Select a calibration method / اختر طريقة المعايرة')
        refs=dict(data['references'],parent_draft=job['settings'].get('parent_draft'))
        if refs['parent_draft']:
            from dimensions import transform
            piece=db.get(refs['parent_draft'])
            def project_drawing():
                gray=decode((root/job['source']).read_bytes())
                image,report=rectify_alternative(gray,method,refs)
                report['components']=piece['calibration'].get('components')
                transform(piece,np.array(report['H']),report)
                piece['job']=uuid.uuid4().hex
                target=root/(piece['job']+'.png')
                atomic(target,cv.imencode('.png',image)[1].tobytes())
                try:
                    return db.commit_transform(piece,job['settings']['draft_version'])
                except Exception:
                    target.unlink(missing_ok=True)
                    raise
            return pool.submit(project_drawing).result()
        return enqueue(job['source'],dict(db.settings(),method=method,references=refs))
    if method!='free':
        raise ValueError('Pixel tracing requires a free image / تتطلب مسودة البكسل صورة حرة')
    from cad_geometry import validate_path
    nodes=data['nodes']
    ring=validate_path(nodes,True)
    width,height=job['width'],job['height']
    if any(x<0 or x>width or y<0 or y>height for x,y in ring):
        raise ValueError('Trace outside original photograph / التتبع خارج الصورة')
    original=dict(extracted=[ring],raw=[ring],refinement_mm=0,refined=False,repair=None,
                  rings=[ring],paths=[nodes],tolerance=1)
    report=dict(method='free',units='px',board=dict(width=width,height=height),
                warnings=['unscaled'],px_mm=1,profile=None,detected={},held=[])
    key,=db.create([original],report,job['source'],data['job'],db.settings())
    return db.get(key)


def check_export(a,fmt):
    calibration=a.get('calibration') or {}
    if a.get('meta',{}).get('extraction_rejected'):
        raise ValueError('Restore the rejected piece before export / استعد القطعة المرفوضة قبل التصدير')
    if calibration.get('units')=='px':
        if fmt!='json':
            raise ValueError('Set pattern dimensions before cutting export / حدد مقاسات الاسطمبة قبل تصديرها للقص')
        return
    if calibration.get('method') in (METHODS-{'free'})|{'dimensions'} and not a['metrics']['validation']['contour']:
        raise ValueError('Review the calibrated contour before exporting / راجع الحدود المعايرة قبل التصدير')
    if a.get('origin')=='manual' and not a['metrics']['validation']['contour']:
        raise ValueError('Review the manual contour before export / راجع الحدود اليدوية قبل التصدير')
    if (a.get('calibration') or {}).get('components') and not a.get('count_check'):
        raise ValueError('Confirm piece count in Quality inspection before export / أكّد عدد القطع في فحص الجودة')
    if a.get('fine_features') and not a['metrics']['validation'].get('fine_review'):
        raise ValueError('Review edges and fine features in Quality inspection before export / راجع الحدود والتفاصيل الدقيقة في فحص الجودة قبل التصدير')

def attachment(data,name):
    return send_file(io.BytesIO(data),as_attachment=True,download_name=name)
@app.get('/board/<fmt>')
def design(fmt):
    if fmt not in ['svg','pdf','json','a4','a3']: abort(404)
    return attachment(board(db.settings()['board'],fmt),'board.'+('pdf' if fmt.startswith('a') else fmt))

@app.get('/export/<fmt>')
def download(fmt):
    ids=request.args.getlist('id')
    def single(k):
        a=db.get(k)
        check_export(a,fmt)
        if (a.get('calibration') or {}).get('units')=='px':
            return export(a,fmt),a['id']+'.json'
        return export(a,fmt,int(request.args.get('dpi',96)),allowance=request.args.get('allowance')=='1',marks=request.args.get('marks')=='1',plot_units=int(request.args.get('units',40))),a['id']+'.'+('pdf' if fmt in ('a3','a4') else fmt)
    if len(ids)==1: return attachment(*single(ids[0]))
    if not 1<len(ids)<=50: abort(400)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        for k in ids:
            data,name=single(k)
            z.writestr(name,data)
    return attachment(buf.getvalue(),'patterns.zip')

@app.get('/backup')
def backup(): return send_file(db.backup(),as_attachment=True,download_name='farahat.zip')

def stop_mobile():
    global mobile_server, listener, token
    token=''
    if mobile_server:
        mobile_server.close()
        mobile_server.task_dispatcher.shutdown()
        mobile_server=None
        listener=None

def phone(address,capture=False):
    global listener,token,expires,mobile_server
    if not address:
        stop_mobile()
        return {}
    ip=ipaddress.IPv4Address(address)
    if not any(ip in ipaddress.ip_network(s) for s in ['10.0.0.0/8','172.16.0.0/12','192.168.0.0/16']): raise ValueError('Private IPv4 required')
    if listener and listener!=(address,capture): raise ValueError('Restart to change address')
    if not listener:
        from waitress import create_server
        try:
            mobile_server=create_server(mobile,host='127.0.0.1' if capture else address,port=8733 if capture else 8732,threads=2,max_request_body_size=limit)
        except OSError as exc:
            raise ValueError('Mobile port unavailable. Check Wi-Fi address and port 8732 / تحقق من عنوان الشبكة والمنفذ 8732') from exc
        threading.Thread(target=mobile_server.run,daemon=True).start()
        listener=(address,capture)
    token=secrets.token_urlsafe(32)
    expires=time.time()+600
    import base64
    url=f'https://{address}:8743/capture/#{token}' if capture else f'http://{address}:8732/{token}/'
    buf=io.BytesIO()
    qrcode.make(url).save(buf,format='PNG')
    return dict(url=url,qr=base64.b64encode(buf.getvalue()).decode())

@mobile.route('/<key>/',methods=['GET','POST'])
@mobile.get('/<key>/<name>')
def remote(key,name='phone.html'):
    if time.time()>expires or not token or not secrets.compare_digest(token,key): abort(403)
    if request.method=='POST': return upload(True)
    if name in ('phone.html','upload.js','style.css'): return send_from_directory(ASSETS/'web',name)
    if name in jobs: return dict(state=jobs[name]['state'])
    abort(404)


@mobile.get('/capture/')
@mobile.get('/capture/<name>')
def capture_shell(name='index.html'):
    if name in ('Cairo.ttf','upload.js','farhat.png'):
        return send_from_directory(ASSETS/'web',name)
    if name not in ('index.html','capture.js','sw.js','app.webmanifest','192.png','512.png'):
        abort(404)
    return send_from_directory(ASSETS/'web'/'capture',name)

preview_lock=threading.Lock()

@mobile.post('/capture/send')
def capture_send():
    if not token or time.time()>expires or not secrets.compare_digest(request.headers.get('X-Capture',''),token):
        abort(403)
    return upload(True)

@mobile.post('/capture/inspect')
def capture_inspect():
    if not token or time.time()>expires or not secrets.compare_digest(request.headers.get('X-Capture',''),token):
        abort(403)
    if not 0<(request.content_length or 0)<=1024**2: abort(413)
    with preview_lock:
        data=request.get_data()
        with Image.open(io.BytesIO(data),formats=['JPEG']) as im:
            if max(im.size)>1024: abort(413)
        g=decode(data)
        found=detect(g)
        profile=db.settings()['board']
        pts=corners(profile,False)
        missing=sorted(set(range(len(pts)))-set(found))
        visible=False
        if not missing:
            H,_=cv.findHomography(pts.reshape(-1,2),np.vstack([found[i] for i in range(len(pts))]))
            if H is not None:
                outline=np.float32([[[0,0],[1500,0],[1500,1500],[0,1500]]])
                p=cv.perspectiveTransform(outline,H)[0]
                delta=cv.perspectiveTransform(pts.astype('f').reshape(1,-1,2),H)[0]-np.vstack([found[i] for i in range(len(pts))])
                visible=bool(cv.isContourConvex(p) and cv.contourArea(p)>.15*g.size and
                             np.all(p>3) and np.all(p<np.array(g.shape[::-1])-3) and np.max(np.linalg.norm(delta,axis=1))<5)
        return dict(ids=sorted(found),missing=missing,visible=visible)

if __name__=='__main__':
    serve(app,host='127.0.0.1',port=8731,threads=4,max_request_body_size=limit)
