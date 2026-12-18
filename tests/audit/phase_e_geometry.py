"""Independent seam cases using known coordinates and exact readback."""
from geometry import polygon
from upholstery import edge_seams


def document(points, a, b, width):
    return dict(rings=[points], edge_allowances=[dict(a=a,b=b,width=width)])


def rejects(label, pattern):
    try:
        edge_seams(pattern,polygon(pattern['rings']))
    except ValueError:
        print(f'PASS rejected {label}')
    else:
        raise AssertionError(f'Accepted {label}')


def main():
    ccw=[[0,0],[40,0],[40,30],[0,30]]
    for points,a,b,w,expected in [
        (ccw,[0,0],[40,0],5,[[0,-5],[40,-5]]),
        (ccw[::-1],[40,0],[0,0],5,[[40,-5],[0,-5]]),
    ]:
        assert edge_seams(document(points,a,b,w),polygon([points]))==[expected]
    print('PASS clockwise and counter-clockwise rings offset the same side to the exterior')
    rejects('curved source edge',dict(document(ccw,ccw[0],ccw[1],5),paths=[[
        dict(p=ccw[0],k='A',b=.2),*(dict(p=p,k='L') for p in ccw[1:])
    ]]))
    notch=[[0,0],[40,0],[40,30],[25,30],[25,15],[15,15],[15,30],[0,30]]
    rejects('seam crossing the opposite wall of a concavity',document(notch,notch[3],notch[4],11))
    rejects('simultaneous whole seam and per-edge seam',dict(document(ccw,ccw[0],ccw[1],5),offset=5))
    mixed=document(notch,notch[3],notch[4],5)
    mixed['edge_allowances'].append(dict(a=notch[5],b=notch[6],width=5))
    rejects('overlapping independent seam guides',mixed)


if __name__=='__main__':
    main()
