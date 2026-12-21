import math,io
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm

# (layer, colour, stroke mm, points, closed, text). Zero stroke denotes fill.
def box(x,y,w,h,color,layer='board'):
    return layer,color,0,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],True,''

def render(items,w,h,fmt,native=()):
    if fmt=='svg':
        out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">']
        for i,(layer,c,t,p,closed,label) in enumerate(items):
            if label:
                out.append(f'<text x="{p[0][0]}" y="{p[0][1]}" font-size="5" fill="{c}">{label}</text>')
            else:
                d=native[i] if i<len(native) else 'M'+'L'.join(f'{x},{y}' for x,y in p)+('Z' if closed else '')
                out.append(f'<path class="{layer}" fill="{c if not t else "none"}" stroke="{c}" stroke-width="{t}" d="{d}"/>')
        return (''.join(out)+'</svg>').encode()
    tile=fmt in ('a4','a3')
    W,H={'a4':(210,297),'a3':(297,420)}.get(fmt,(w,h))
    dx,dy=(W-25,H-40) if tile else (w,h)
    b=io.BytesIO()
    pdf=Canvas(b,pagesize=(W*mm,H*mm))
    for j in range(math.ceil(h/dy)):
        for i in range(math.ceil(w/dx)):
            pdf.scale(mm,mm)
            pdf.saveState()
            if tile:
                clip=pdf.beginPath()
                clip.rect(10,25,dx+5,dy+5)
                pdf.clipPath(clip,stroke=0)
                pdf.translate(10-i*dx,H-10+j*dy)
            else:
                pdf.translate(0,H)
            for _,c,t,p,close,s in items:
                pdf.setFillColor(c)
                if s:
                    pdf.setFont('Helvetica',5)
                    pdf.drawString(p[0][0],-p[0][1],s)
                    continue
                pdf.setStrokeColor(c)
                pdf.setLineWidth(t)
                path=pdf.beginPath()
                path.moveTo(p[0][0],-p[0][1])
                for x,y in p[1:]: path.lineTo(x,-y)
                if close: path.close()
                pdf.drawPath(path,stroke=int(bool(t)),fill=int(not t))
            pdf.restoreState()
            if tile:
                pdf.setLineWidth(.15)
                for x in (10,10+dx):
                    for y in (30,H-10):
                        pdf.line(x-3,y,x+3,y)
                        pdf.line(x,y-3,x,y+3)
                pdf.setFont('Helvetica',3)
                pdf.drawString(10,16,f'Row {j+1}   Column {i+1}   |   Match crosses   |   Actual size 100%   |   Disable fit')
                pdf.line(10,9,110,9)
                for x in range(10,111,10): pdf.line(x,7,x,11)
                pdf.line(7,50,7,150)
                for y in range(50,151,10): pdf.line(6,y,8,y)
                pdf.drawString(115,8,'X / Y 100 mm')
            pdf.showPage()
    pdf.save()
    return b.getvalue()
