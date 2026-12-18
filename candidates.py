"""Whole-board evidence. No component is filtered solely because of its area."""
import cv2 as cv
import numpy as np
from calibration import A,D,corners

def check_edge(mask,s):
    pad=max(1,round(1.5*s))
    if any(cv.countNonZero(x) for x in (mask[:pad],mask[-pad:],mask[:,:pad],mask[:,-pad:])):
        raise ValueError('Paper or bright object at board edge. Reposition and retake.')

def exclude_markers(mask,r,ambiguous):
    s=r['px_mm']
    if len(r['detected'])!=12:
        raise ValueError('Missing marker — possible paper obstruction. Retake with all 12 visible.')
    regions=[]
    for i,q in enumerate(corners(r['board'])):
        # Physical quiet zone is one ArUco cell on each side.
        outer=q.mean(axis=0)+(q-q.mean(axis=0))*4/3
        lo=np.floor((outer.min(axis=0)-4)*s).astype(int)
        hi=np.ceil((outer.max(axis=0)+4)*s).astype(int)
        x,y=lo
        X,Y=hi
        if min(x,y)<0 or X>=mask.shape[1] or Y>=mask.shape[0]:
            raise ValueError('Marker exclusion outside board')
        tile=mask[y:Y,x:X]
        # Tiny V1 axis glyphs sometimes straddle the mask. Report these too.
        _,labels,stats,_=cv.connectedComponentsWithStats(tile)
        border=np.unique(np.r_[labels[0],labels[-1],labels[:,0],labels[:,-1]])
        if any(k and stats[k,cv.CC_STAT_AREA]>4*s*s for k in border):
            raise ValueError(f'Paper entering marker {i} exclusion. Separate and retake.')
        # Verify dark cell interiors independently of dictionary error correction.
        H=cv.getPerspectiveTransform(np.float32(q*s-lo),np.float32([[0,0],[120,0],[120,120],[0,120]]))
        sample=cv.warpPerspective(tile,H,(120,120),flags=cv.INTER_NEAREST)
        cells=sample.reshape(6,20,6,20)[:,4:16,:,4:16].mean(axis=(1,3))
        expected=A.generateImageMarker(D,i,6)
        if np.any((expected==0)&(cells>25)):
            raise ValueError(f'Possible obstruction inside marker {i}')
        regions.append([int(x),int(y),int(X),int(Y)])
    for x,y,X,Y in regions:
        mask[y:Y,x:X]=0
        ambiguous[y:Y,x:X]=0
    return regions

def find(g,r,threshold,strokes):
    s=r['px_mm']
    mask=cv.threshold(g,threshold,255,cv.THRESH_BINARY)[1]
    check_edge(mask,s)
    ambiguous=cv.inRange(g,91,threshold+5)
    board_workflow=r.get('method','aruco')=='aruco'
    regions=exclude_markers(mask,r,ambiguous) if board_workflow else []
    if cv.countNonZero(ambiguous)>g.size*.012 and not strokes:
        raise ValueError('Shadow or low paper contrast')
    for points,diameter,foreground in strokes:
        cv.polylines(mask,[np.int32(np.array(points)*s)],False,255 if foreground else 0,max(1,int(diameter*s)))
    check_edge(mask,s)
    if any(mask[y:Y,x:X].any() for x,y,X,Y in regions):
        raise ValueError('Brush crosses marker exclusion')
    info=r['components']=dict(confirmation_required=True,warnings=['verify_separation']+(['check_marker_zones'] if board_workflow else []),
        marker_masks_px=regions,uncertain=[],boxes_mm=[])
    if strokes: info['warnings'].append('manual_mask')
    contours,h=cv.findContours(mask,cv.RETR_CCOMP,cv.CHAIN_APPROX_SIMPLE)
    if not contours: raise ValueError('No bright components. Check paper contrast.')
    holes={}
    for i,parent in enumerate(h[0,:,3]):
        if parent>=0: holes.setdefault(parent,[]).append(contours[i])
    result=[]
    for i,c in enumerate(contours):
        if h[0,i,3]!=-1: continue
        x,y,w,l=[float(n/s) for n in cv.boundingRect(c)]
        box=[x,y,w,l]
        # V1.0 has white axis numerals. Flag possible text and keep its location.
        near_label=board_workflow and ((y+l<13 and (abs((x-7+50)%100-50)<13 or x>r["board"]["width"]-18)) or
                    (x+w<18 and abs((y+4+50)%100-50)<9))
        if near_label and w<14 and l<7:
            info['uncertain'].append(box)
            continue
        if cv.contourArea(c)==0:
            info['uncertain'].append(box)
            continue
        if cv.contourArea(c)<25*s*s and 'small' not in info['warnings']:
            info['warnings'].append('small')
        info['boxes_mm'].append(box)
        result.append([c,*holes.get(i,[])])
        if len(result)>100: raise ValueError('Over 100 candidates. Inspect and separate.')
    if info['uncertain']: info['warnings'].append('unresolved_marks')
    info['count']=len(result)
    if not result: raise ValueError('No traceable pieces. Check unresolved marks and contrast.')
    return result
