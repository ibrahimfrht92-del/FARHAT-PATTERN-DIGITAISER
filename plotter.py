"""Generic absolute pen plot, full scale. Never sends commands to equipment."""
from shapely.geometry import LineString
from geometry import polygon


def pen_plot(paths,units=40):
    if units not in (20,40):
        raise ValueError('Select device units / اختر وحدات الراسم')
    x0=min(x for _,pts,_ in paths for x,y in pts)
    y0=max(y for _,pts,_ in paths for x,y in pts)
    result=['IN','PA']
    group=[]
    for layer,pts,closed in paths:
        pen=1 if layer in ('CUT','HOLE') else 2
        points=[(round((x-x0)*units),round((y0-y)*units)) for x,y in pts]
        if max(max(p) for p in points)>2147483647 or any(a==b for a,b in zip(points,points[1:])):
            raise ValueError('Plot resolution loses detail / دقة الراسم تفقد تفاصيل')
        if closed:
            if points[0]==points[-1] or not LineString(points+[points[0]]).is_ring:
                raise ValueError('Invalid rounded outline / حدود غير صالحة بعد تقريب الراسم')
            if layer=='CUT':
                if group:
                    polygon(group)
                group=[points]
            elif layer=='HOLE':
                group.append(points)
            points=points+[points[0]]
        result.extend([f'SP{pen}', 'PU%d,%d'%points[0]])
        result.extend('PD%d,%d'%p for p in points[1:])
        result.append('PU')
    if group:
        polygon(group)
    return (';'.join(result)+';SP0;').encode('ascii')
