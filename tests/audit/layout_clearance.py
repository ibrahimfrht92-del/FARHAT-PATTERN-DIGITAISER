"""Analytic rectangle reference independent of the two GEOS passes."""
from random import Random
from math import hypot
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from cutting_layout import layout

seed=Random(39017)
piece=dict(id='arm',origin='manual',rings=[[[0,0],[100,0],[100,50],[0,50]]],
           metrics=dict(validation=dict(contour=True)),archived=False,offset=5,
           meta=dict(requiredQty=2,grainRule='any',mirrorRule='allow'))
passed=0
for i in range(400):
    rows=[dict(key=f'arm/{n}',x=seed.randint(0,260),y=seed.randint(0,200),
               angle=seed.choice([0,90,180,270]),mirror=seed.choice([True,False])) for n in (1,2)]
    boxes=[]
    for row in rows:
        w,h=(110,60) if row['angle']%180==0 else (60,110)
        x,y=row['x'],row['y']
        boxes.append((x,y,x+w,y+h))
    a,b=boxes
    gap=hypot(max(0,a[0]-b[2],b[0]-a[2]),max(0,a[1]-b[3],b[1]-a[3]))
    expected=gap>=7 and all(x>=5 and y>=5 and X<=315 and Y<=255 for x,y,X,Y in boxes)
    result=layout([piece],dict(width=350,machine=320,length=260,margin=5,gap=7,rows=rows,allowances=True))
    assert result['valid']==expected,(i,boxes,result)
    passed+=int(expected)
assert 0<passed<400
print(f'PASS seed 39017: {passed} fit and {400-passed} rejected. All matched analytic spacing and stock tests.')
