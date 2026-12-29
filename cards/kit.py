import math,re,base64,io
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from materialyoucolor.palettes.tonal_palette import TonalPalette
import os; D=os.path.dirname(os.path.abspath(__file__))
_blob={n:hb.Face(hb.Blob.from_file_path(f'{D}/fonts/{n}.ttf')) for n in ('Unbounded','Onest','Mono')}
_fonts={}
from en import EN
LANG='ru'
def tr(t):
    if LANG=='ru': return t
    assert t in EN or not re.search('[А-Яа-яЁё№]',t),f'no English for: {t}'
    return EN.get(t,t)
def font(n,w):
    if (n,w) not in _fonts: f=hb.Font(_blob[n]); f.set_variations({'wght':w}); _fonts[n,w]=f
    return _fonts[n,w]
def shape(t,n,w):
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(font(n,w),b,{'kern':True,'liga':True}); return b
def width(t,n,w,s,ls=0):
    t=tr(t); return sum(p.x_advance for p in shape(t,n,w).glyph_positions)*s/_blob[n].upem+ls*len(t)
def wrap(t,n,w,s,mw):
    L=[]; cur=''
    for x in tr(t).split(' '):
        c=(cur+' '+x).strip()
        if cur and width(c,n,w,s)>mw: L.append(cur); cur=x
        else: cur=c
    return L+[cur]
P={'c':(206,.85),'b':(256,.95),'v':(297,1.05),'r':(345,.95)}  # hues Monet finds in the avatar
def tone(k,t,c=48): h,m=P[k]; return '#%06X'%(TonalPalette.from_hue_and_chroma(h,c*m).tone(t)&0xffffff)
def theme(dark):
    T={'dark':dark}
    T.update(card=tone('v',11,18),card2=tone('v',17,20),text=tone('v',93,10),soft=tone('v',79,16),line=tone('v',30,20)) if dark else T.update(card=tone('v',95,12),card2=tone('v',90,18),text=tone('v',12,24),soft=tone('v',36,18),line=tone('v',82,16))
    for k in P: T[k]=dict(box=tone(k,16,30),chip=tone(k,26,34),chipt=tone(k,92,18),acc=tone(k,80,46),on=tone(k,18,40),title=tone(k,92,22),body=tone(k,82,16)) if dark else dict(box=tone(k,93,20),chip=tone(k,84,30),chipt=tone(k,18,34),acc=tone(k,42,52),on=tone(k,98,6),title=tone(k,16,40),body=tone(k,32,20))
    return T
class Svg:
    def __init__(s,w,h,label): s.w,s.h,s.label=w,h,tr(label); s.defs=[]; s.css=[]; s.out=[]; s.g={}
    def add(s,x): s.out.append(x)
    def style(s,x):
        if x not in s.css: s.css.append(x)
    def text(s,x,y,t,n='Onest',w=500,size=18,fill='#fff',anchor='start',ls=0,extra=''):
        t=tr(t)
        if anchor!='start': tw=width(t,n,w,size,ls); x-=tw if anchor=='end' else tw/2
        k=size/_blob[n].upem; b=shape(t,n,w); cx=0; o=[]
        for i,p in zip(b.glyph_infos,b.glyph_positions):
            key=(n,w,i.codepoint)
            if key not in s.g:
                pen=SVGPathPen(None,ntos=lambda v:str(round(v))); font(n,w).draw_glyph_with_pen(i.codepoint,pen); d=pen.getCommands(); s.g[key]=f'g{len(s.g)}' if d else ''
                if d: s.defs.append(f'<path id="{s.g[key]}" d="{d}"/>')
            if s.g[key]: o.append(f'<use href="#{s.g[key]}" x="{round(cx+p.x_offset)}"/>')
            cx+=p.x_advance+ls/k
        s.add(f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" fill="{fill}"{extra}>{"".join(o)}</g>'); return cx*k
    def para(s,x,y,t,mw,lh,**k):
        L=wrap(t,k.get('n','Onest'),k.get('w',500),k.get('size',18),mw)
        for i,l in enumerate(L): s.text(x,y+i*lh,l,**k)
        return y+(len(L)-1)*lh
    def rect(s,x,y,w,h,r,fill,extra=''): s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"{extra}/>')
    def icon(s,name,x,y,size,fill): s.add(f'<path transform="translate({x:.1f} {y:.1f}) scale({size/24:.4f})" fill="{fill}" d="{ICON[name]}"/>')
    def done(s):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{s.label}"><title>{s.label}</title>'
          f'<style>{"".join(s.css)}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><defs>{"".join(s.defs)}</defs>{"".join(s.out)}</svg>')
def polar(cx,cy,f,n=144):
    pts=[(cx+f(a)*math.cos(a),cy+f(a)*math.sin(a)) for a in (2*math.pi*i/n for i in range(n))]; d=f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    for i in range(n):
        p0,p1,p2,p3=pts[i-1],pts[i],pts[(i+1)%n],pts[(i+2)%n]
        d+='C'+' '.join(f'{v:.1f}' for v in (p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6,p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6,*p2))
    return d+'Z'
def cookie(cx,cy,r,n,a=.07,rot=0): return polar(cx,cy,lambda t:r*(1-a+a*math.cos(n*(t-rot))),max(72,n*12))
def glint(x,y,r,k=.16): return f'M{x} {y-r}Q{x+r*k:.1f} {y-r*k:.1f} {x+r} {y}Q{x+r*k:.1f} {y+r*k:.1f} {x} {y+r}Q{x-r*k:.1f} {y+r*k:.1f} {x-r} {y}Q{x-r*k:.1f} {y-r*k:.1f} {x} {y-r}Z'
ICON={f[:-4]:' '.join(re.findall(r' d="([^"]+)"',open(f'{D}/icons/{f}',encoding='utf-8').read())) for f in os.listdir(f'{D}/icons')}

TURN='.tn{animation:tn 48s linear infinite;transform-box:fill-box;transform-origin:center}@keyframes tn{to{transform:rotate(360deg)}}'
