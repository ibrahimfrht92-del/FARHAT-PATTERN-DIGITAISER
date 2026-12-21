"""Reproject the saved drawing, preserving its immutable source revision."""
import math
import numpy as np
from curves import flatten, line_nodes
from geometry import polygon

ERROR = 'Check dimensions and shape / راجع المقاسات وشكل القطعة'
TOL = .02


def size(piece, data):
    unit = {'cm': 10, 'mm': 1, 'in': 25.4}[data['unit']]
    ref=data.get('reference')
    if ref is not None:
        old=piece['calibration']
        pts=np.asarray(ref['points'],float)
        extent=[old['board'][key] for key in ('width','height')]
        if (old.get('units')!='px' or ref.get('flat') is not True or pts.shape!=(2,2)
                or not np.isfinite(pts).all() or np.any(pts<0) or np.any(pts>extent)
                or math.dist(*pts)<1 or data['axis']!='x'):
            raise ValueError(ERROR)
        ratio=float(ref['length'])*unit/math.dist(*pts)
        left,top,right,bottom=polygon(piece['rings']).bounds
        w,h=(right-left)*ratio,(bottom-top)*ratio
    else:
        w, h = [float(data[k])*unit for k in ('length', 'width')]
    if data['axis'] == 'y':
        w, h = h, w
    if not all(0 < x < 10000 for x in (w,h)):
        raise ValueError(ERROR)
    x, y, u, v = polygon(piece['rings']).bounds
    sx, sy = w/(u-x), h/(v-y)
    if math.isclose(sx, sy, rel_tol=1e-10):
        sy = sx
    elif data.get('stretch') is not True:
        raise ValueError('Confirm change of proportions / وافق على تغيير نسب الشكل')
    old = piece['calibration']
    board = old['board']
    report = dict(method='dimensions', units='mm', warnings=['operator_measurement'],
                  board=dict(width=board['width']*sx,height=board['height']*sy),
                  profile=None, scale=[sx,sy], input_unit=data['unit'], axis=data['axis'],
                  requested_mm=[w,h], components=old.get('components'))
    if ref is not None:
        report['distance_reference']=dict(points=pts.tolist(),mm=float(ref['length'])*unit,flat=True)
    transform(piece, np.diag([sx,sy,1]), report)
    a,b,c,d = polygon(piece['rings']).bounds
    if max(abs(c-a-w), abs(d-b-h)) > .05:
        raise ValueError('Deviation exceeds 0.05 mm. Review curves / الانحراف تجاوز ٠٫٠٥ مم. راجع المنحنيات')


def transform(piece, matrix, report):
    # Bound magnification throughout the image using the Jacobian numerator
    # (affine per entry) and the smallest homogeneous denominator at corners.
    board = piece['calibration']['board']
    corners = np.array([[x,y,1] for x in (0,board['width']) for y in (0,board['height'])])
    projected = corners @ matrix.T
    if np.min(projected[:,2])*np.max(projected[:,2]) <= 0:
        raise ValueError(ERROR)
    numerator = [matrix[:2,:2]*z - np.outer([x,y],matrix[2,:2]) for x,y,z in projected]
    bound = max(np.linalg.norm(n) for n in numerator)/min(abs(projected[:,2]))**2
    affine = not matrix[2,:2].any()
    uniform = affine and np.array_equal(matrix[:2,:2],np.eye(2)*matrix[0,0])

    def points(row):
        coords = np.asarray(row,float)
        result = coords @ matrix[:,:2].T + matrix[:,2]
        if np.any(result[:,2]*projected[0,2] <= 0):
            raise ValueError(ERROR)
        return (result[:,:2]/result[:,2,None]).tolist()

    def convert(path):
        converted = []
        for i,node in enumerate(path):
            kind = node['k']
            if kind != 'L' and (not affine or (kind=='A' and not uniform)):
                end = path[(i+1)%len(path)]['p']
                if not affine:
                    coords = [node[k] for k in ('p','c','d','e') if k in node]+[end]
                    if np.any(np.array(coords)<0) or np.any(np.array(coords)>[board['width'],board['height']]):
                        raise ValueError(ERROR)
                if bound > TOL/.0001:
                    raise ValueError('Curve tolerance exceeded / راجع المنحنى لتجاوز السماحية')
                samples = flatten([node,dict(p=end,k='L')],min(.1,TOL/bound))[:-1]
                converted.extend(line_nodes(points(samples)))
                report['curve_tolerance_mm'] = TOL
            else:
                copy = {k:v for k,v in node.items() if k!='parent'}
                for key in ('p','c','d','e'):
                    if key in node:
                        copy[key] = points([node[key]])[0]
                converted.append(copy)
        return converted

    paths = piece.get('paths') or [line_nodes(r) for r in piece['rings']]
    piece['paths'] = [convert(path) for path in paths]
    piece['rings'] = [flatten(path) for path in piece['paths']]
    for entity in piece.get('construction',[]):
        entity['nodes'] = convert(entity['nodes'])
    for edge in piece.get('edge_allowances',[]):
        edge['a'],edge['b'] = points([edge['a'],edge['b']])
    piece['lines'] = [[layer,points(row)] for layer,row in piece['lines']]
    for key in ('raw','extracted'):
        if piece.get(key):
            piece[key] = [points(r) for r in piece[key]]
    components = report.get('components')
    if components:
        boxes = []
        for x,y,w,h in components['boxes_mm']:
            corners = np.array(points([[x,y],[x+w,y],[x,y+h],[x+w,y+h]]))
            boxes.append([*corners.min(axis=0),*np.ptp(corners,axis=0)])
        components['boxes_mm'] = boxes
        components['uncertain'] = [points([p[:2]])[0]+p[2:] for p in components['uncertain']]
    for feature in piece.get('fine_features',[]):
        if 'position' in feature:
            feature['position'] = points([feature['position']])[0]
    report['source_revision'] = piece['version']
    piece.update(calibration=report, reviewed=False, physical={}, transformed=True)
