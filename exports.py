import json,ezdxf,io
from drawing import render
from vector_io import dxf_vertices,svg_path,read_ascii
from geometry import evaluate,np,cv

def export(a,fmt,dpi=96,*,allowance=False,marks=False,plot_units=40):
    from curves import flatten
    units=(a.get('calibration') or {}).get('units','mm')
    if units=='px' and fmt!='json':
        raise ValueError('Calibrate this pixel draft before production export / عاير المسودة قبل تصدير القص')
    models=a.get('paths',[])
    if models:
        a=dict(a,rings=[flatten(path) for path in models])
    m=evaluate(a)
    if fmt=='json': return json.dumps(dict(a,metrics=m,schema=3 if a.get('origin')=='manual' or a.get('construction') or a.get('edge_allowances') or any(k=='ALIGN' for k,_ in a.get('lines',[])) else 2 if models else 1,units=units),ensure_ascii=False,allow_nan=False).encode()
    if allowance and (a.get('offset') or a.get('edge_allowances')):
        from layout_check import cutting_shape
        cut=cutting_shape(a,True)
        paths=[('CUT',list(cut.exterior.coords)[:-1],True)]
        paths.extend(('HOLE',list(h.coords)[:-1],True) for h in cut.interiors)
        paths.extend(('STITCH',ring,True) for ring in a['rings'])
        models=[]
    else:
        paths=[('CUT',a['rings'][0],True)]
        paths.extend(('HOLE',p,True) for p in a['rings'][1:])
        paths.extend(('SEAM',p,True) for p in m['seams'])
        paths.extend(('EDGE_SEAM',p,False) for p in m.get('edge_seams',[]))
    for k,p in a.get('lines',[]):
        if k not in ['NOTCH','STITCH','GRAIN','ALIGN'] or len(p)<2: raise ValueError('Line')
        paths.append((k,p,False))
    if marks:
        for mark in a.get('assembly_marks',[]):
            if mark['mismatch']:
                raise ValueError('Resolve mismatched seam before marking / راجع فرق الخياطة قبل تصدير العلامة')
            x,y=mark['point']
            label='ASSEMBLY_'+mark['pair_id'][:12]
            paths.extend([(label,[(x-1,y),(x+1,y)],False),(label,[(x,y-1),(x,y+1)],False)])
    return render_paths(paths,fmt,models,dpi,plot_units)


def render_paths(paths,fmt,models=(),dpi=96,plot_units=40):
    if fmt=='plt':
        from plotter import pen_plot
        return pen_plot(paths,plot_units)
    pts=np.vstack([p for _,p,_ in paths])
    x,y=pts.min(axis=0)-5
    w,h=pts.max(axis=0)-[x,y]+5
    if fmt=='dxf':
        doc=ezdxf.new('R2010',units=4)
        expected=[]
        for i,(k,p,closed) in enumerate(paths):
            if k not in doc.layers: doc.layers.add(k)
            vertices=dxf_vertices(models[i]) if i<len(models) else [(u,-v,0) for u,v in p]
            expected.append((k,vertices,closed))
            doc.modelspace().add_lwpolyline(vertices,format='xyb',close=closed,dxfattribs={'layer':k})
        f=io.StringIO()
        doc.write(f)
        copy=ezdxf.read(io.StringIO(f.getvalue()))
        if copy.units!=4: raise ValueError('DXF units')
        for entry,entity,(layer,p,closed) in zip(read_ascii(f.getvalue()),copy.modelspace(),expected,strict=True):
            if entry['count']!=len(p) or entry['layer']!=layer or entry['closed']!=closed or not np.allclose(entry['points'],p,rtol=0,atol=1e-7):
                raise ValueError('DXF tag verification')
            if entity.closed!=closed or layer!=entity.dxf.layer or not np.allclose(entity.get_points('xyb'),p,atol=1e-7,rtol=0): raise ValueError('DXF verification')
        return f.getvalue().encode()
    items=[(k,'#111111' if k in ('CUT','HOLE') else '#256599',.2,[(u-x,v-y) for u,v in p],closed,'') for k,p,closed in paths]
    if fmt=='svg' and models:
        return render(items,w,h,fmt,[svg_path(path,x,y) for path in models])
    if fmt=='png':
        if not 24<=dpi<=300 or w*h*(dpi/25.4)**2>25000000: raise ValueError('Preview resolution')
        image=np.zeros((int(h*dpi/25.4)+1,int(w*dpi/25.4)+1,4),np.uint8)
        for _,_,_,p,closed,_ in items: cv.polylines(image,[np.int32(np.array(p)*dpi/25.4)],closed,(120,110,35,255),2,cv.LINE_AA)
        return cv.imencode('.png',image)[1].tobytes()
    if fmt=='pdf':
        w=max(135,w)
        h=max(110,h)
        items.append(('scale','#000000',.2,[(4,5),(2,5),(2,105),(4,105)],False,''))
        items.extend([('scale','#000000',.2,[(5,h),(5,h+3),(105,h+3),(105,h)],False,''),('scale','#000000',0,[(5,h+10)],False,'X / Y 100 mm   Print actual size')])
        h+=15
    if fmt not in ('svg','pdf','a4','a3'): raise ValueError('Format')
    return render(items,w,h,fmt)
