"""Small SVG primitives and deterministic lettering for print / live-type editions."""
from functools import lru_cache
from pathlib import Path
from html import escape
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
import json, os

BASE = Path(__file__).resolve().parent
CFG = json.loads((BASE/'config.json').read_text('utf-8'))
DATA = json.loads((BASE/'data'/'walk.json').read_text('utf-8'))
assert DATA['stops']==[s[0] for s in CFG['stops']]
P,I,R = CFG['road'],CFG['label'],'#D75D43'
B,T = CFG['blue'],CFG['teal']

def f(v):
    if isinstance(v,str): return v
    return f'{float(v):.2f}'.rstrip('0').rstrip('.')

def tr(x,y,k=1,a=0,ky=None):
    return f'translate({f(x)} {f(y)})'+(f' rotate({f(a)})' if a else '')+(f' scale({f(k)}{(" "+f(ky)) if ky!=None else ""})' if k!=1 or ky!=None else '')

def style(fill,stroke,sw,extra):
    return f' fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{f(sw)}"' if stroke else '')+(' '+extra if extra else '')

def path(d, fill=I, stroke=None, sw=1, extra=''):
    return f'<path d="{d}"{style(fill,stroke,sw,extra)}/>'

def line(d, stroke=I, sw=1, extra=''):
    return path(d,'none',stroke,sw,extra)

def rule(x1,y1,x2,y2,col=I,w=1,extra=''):
    return line(f'M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}',col,w,extra)

def rect(x,y,w,h,col=I,stroke=None,sw=1,r=0,extra=''):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"'+(f' rx="{f(r)}"' if r else '')+style(col,stroke,sw,extra)+'/>'

def dot(x,y,r,col=I,stroke=None,sw=1,extra=''):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}"'+style(col,stroke,sw,extra)+'/>'

def ellipse(x,y,rx,ry,col=I,stroke=None,sw=1,extra=''):
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}"'+style(col,stroke,sw,extra)+'/>'

def group(body,transform='',ident='',label='',extra=''):
    attr = (f' id="{ident}"' if ident else '')+(f' transform="{transform}"' if transform else '')
    if label:
        attr+=f' inkscape:label="{escape(label)}" aria-label="{escape(label)}"'
    return '<g'+attr+(' '+extra if extra else '')+'>'+(''.join(body) if not isinstance(body,str) else body)+'</g>'

def layer(body,ident,label):
    return '\n'+group(body,ident=ident,label=label,extra='inkscape:groupmode="layer"')+'\n'

def xy_path(points, close=False):
    return 'M'+' '.join(f'{f(x)} {f(y)}' for x,y in points)+('Z' if close else '')

def place(body,x,y,k=1,a=0,ky=None):
    return group(body,tr(x,y,k,a,ky))

# Each label is converted from the same typesetting pass in either edition.
# No proprietary font binaries or font files are embedded in the SVG.
fonts = {
    'sans-note': ('NotoSansSC-VF.ttf','Noto Sans SC',490),
    'medium': ('NotoSansSC-VF.ttf','Noto Sans SC',650),
    'black': ('Artifakt Element Black.ttf','Artifakt Element',900),
    'bold': ('Artifakt Element Bold.ttf','Artifakt Element',700),
    'latin': ('Artifakt Element Medium.ttf','Artifakt Element',500),
}
font_roots = [Path(os.environ.get('HANKOU_FONTS','fonts')),
              Path(os.environ.get('LOCALAPPDATA','.'))/'Microsoft'/'Windows'/'Fonts',
              Path('C:/Windows/Fonts')]
OUTLINE=True
@lru_cache(None)
def face(key):
    name,_,weight = fonts[key]
    file = next((p/name for p in font_roots if (p/name).exists()),None)
    if not file: raise FileNotFoundError(f'Set HANKOU_FONTS to the folder that contains {name}.')
    ff = TTFont(file,lazy=True)
    glyphs=ff.getGlyphSet(location={'wght':weight} if 'fvar' in ff else None)
    return ff,glyphs,ff.getBestCmap(),ff['head'].unitsPerEm

@lru_cache(None)
def letter(key,char):
    ff,glyphs,cmap,em=face(key)
    if ord(char) not in cmap: raise ValueError(f'Missing glyph for {char} / {key}')
    glyph=glyphs[cmap[ord(char)]]
    pen=SVGPathPen(glyphs,ntos=lambda x:f(round(float(x),1)))
    glyph.draw(pen)
    return glyph.width/em,pen.getCommands(),em

def measure(txt,size,key,space=0):
    return sum(letter(key,ch)[0]*size for ch in txt)+max(0,len(txt)-1)*space

def text(x,y,txt,size,key='medium',col=I,pos='start',space=0,angle=0,sx=1,limit=None):
    txt=str(txt)
    adv=measure(txt,size,key,space)
    if limit: sx=min(sx,limit/adv)
    start={'start':0,'middle':-.5,'end':-1}[pos]*adv
    iso=tr(x,y,1,angle)+(f' scale({sx:.5f} 1)' if sx!=1 else '')
    color=f'fill="{col}"'
    if not OUTLINE:
        _,family,weight=fonts[key]
        return (f'<text transform="{iso}" x="{f(start)}" y="0" font-size="{size}" font-family="{family}"'
                f' font-weight="{weight}" font-style="normal"'
                f' letter-spacing="{space}" font-kerning="none" {color} xml:space="preserve">{escape(txt)}</text>')
    parts=[]
    u=start
    for ch in txt:
        w,d,em=letter(key,ch)
        if d:
            k=size/em
            parts.append(f'<path transform="translate({f(u)} 0) scale({k:.7f} {-k:.7f})" d="{d}"/>')
        u+=w*size+space
    return f'<g aria-label="{escape(txt)}" transform="{iso}" {color}>'+''.join(parts)+'</g>'
