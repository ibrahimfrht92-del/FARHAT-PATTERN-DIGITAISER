"""Derive independent open seam guides without changing the cutting outline."""
from math import dist, isfinite
from shapely.geometry import LineString, Point

INVALID = "Invalid edge seam / بدل ضلع غير صالح"


def edge_seams(pattern, outline):
    entries = pattern.get("edge_allowances", [])
    if not isinstance(entries, list) or len(entries) > 128:
        raise ValueError(INVALID)
    if entries and pattern.get("offset"):
        raise ValueError("Use either the whole seam or edge seams / استخدم بدل الخياطة الكلي أو بدل الأضلاع")
    if not entries:
        return []
    nodes = pattern.get("paths", [None])[0] if pattern.get("paths") else None
    if nodes is None:
        nodes = [{"p": point, "k": "L"} for point in pattern["rings"][0]]
    curved = {(tuple(n["p"]),tuple(nodes[(i+1)%len(nodes)]["p"])):n for i,n in enumerate(nodes) if n["k"] in ("A","B","C")}
    straight = {(tuple(n["p"]), tuple(nodes[(i+1) % len(nodes)]["p"]))
                for i, n in enumerate(nodes) if n["k"] == "L"}
    side = 1 if outline.exterior.is_ccw else -1
    guides = []
    used = set()
    for entry in entries:
        if not isinstance(entry, dict) or entry.keys() - {"curve","join"} != {"a", "b", "width"}:
            raise ValueError(INVALID)
        if "join" in entry and entry["join"] is not True:
            raise ValueError(INVALID)
        a, b, width = entry["a"], entry["b"], entry["width"]
        if any(not isinstance(p, list) or len(p) != 2 or not all(
            type(v) in (int, float) and isfinite(v) for v in p) for p in (a, b)):
            raise ValueError(INVALID)
        if type(width) not in (int, float) or not 0.01 <= width <= 100:
            raise ValueError(INVALID)
        edge = (tuple(a), tuple(b))
        node=curved.get(edge)
        if (node and entry.get("curve")!=node["k"]) or (not node and (edge not in straight or "curve" in entry)):
            raise ValueError("Edge changed. Remove its seam before editing / تغيّر الضلع. أزل بدل الضلع قبل تعديله")
        if edge in used or dist(a,b) < 1e-8:
            raise ValueError(INVALID)
        used.add(edge)
        if node:
            from curves import flatten
            points=flatten([node,dict(p=b,k="L")],t=.005)
            line=LineString(points)
            guide=line.offset_curve(-side*width,join_style="mitre",mitre_limit=5)
            if (guide.is_empty or guide.geom_type!="LineString" or not guide.is_simple
                    or abs(dist(a,guide.coords[0])-width)>.01
                    or abs(dist(b,guide.coords[-1])-width)>.01
                    or abs(line.distance(guide)-width)>.01
                    or any(abs(line.distance(Point(p))-width)>.02 for p in guide.coords)):
                raise ValueError("Unsafe curve offset. Reduce width / قلل عرض بدل المنحنى")
        else:
            factor = side * width / dist(a,b)
            nx, ny = (b[1]-a[1])*factor, (a[0]-b[0])*factor
            guide = LineString([(x+nx,y+ny) for x,y in (a,b)])
        if guide.intersects(outline) or any(guide.intersects(other) for other in guides):
            raise ValueError("Seam crosses the outline or another guide / يتقاطع البدل مع الحدود أو مع بدل آخر")
        guides.append(guide)
    # Joining is opt-in for both incident guides. Preserve legacy open guides.
    result=[[list(p) for p in guide.coords] for guide in guides]
    starts={tuple(e["a"]):i for i,e in enumerate(entries) if e.get("join")}
    for i,e in enumerate(entries):
        j=starts.get(tuple(e["b"]))
        if not e.get("join") or j is None:
            continue
        u,v=guides[i].coords[-2:]
        w,z=guides[j].coords[:2]
        limit=5*max(e["width"],entries[j]["width"])
        def ray(a,b):
            k=limit/dist(a,b)
            return LineString([b,(b[0]+(b[0]-a[0])*k,b[1]+(b[1]-a[1])*k)])
        corner=ray(u,v).intersection(ray(z,w))
        if corner.is_empty or corner.geom_type!="Point" or corner.distance(Point(e["b"]))>limit:
            raise ValueError("Unsafe corner. Disable joining / ألغِ وصل الزاوية الحادة أو غير المتوافقة")
        tip=list(corner.coords[0])
        result[i].append(tip)
        result[j].insert(0,tip)
    if starts:
        joined=[LineString(points) for points in result]
        for i,line in enumerate(joined):
            if not line.is_simple or line.intersects(outline):
                raise ValueError(INVALID)
            for j,other in enumerate(joined[:i]):
                overlap=line.intersection(other)
                if overlap.is_empty:
                    continue
                if overlap.geom_type!="Point" or not (
                    (starts.get(tuple(entries[i]["b"]))==j and overlap.equals(Point(result[i][-1]))) or
                    (starts.get(tuple(entries[j]["b"]))==i and overlap.equals(Point(result[j][-1])))):
                    raise ValueError(INVALID)
    return result


def point_at(node,end,distance,length):
    """Point at a measured distance along the original segment in mm."""
    import numpy as np
    from curves import arc, spans, integrate
    p,q=np.array([node["p"],end],float)
    if not 0<=distance<=length or not length:
        raise ValueError("Mark outside edge / العلامة خارج الضلع")
    if node["k"]=="L":
        return (p+(q-p)*(distance/length)).tolist()
    if node["k"]=="A":
        from math import cos,sin
        c,_,s=arc(p,q,node["b"])
        t=s*distance/length
        return (c+np.array([[cos(t),-sin(t)],[sin(t),cos(t)]])@(p-c)).tolist()
    for cubic in spans(node,q):
        size=integrate(cubic)
        if distance>size:
            distance-=size
            continue
        lo,hi=0.,1.
        for _ in range(32):
            t=(lo+hi)/2
            a,b,c,d=cubic
            u,v,w=[(1-t)*x+t*y for x,y in ((a,b),(b,c),(c,d))]
            r,s=(1-t)*u+t*v,(1-t)*v+t*w
            last=(1-t)*r+t*s
            if integrate((a,u,r,last))<distance:
                lo=t
            else:
                hi=t
        return last.tolist()
    return q.tolist()


def match_edge(part,ref,distance):
    from curves import lengths
    if (part.get('calibration') or {}).get('units')=='px' or part['version']!=ref['version']:
        raise ValueError('Size or revision changed / حدد المقاسات وأعد اختيار النسخة')
    nodes=part['paths'][0] if part.get('paths') else [dict(k='L',p=p) for p in part['rings'][0]]
    index=ref['edge']
    if type(index)!=int or not 0<=index<len(nodes) or type(ref['reverse'])!=bool:
        raise ValueError(INVALID)
    count=ref.get('count',1)
    if type(count)!=int or not 1<=count<=len(nodes):
        raise ValueError('Check consecutive edge count / راجع عدد الأضلاع المتتابعة')
    chain=[nodes[(index+i)%len(nodes)] for i in range(count)]
    end=nodes[(index+count)%len(nodes)]['p']
    sizes=[v['length'] for v in lengths([chain+[dict(k='L',p=end)]])[0][:-1]]
    length=sum(sizes)
    if not 0<=distance<=length:
        raise ValueError('Mark outside chain / العلامة خارج السلسلة')
    remaining=length-distance if ref['reverse'] else distance
    for i,size in enumerate(sizes):
        if remaining<=size or i==count-1:
            hit=(index+i)%len(nodes)
            point=point_at(nodes[hit],nodes[(hit+1)%len(nodes)]['p'],min(size,remaining),size)
            return dict(id=part['id'],version=part['version'],edge=index,count=count,
                        reverse=ref['reverse'],length=length,point=point,mark_edge=hit)
        remaining-=size
