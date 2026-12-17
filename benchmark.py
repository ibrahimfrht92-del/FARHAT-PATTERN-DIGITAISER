import time,resource,platform
from synthetic import *
from exports import export
from PIL import Image
print(platform.platform(),platform.python_version(),cv.__version__)
def measure(k,fn):
    start=time.perf_counter()
    result=fn()
    print(k,round(time.perf_counter()-start,4),'s')
    return result
start=time.perf_counter()
g=measure('decode',lambda:np.array(Image.open('tests/sample.png')))
print(g.shape)
inspect(g)
im,r,_=measure('rectify',lambda:rectify(g))
a=measure('segment + fit',lambda:segment(im,r))
measure('evaluate',lambda:[evaluate(p) for p in a])
print('total before export',round(time.perf_counter()-start,4))
for fmt in ['svg','dxf','pdf','json','png']:
    measure('5 '+fmt,lambda:[export(p,fmt) for p in a])
print('peak RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
