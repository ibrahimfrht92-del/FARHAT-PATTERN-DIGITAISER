"""CPU-only benchmark; run a fresh process per image size."""
import argparse,io,resource,time,json
from PIL import Image
from acceptance import sampled,compare,LIMITS
from calibration import cv,np,rectify
from geometry import inspect,segment
from exports import export

def photograph(path,h):
    g,_=sampled()
    # The 4:3 sensor uses its full resolution. Only the board fixture is reused.
    w=4*h//3
    frame=np.float32([[.26,.08],[1.06,.11],[1.04,.90],[.24,.92]])*h
    src=np.float32([[0,0],[3000,0],[3000,3000],[0,3000]])
    image=cv.warpPerspective(g,cv.getPerspectiveTransform(src,frame),(w,h),borderValue=85)
    if not cv.imwrite(path,image,[cv.IMWRITE_JPEG_QUALITY,96]):raise ValueError('fixture write')

def benchmark(path):
    _,truth=sampled()
    times={}
    def step(name,fn):
        t=time.perf_counter()
        result=fn()
        times[name]=time.perf_counter()-t
        return result
    def decode():
        from PIL import ImageOps
        with open(path,'rb') as f:data=f.read()
        with Image.open(io.BytesIO(data)) as im:
            return np.asarray(ImageOps.exif_transpose(im).convert('L'))
    g=step('decode',decode)
    step('inspect',lambda:inspect(g))
    im,r,_=step('calibration_rectification',lambda:rectify(g))
    parts=step('extract_fit',lambda:segment(im,r))
    rows=step('measure_compare',lambda:list(compare(parts,truth)))
    step('export_dxf',lambda:[export(a,'dxf') for a in parts])
    worst={k:max(d.get(k,0) for d in rows) for k in rows[0]}
    print(json.dumps(dict(input=g.shape,output=im.shape,local_min=r['sampling']['minimum'],
       markers=len(r['detected']),parts=len(parts),seconds=times,total=sum(times.values()),
       peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,worst=worst,
       failed=[k for k,v in LIMITS.items() if worst[k]>v]),indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('file')
    p.add_argument('--generate',type=int,choices=[3000,6000])
    args=p.parse_args()
    if args.generate:photograph(args.file,args.generate)
    else: benchmark(args.file)
