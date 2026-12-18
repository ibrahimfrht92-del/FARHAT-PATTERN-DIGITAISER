"""Derive independent open seam guides without changing the cutting outline."""
from math import dist, isfinite
from shapely.geometry import LineString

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
    straight = {(tuple(n["p"]), tuple(nodes[(i+1) % len(nodes)]["p"]))
                for i, n in enumerate(nodes) if n["k"] == "L"}
    side = 1 if outline.exterior.is_ccw else -1
    guides = []
    used = set()
    for entry in entries:
        if not isinstance(entry, dict) or entry.keys() != {"a", "b", "width"}:
            raise ValueError(INVALID)
        a, b, width = entry["a"], entry["b"], entry["width"]
        if any(not isinstance(p, list) or len(p) != 2 or not all(
            type(v) in (int, float) and isfinite(v) for v in p) for p in (a, b)):
            raise ValueError(INVALID)
        if type(width) not in (int, float) or not 0.01 <= width <= 100:
            raise ValueError(INVALID)
        edge = (tuple(a), tuple(b))
        if edge not in straight:
            raise ValueError("Edge changed. Remove its seam before editing / تغيّر الضلع. أزل بدل الضلع قبل تعديله")
        if edge in used or dist(a,b) < 1e-8:
            raise ValueError(INVALID)
        used.add(edge)
        factor = side * width / dist(a,b)
        nx, ny = (b[1]-a[1])*factor, (a[0]-b[0])*factor
        guide = LineString([(x+nx,y+ny) for x,y in (a,b)])
        if guide.intersects(outline) or any(guide.intersects(other) for other in guides):
            raise ValueError("Seam crosses the outline or another guide / يتقاطع البدل مع الحدود أو مع بدل آخر")
        guides.append(guide)
    return [[list(p) for p in guide.coords] for guide in guides]
