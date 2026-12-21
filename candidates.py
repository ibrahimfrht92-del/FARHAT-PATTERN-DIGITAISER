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

def paper_threshold(gray, report):
    """Estimate ink/background and paper levels without filtering boundary pixels."""
    h,w=gray.shape
    x,y,right,bottom=report.get('region') or (0,0,w,h)
    if not (0<=x<right<=w and 0<=y<bottom<=h and right-x>=8 and bottom-y>=8):
        raise ValueError('Expand selection / وسّع التحديد')
    tile=gray[y:bottom,x:right]
    if report.get('paper_level') is not None:
        return report['paper_level']
    # Bounded statistics only. Every pixel still participates in segmentation.
    step=max(1,int(np.sqrt(tile.size/300000)))
    sample=cv.resize(tile,(max(1,tile.shape[1]//step),max(1,tile.shape[0]//step)),interpolation=cv.INTER_AREA) if step>1 else tile
    rim=np.concatenate([a.ravel() for a in (tile[:4],tile[-4:],tile[:,:4],tile[:,-4:])])
    background=np.median(rim)
    bright=np.percentile(sample,99.5)
    if bright-background<12:
        raise ValueError('Low contrast. Select the piece or adjust paper level / التباين ضعيف، حدّد القطعة أو اضبط تمييز الورق')
    split=cv.threshold(sample,0,255,cv.THRESH_BINARY|cv.THRESH_OTSU)[0]
    low=sample[sample<=split]
    high=sample[sample>split]
    if not low.size or not high.size:
        raise ValueError('No distinct paper. Adjust paper level / اضبط تمييز الورق')
    # Mid-gap keeps dim paper under a shadow. Repeated bright border lines
    # below the paper peak indicate a possible printed grid.
    level=(np.percentile(low,99)+np.percentile(high,1))/2
    ink=np.percentile(rim,97)
    if background+15<ink<bright-10 and ink>=level:
        level=(ink+bright)/2
        report['printed_background']=True
    if low.max()<145<high.min() and ink<145:
        level=145
    report['paper_level']=int(level)
    return int(level)


def find(g,r,threshold,strokes):
    s=r['px_mm']
    mask=cv.threshold(g,threshold,255,cv.THRESH_BINARY)[1]
    free=r.get('method')=='free'
    if not free:
        check_edge(mask,s)
    ambiguous=None if free else cv.inRange(g,91,threshold+5)
    board_workflow=r.get('method','aruco')=='aruco'
    regions=exclude_markers(mask,r,ambiguous) if board_workflow else []
    if not free and cv.countNonZero(ambiguous)>g.size*.012 and not strokes:
        raise ValueError('Shadow or low paper contrast')
    # Brightness separation may succeed even when a pen stroke looks like a slot.
    # Apply the same evidence check before manual overrides. Never modify calibrated masks.
    if free and r.get('check_surface_ink') and not r.get('exterior_review'):
        x,y,right,bottom=r.get('region') or (0,0,g.shape[1],g.shape[0])
        plane=g[y:bottom,x:right]
        rim=np.r_[plane[0],plane[-1],plane[:,0],plane[:,-1]]
        edits=ink_proposals(mask[y:bottom,x:right],plane,np.median(rim),clear_frame=True)
        if edits:
            r['exterior_review']=dict(level=threshold,ink=len(edits),
                unresolved=[[x+a,y+b,w,h] for a,b,w,h in edits])
    for points,diameter,foreground in strokes:
        cv.polylines(mask,[np.int32(np.array(points)*s)],False,255 if foreground else 0,max(1,int(diameter*s)))
    if free:
        x,y,right,bottom=r.get('region') or (0,0,mask.shape[1],mask.shape[0])
        roi=mask[y:bottom,x:right]
        if any(cv.countNonZero(edge) for edge in (roi[0],roi[-1],roi[:,0],roi[:,-1])):
            raise ValueError('Outline touches frame. Expand selection or retake / الحدود تلامس الحافة، وسّع التحديد أو أعد التصوير')
        mask[:y]=mask[bottom:]=0
        mask[:,:x]=mask[:,right:]=0
    else:
        check_edge(mask,s)
    if any(mask[y:Y,x:X].any() for x,y,X,Y in regions):
        raise ValueError('Brush crosses marker exclusion')
    info=r['components']=dict(confirmation_required=True,warnings=['verify_separation']+(['check_marker_zones'] if board_workflow else []),
        marker_masks_px=regions,uncertain=[],boxes_mm=[])
    if r.get('exterior_review'):
        info['exterior_only']=True
        review=r['exterior_review']
        info['ink_regions']=review.get('ink',0)
        info['uncertain'].extend(review['unresolved'])
    if r.get('printed_background'): info['warnings'].append('printed_background')
    if r.get('region'): info['warnings'].append('selected_region')
    if strokes: info['warnings'].append('manual_mask')
    contours,h=cv.findContours(mask,cv.RETR_CCOMP,cv.CHAIN_APPROX_SIMPLE)
    if not contours: raise ValueError('No bright components. Check paper contrast.')
    holes={}
    for i,parent in enumerate(h[0,:,3]):
        if parent<0:
            continue
        contour=contours[i]
        # A lone near-threshold pixel cannot establish a cutting hole.
        # Keep its location for review. Never smooth connected edges or brush edits.
        if free and len(contour)==4:
            x,y,w,hole_height=cv.boundingRect(contour)
            if w==hole_height==3 and 0<=threshold-int(g[y+1,x+1])<=3:
                info['uncertain'].append([x+1,y+1,1,1])
                continue
        holes.setdefault(parent,[]).append(contour)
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


def colour_evidence(rgb, report, strokes):
    """Use paper/background colour samples, or saturation on a neutral surround."""
    h,w=rgb.shape[:2]
    x,y,u,v=report.get('region') or (0,0,w,h)
    samples=[[],[]]
    for points,_,fg in strokes:
        for a,b in points[::max(1,len(points)//100)]:
            samples[int(bool(fg))].append(rgb[min(h-1,int(b)),min(w-1,int(a))])
    if all(samples):
        bg,fg=[np.median(s,axis=0) for s in samples]
        axis=fg-bg
        if np.linalg.norm(axis)<15:
            raise ValueError('Choose more distinct samples / اختر لونين أوضح للورق والخلفية')
        axis*=160/(axis@axis)
        level=128-(fg+bg)@axis/2
        score=cv.transform(rgb,np.float32([[*axis,level]]))
    else:
        score=cv.cvtColor(rgb,cv.COLOR_RGB2HSV)[:,:,1].copy()
        tile=score[y:v,x:u]
        rim=np.r_[tile[0],tile[-1],tile[:,0],tile[:,-1]]
        base=np.percentile(rim,95)
        peak=np.percentile(tile[::3,::3],95)
        if peak-base<30:
            return None
        report['paper_level']=int((peak+base)/2)
    return score


def warm_draft(rgb, report, strokes):
    """Low-chroma cream paper on neutral metal. Keep neutral openings supported by board colour."""
    h,w=rgb.shape[:2]
    x,y,u,v=report.get('region') or (0,0,w,h)
    if not (0<=x<u<=w and 0<=y<v<=h and min(u-x,v-y)>=8):
        return
    tile=rgb[y:v,x:u]
    sample=tile[::4,::4]
    b=cv.cvtColor(sample,cv.COLOR_RGB2LAB)[:,:,2]
    rim=np.r_[b[0],b[-1],b[:,0],b[:,-1]]
    if not (124<=np.median(rim)<=132 and 138<=np.percentile(b,90)<=155):
        return
    lab=cv.cvtColor(tile,cv.COLOR_RGB2LAB)
    light,channel=lab[:,:,0],lab[:,:,2]
    board_light=np.median(np.r_[light[0],light[-1],light[:,0],light[:,-1]])
    level=135
    samples=[[],[]]
    for points,_,fg in strokes:
        for a,c in points:
            if x<=a<u and y<=c<v:
                samples[int(bool(fg))].append(channel[int(c)-y,int(a)-x])
    if all(samples):
        dark,paper=map(np.median,samples)
        if paper-dark<5:
            return
        level=max(135,round((dark+paper)/2))
    mask=cv.threshold(cv.medianBlur(channel,5),level,255,cv.THRESH_BINARY)[1]
    mask=cv.medianBlur(mask,5)
    ink=ink_proposals(mask,light,board_light)
    contours,tree=cv.findContours(mask,cv.RETR_CCOMP,cv.CHAIN_APPROX_SIMPLE)
    if not contours:
        return
    areas=[cv.contourArea(c) for c in contours]
    largest=max(areas)
    if largest<mask.size*.06:
        return
    result=np.zeros((h,w),np.uint8)
    uncertain=[[x+a,y+d,b,c] for a,d,b,c in ink]
    openings=[]
    for i,c in enumerate(contours):
        a,d,width,height=cv.boundingRect(c)
        border=a==0 or d==0 or a+width==u-x or d+height==v-y
        parent=tree[0,i,3]
        if parent>=0 and areas[parent]>=largest*.01 and min(width,height)>=7:
            # A neutral core matching the board is positive evidence of a hole.
            roi=np.s_[d:d+height,a:a+width]
            hole=np.zeros((height,width),np.uint8)
            cv.drawContours(hole,[c],0,255,-1,offset=(-a,-d))
            core=(mask[roi]==0)&(hole>0)
            if core.sum()>=20:
                matches=(np.abs(light[roi][core]-board_light)<25)&(channel[roi][core]<=132)
                if matches.mean()>.85:
                    openings.append((roi,core))
        if parent>=0 or areas[i]<largest*(.1 if border else .01):
            uncertain.append([x+a,y+d,width,height])
            continue
        # Never trim a selected outline at a crop or image edge.
        if border:
            raise ValueError('Outline touches frame. Expand selection / وسّع التحديد حول القطعة')
        cv.drawContours(result,[c],0,255,-1,offset=(x,y))
    for roi,core in openings:
        result[y:v,x:u][roi][core]=0
    report['exterior_review']=dict(level=level,unresolved=uncertain,ink=len(ink),holes=len(openings))
    report['paper_level']=128
    return result


def ink_proposals(mask,light,board_light,clear_frame=False):
    """Only consider long dark marks bracketed by the same sheet across a short gap."""
    if board_light<145 or not mask.any() or clear_frame and any(np.any(edge) for edge in (mask[0],mask[-1],mask[:,0],mask[:,-1])):
        return []
    external=cv.findContours(mask,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]
    if not external:
        return []
    # An isolated paper speck on the table must not act as the opposite bank.
    sheet=np.zeros_like(mask)
    cv.drawContours(sheet,[max(external,key=cv.contourArea)],0,255,-1)
    sheet &= mask
    dark=cv.inRange(light,0,min(115,int(board_light)-42))
    edits=[]
    for axis in [(35,1),(1,35)]:
        kernel=cv.getStructuringElement(cv.MORPH_RECT,axis)
        gap=cv.morphologyEx(sheet,cv.MORPH_CLOSE,kernel,borderType=cv.BORDER_CONSTANT,borderValue=0)-sheet
        support=cv.dilate(dark,cv.getStructuringElement(cv.MORPH_RECT,tuple(17 if d>1 else 1 for d in axis)))
        bridges=gap&support
        for c in cv.findContours(bridges,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]:
            x,y,w,h=cv.boundingRect(c)
            if max(w,h)<=60 or min(w,h)>max(w,h)*.55:
                continue
            local=np.zeros((h,w),np.uint8)
            cv.drawContours(local,[c],0,255,-1,offset=(-x,-y))
            local &= bridges[y:y+h,x:x+w]
            if cv.countNonZero(local&dark[y:y+h,x:x+w])<.10*cv.countNonZero(local):
                continue
            mask[y:y+h,x:x+w]|=local
            edits.append([x,y,w,h])
    return edits
