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
