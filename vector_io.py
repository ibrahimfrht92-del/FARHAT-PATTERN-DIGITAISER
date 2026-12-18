"""Native SVG and DXF paths, and a separate reader for our ASCII DXF subset."""
from curves import arc,spans,flatten_cubic,np

def svg_path(path,x,y):
    def xy(p):return f'{p[0]-x},{p[1]-y}'
    d=['M'+xy(path[0]['p'])]
    for i,n in enumerate(path):
        p,q=np.array([n['p'],path[(i+1)%len(path)]['p']],float)
        if n['k']=='A':
            _,r,sweep=arc(p,q,n['b'])
            d.append(f'A{r},{r} 0 0 {int(sweep>0)} '+xy(q))
        elif n['k']=='L':d.append('L'+xy(q))
        else:
            for _,c,e,end in spans(n,q):d.append('C'+' '.join(map(xy,[c,e,end])))
    return ''.join(d)+'Z'

def dxf_vertices(path):
    # Y reflection reverses the signed angle and hence the bulge.
    vertices=[]
    for i,n in enumerate(path):
        p=n['p']
        if n['k'] in ('L','A'):
            vertices.append((p[0],-p[1],-n.get('b',0) if n['k']=='A' else 0))
        else:
            q=np.array(path[(i+1)%len(path)]['p'])
            flat=[]
            for cubic in spans(n,q):flatten_cubic(cubic,.02,flat)
            vertices.extend((u,-v,0) for u,v in flat)
    return vertices

def read_ascii(text):
    rows=text.splitlines()
    if len(rows)%2: raise ValueError('Odd DXF records')
    entities=[]
    unit=None
    entity=None
    previous=None
    section=False
    for k,v in zip(rows[0::2],rows[1::2]):
        code=int(k)
        if previous==(9,'$INSUNITS') and code==70:unit=int(v)
        if code==2 and v=='ENTITIES': section=True
        if code==0:
            entity=None
            if v=='ENDSEC':section=False
            if section:
                if v!='LWPOLYLINE':raise ValueError('Unexpected DXF entity')
                entity=dict(points=[])
                entities.append(entity)
        if entity is not None:
            if code==8:entity['layer']=v
            if code==70:entity['closed']=bool(int(v)&1)
            if code==90:entity['count']=int(v)
            if code==10:entity['points'].append([float(v),None,0.])
            if code==20:entity['points'][-1][1]=float(v)
            if code==42:entity['points'][-1][2]=float(v)
        previous=code,v
    if unit!=4 or not entities:raise ValueError('DXF units or missing entities')
    return entities
