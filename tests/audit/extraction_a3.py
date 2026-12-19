"""Run in a fresh Linux process. Ground truth precedes image formation."""
import json
import resource
import sys
import time
from pathlib import Path

import cv2 as cv
import numpy as np
from shapely import hausdorff_distance
from shapely.geometry import Polygon
from geometry import inspect, segment, polygon
from alternative_calibration import rectify_alternative

OUT = Path('evidence/a3')


def fixture(case):
    paper = np.zeros((720,1080),np.uint8)
    cv.ellipse(paper,(490,350),(345,228),-12,0,360,255,-1)
    cv.fillPoly(paper,[np.int32([[220,110],[416,110],[425,146],[434,110],[670,110],[700,390],[220,400]])],255)
    cv.circle(paper,(330,250),18,0,-1)
    if case=='multiple':
        cv.rectangle(paper,(880,180),(1040,530),255,-1)
    if case in ('near','clipped'):
        paper = cv.warpAffine(paper,np.float32([[1,0,-148 if case=='near' else -190],[0,1,0]]),(1080,720))
    bg = np.full_like(paper,120 if case=='plain' else 36)
    if case=='white-grid':
        bg[::24,:]=224
    if case=='grid':
        bg[::24,:]=165
        bg[:,::24]=165
    image = np.where(paper,145 if case=='plain' else 224,bg).astype('uint8')
    if case=='noise':
        rng=np.random.default_rng(3)
        image=np.clip(np.where(paper,145.,120.)+rng.normal(0,3,paper.shape),0,255).astype('uint8')
    if case=='shadow':
        image=(image*np.linspace(.45,1,1080)).astype('uint8')
    contours,h=cv.findContours(paper,cv.RETR_CCOMP,cv.CHAIN_APPROX_SIMPLE)
    truth=[Polygon(c[:,0],[q[:,0] for j,q in enumerate(contours) if h[0,j,3]==i])
           for i,c in enumerate(contours) if h[0,i,3]<0]
    return image,truth


def run(case):
    image,truth=fixture(case)
    overlay=cv.cvtColor(image,cv.COLOR_GRAY2BGR)
    for shape in truth:
        for ring in [shape.exterior,*shape.interiors]:
            cv.polylines(overlay,[np.int32(ring.coords)],True,(200,50,220),4)
    start=time.perf_counter()
    result={}
    try:
        _,report=rectify_alternative(image,'free',{})
        if sys.argv[1]=='before':
            inspect(image)
        else:
            inspect(image,free=True)
        pieces=segment(image,report)
        result['count']=len(pieces)
        result['uncertain']=len(report['components']['uncertain'])
        shapes=[polygon(piece['rings']) for piece in pieces]
        result['holes']=sum(len(p.interiors) for p in shapes)
        result['max_px']=round(max(min(float(hausdorff_distance(a.boundary,b.boundary,densify=.25))
                                       for b in shapes) for a in truth),3)
        for piece in pieces:
            cv.polylines(overlay,[np.rint(r).astype('int32') for r in piece['rings']],True,(20,220,40),2)
    except ValueError as error:
        result['error']=str(error)
    result['ms']=round((time.perf_counter()-start)*1000,1)
    result['peak_KiB']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    cv.imwrite(str(OUT/f'{sys.argv[1]}-{case}.png'),overlay)
    return result


if __name__=='__main__':
    cases=['dark','grid','plain','shadow','multiple','near','clipped','noise','white-grid']
    rows={case:run(case) for case in cases}
    if sys.argv[1]=='after':
        for case,row in rows.items():
            if case in ('clipped','white-grid'):
                assert 'error' in row, row
            else:
                assert row['count']==(2 if case=='multiple' else 1), row
                assert row['holes']==1 and row['max_px']<=1, row
        assert rows['noise']['uncertain']>=9
    (OUT/(sys.argv[1]+'.json')).write_text(json.dumps(rows,indent=2,ensure_ascii=False))
    print(rows)
