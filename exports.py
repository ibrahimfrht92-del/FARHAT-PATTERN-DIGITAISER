import json,ezdxf,io
from drawing import render
from geometry import evaluate,np,cv

def export(a,fmt,dpi=96):
    m=evaluate(a)
    if fmt=='json': return json.dumps(dict(a,metrics=m,schema=1,units='mm'),ensure_ascii=False,allow_nan=False).encode()
    paths=[('CUT',a['rings'][0],True)]
    paths.extend(('HOLE',p,True) for p in a['rings'][1:])
    paths.extend(('SEAM',p,True) for p in m['seams'])
    for k,p in a.get('lines',[]):
        if k not in ['NOTCH','STITCH','GRAIN'] or len(p)<2: raise ValueError('Line')
        paths.append((k,p,False))
    pts=np.vstack([p for _,p,_ in paths])
    x,y=pts.min(axis=0)-5
    w,h=pts.max(axis=0)-[x,y]+5
    if fmt=='dxf':
        doc=ezdxf.new('R2010',units=4)
        for k,p,closed in paths:
            if k not in doc.layers: doc.layers.add(k)
            doc.modelspace().add_lwpolyline([(u,-v) for u,v in p],close=closed,dxfattribs={'layer':k})
        f=io.StringIO()
        doc.write(f)
        copy=ezdxf.read(io.StringIO(f.getvalue()))
        if copy.units!=4: raise ValueError('DXF units')
        for entity,(layer,p,closed) in zip(copy.modelspace(),paths,strict=True):
            if entity.closed!=closed or layer!=entity.dxf.layer or not np.allclose(entity.get_points('xy'),np.array(p)*[1,-1],atol=1e-7,rtol=0): raise ValueError('DXF verification')
        return f.getvalue().encode()
    items=[(k,'#111111' if k in ('CUT','HOLE') else '#256599',.2,[(u-x,v-y) for u,v in p],closed,'') for k,p,closed in paths]
    if fmt=='png':
        if not 24<=dpi<=300 or w*h*(dpi/25.4)**2>25000000: raise ValueError('Preview resolution')
        image=np.zeros((int(h*dpi/25.4)+1,int(w*dpi/25.4)+1,4),np.uint8)
        for _,_,_,p,closed,_ in items: cv.polylines(image,[np.int32(np.array(p)*dpi/25.4)],closed,(120,110,35,255),2,cv.LINE_AA)
        return cv.imencode('.png',image)[1].tobytes()
    if fmt=='pdf':
        w=max(135,w)
        items.extend([('scale','#000000',.2,[(5,h),(5,h+3),(105,h+3),(105,h)],False,''),('scale','#000000',0,[(5,h+10)],False,'100 mm   Print actual size')])
        h+=15
    if fmt not in ('svg','pdf','a4','a3'): raise ValueError('Format')
    return render(items,w,h,fmt)
