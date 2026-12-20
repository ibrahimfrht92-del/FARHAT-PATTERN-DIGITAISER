"""Private photographs are deliberately not part of this regression."""
import numpy as np
from candidates import warm_draft

rgb=np.full((500,350,3),145,np.uint8)
rgb[50:450,110:235]=[219,207,188]
rgb[225:240,140:170]=10
rgb[300:330,:20]=[219,207,188]
report={}
draft=warm_draft(rgb,report,[])
assert draft is not None and draft[200,160] and not draft[310,0]
assert len(report['exterior_review']['unresolved'])>=2
for region in [[0,0,200,500],[120,10,300,490]]:
    try:
        warm_draft(rgb,{'region':region},[])
    except ValueError as exc:
        assert 'touches frame' in str(exc)
    else:
        raise AssertionError('Clipped region accepted')
print('PASS warm paper, unresolved ink and disconnected rim, clipped ROI')

# Known neutral board in a circular punch and a slot. A dark stroke touches the top.
import cv2 as cv
paper=np.full((650,480,3),180,np.uint8)
paper[80:580,60:420]=[219,207,188]
paper[80:270,130:140]=30
paper[80:205,260:270]=180
cv.circle(paper,(300,350),22,(180,180,180),-1)
report={}
draft=warm_draft(paper,report,[])
assert draft[200,135] and not draft[195,265] and draft[213,265]
assert not draft[350,300] and draft[350,325]
assert report['exterior_review']['ink'] and report['exterior_review']['holes']==1
print('PASS separated edge ink from a real equal-width slot and preserved circular punch')
assert warm_draft(paper,{},[([[100,110],[100,115]],4,True),([[10,110],[10,115]],4,False)])[200,135]
