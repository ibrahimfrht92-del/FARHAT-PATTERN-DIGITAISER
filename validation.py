"""Compute review states exclusively from evidence on the current geometry."""
import math
import numpy as np
from shapely.geometry import Point

def validate(a,p,result):
    if a.get('origin')=='manual':
        result.update(landmarks=[],validation=dict(calibration=False,dimensions=False,
                      contour=a.get('reviewed') is True,shape=False,full='pending',failed=False))
        return
    c=a.get('calibration',{})
    if c.get('units')=='px':
        result.update(landmarks=[],validation=dict(calibration=False,dimensions=False,contour=False,shape=False,full='pending',failed=False))
        return
    m=a.get('physical',{})
    limit=float(m.get('limit') or 0)
    uncertainty=float(m.get('uncertainty') or 0)
    if not (0<=uncertainty<100 and 0<=limit<1000): raise ValueError('Invalid measurement limits')
    flags=dict(calibration=bool(c.get('identity_match') and not c.get('warnings') and
                  c.get('profile') and m.get('mode')==c['profile'].get('name') and
                  m.get('board_checked') is True and c.get('board',{}).get('references')),
               dimensions=False,contour=a.get('reviewed') is True,shape=False,
               full='pending',failed=False)
    features=a.get('fine_features',[])
    if features:
        flags['fine_review']=flags['contour'] and m.get('fine_reviewed') is True
        flags['contour']=flags['fine_review']
    if limit and all(float(m.get(k) or 0)>0 for k in ('width','height')):
        e=np.array([result[k]-float(m[k]) for k in ('width','height')])
        result.update(delta=e.tolist(),mae=float(abs(e).mean()),rms=float(np.mean(e**2)**.5),maximum=float(abs(e).max()))
        flags['dimensions']=result['maximum']+uncertainty<=limit
        flags['failed']=not flags['dimensions']
    checks=[]
    seen=set()
    for row in m.get('checks',[]):
        u,v,physical=row
        if any(len(x)!=2 or not np.all(np.isfinite(x)) or p.boundary.distance(Point(x))>.05 for x in (u,v)):
            raise ValueError('Landmarks must be on the boundary within 0.05 mm')
        length=math.dist(u,v)
        if min(length,physical)<=0 or not limit:raise ValueError('Positive reference and limit required')
        key=tuple(sorted((tuple(u),tuple(v))))
        if key in seen:raise ValueError('Duplicate reference')
        seen.add(key)
        checks.append(dict(digital=length,delta=length-physical))
        if abs(length-physical)+uncertainty>limit:flags['failed']=True
    result['landmarks']=checks
    flags['shape']=len(checks)>=3 and all(abs(x['delta'])+uncertainty<=limit for x in checks)
    if flags['failed']:
        flags['full']='failed'
    elif (all(flags[k] for k in ('calibration','dimensions','contour','shape')) and
          a.get('count_check') and uncertainty>0 and m.get('instrument','').strip() and
          m.get('record','').strip() and m.get('protocol') is True and
          result['hausdorff']+.02<=.3 and not c.get('inspection',{}).get('warnings') and
          not any(f['model']=='inspect' or f.get('limited') or f.get('fragment_rings') for f in features) and
          not a.get('repair') and not a.get('strokes')):
        flags['full']='operator_passed'
    result['validation']=flags
    result['status']=('failed' if flags['failed'] else 'physical_passed' if flags['full']=='operator_passed'
                      else 'reviewed' if flags['contour'] else 'unverified')
