"""Second pass over placed contours, independent of packing and placement code."""
import math
import numpy as np
from shapely.geometry import Polygon
from geometry import polygon


def cutting_shape(a,confirmed):
    base=polygon(a['rings'])
    if not (a.get('offset') or a.get('edge_allowances')):
        return base
    if not confirmed:
        raise ValueError('Confirm allowance as cutting path / أكّد استخدام البدل كحد قص')
    if a.get('offset'):
        from geometry import evaluate
        if a['offset']<0:
            raise ValueError('Inward guide is not an outer cut / البدل الداخلي ليس حد قص خارجي')
        shape=polygon(evaluate(a)['seams'])
    else:
        from upholstery import edge_seams
        entries=a['edge_allowances']
        if not all(e.get('join') for e in entries):
            raise ValueError('Join all outer guides / صِل كل بدلات المحيط')
        guides=edge_seams(a,base)
        lookup={tuple(e['a']):g for e,g in zip(entries,guides)}
        nodes=[n['p'] for n in a['paths'][0]] if a.get('paths') else a['rings'][0]
        ordered=[lookup.get(tuple(p)) for p in nodes]
        if not all(ordered) or any(g[0]!=ordered[i-1][-1] for i,g in enumerate(ordered)):
            raise ValueError('Open allowance chain / بدل غير مغلق')
        shape=polygon([[p for g in ordered for p in g[:-1]],*a['rings'][1:]])
    if not shape.covers(base) or len(shape.interiors)!=len(base.interiors):
        raise ValueError('Unsafe allowance / راجع البدل والفتحات')
    return shape


def short_gap(first,second,required):
    """Use a proven lower bound when GEOS rounds an exact axial gap down."""
    distance=first.distance(second)
    if not required or abs(distance-required)>1e-9:
        return distance<required
    from fractions import Fraction
    a,b,c,d=map(Fraction,first.bounds)
    x,y,X,Y=map(Fraction,second.bounds)
    dx=max(0,x-c,a-X)
    dy=max(0,y-d,b-Y)
    if dx*dx+dy*dy>=Fraction(required)**2:
        return False
    # For two axis-aligned rectangles this bound is the exact distance.
    if first.equals(first.envelope) and second.equals(second.envelope):
        return True
    return distance<required


def verify(items,rows,placed,material,width,length,margin,gap):
    if set(items)!=set(placed) or len(rows)!=len(items):
        return False
    seen={}
    for row in rows:
        key=row['key']
        if key in seen or key not in items:
            return False
        original,meta=items[key]
        actual=placed[key][0]
        if not actual.is_valid or len(actual.interiors)!=len(original.interiors):
            return False
        angle=row.get('angle',0)%360
        if angle and meta.get('grainRule')!='any' and not (angle==180 and meta.get('grainRule')=='half'):
            return False
        if row.get('mirror') and meta.get('mirrorRule')!='allow':
            return False
        t=math.radians(angle)
        c,s=math.cos(t),math.sin(t)
        matrix=np.array([[c,s],[-s,c]])
        if row.get('mirror'):
            matrix[0]*=-1
        shift=np.array([row['x'],row['y']])-(np.asarray(original.exterior.coords)@matrix).min(axis=0)
        for src,dst in zip([original.exterior,*original.interiors],[actual.exterior,*actual.interiors]):
            if len(src.coords)!=len(dst.coords) or not np.allclose(
                    np.asarray(src.coords)@matrix+shift,np.asarray(dst.coords),rtol=0,atol=1e-8):
                return False
        outer=Polygon(actual.exterior)
        x,y,X,Y=outer.bounds
        if min(x,y,width-X,length-Y)<margin or not outer.covered_by(material):
            return False
        if outer.distance(material.boundary)<margin or any(not outer.disjoint(h) for h in material.interiors):
            return False
        for prior in seen.values():
            if not outer.disjoint(prior) or short_gap(outer,prior,gap):
                return False
        seen[key]=outer
    return True
