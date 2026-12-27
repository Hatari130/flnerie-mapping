"""Small SVG primitives for this drawing. All measurements in A4 viewBox units."""

from html import escape
from pathlib import Path
from xml.etree import ElementTree as xml

B = "#A6D5DB"
P = "#F9FBFA"
T = "#009EAC"
I = "#2E4B53"
M = "#318474"
YN = "#FAC25D"
SUN = "#E79743"
R = "#CE6042"
RS = "#A74934"
D = "#834331"
DK = "#5B3933"
G = "#598975"
MG = "#8FB29A"
FG = "#2F6B61"
DG = "#395963"
GR = "#648187"
W = "#FFF6E1"
C = "#F3D6A2"
FACE = '"Noto Sans SC","Microsoft YaHei","PingFang SC",sans-serif'
LATIN = '"Artifakt Element","Segoe UI",Arial,sans-serif'


def f(n):
    if isinstance(n, str):
        return n
    return f"{n:.3f}".rstrip("0").rstrip(".") if abs(n) > 0.00049 else "0"


def cat(seq):
    return "".join(seq) if not isinstance(seq, str) else seq


def g(body, transform="", key="", meta="", attrs=""):
    a = (
        (f' id="{key}"' if key else "")
        + (f' transform="{transform}"' if transform else "")
        + (f' inkscape:label="{escape(meta)}"' if meta else "")
    )
    return "<g" + a + (" " + attrs if attrs else "") + ">" + cat(body) + "</g>"


def move(body, x, y, s=1, a=0, key="", attrs=""):
    t = f"translate({f(x)} {f(y)})"
    if a:
        t += f" rotate({f(a)})"
    if s != 1:
        t += f" scale({f(s)})"
    return g(body, t, key=key, attrs=attrs)


def layer(key, meta, body, attrs=""):
    return g(body, key=key, meta=meta, attrs='inkscape:groupmode="layer" ' + attrs)


def rect(x, y, w, h, fill, rx=0, ex=""):
    return (
        f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{fill}"'
        + (f' rx="{f(rx)}"' if rx else "")
        + (f" {ex}" if ex else "")
        + "/>"
    )


def dot(x, y, r, fill, ex=""):
    return (
        f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}"'
        + (f" {ex}" if ex else "")
        + "/>"
    )


def ell(x, y, w, h, fill, ex=""):
    return (
        f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(w)}" ry="{f(h)}" fill="{fill}"'
        + (f" {ex}" if ex else "")
        + "/>"
    )


def p(d, fill, ex=""):
    return f'<path d="{d}" fill="{fill}"' + (f" {ex}" if ex else "") + "/>"


def stroke(d, col, w, ex=""):
    return p(d, "none", f'stroke="{col}" stroke-width="{f(w)}" ' + ex)


def line(x1, y1, x2, y2, c, w, ex=""):
    return stroke(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}", c, w, ex)


def txt(x, y, text, size, c=I, wt=630, align="middle", gap=0, latin=False, ex=""):
    family = LATIN if latin else FACE
    return f"""<text x="{f(x)}" y="{f(y)}" font-family='{family}' font-size="{f(size)}" font-weight="{wt}" fill="{c}" text-anchor="{align}" letter-spacing="{f(gap)}" {ex}>{escape(str(text))}</text>"""


def use(key, x=0, y=0, s=1, a=0, attrs=""):
    return move(f'<use xlink:href="#{key}"/>', x, y, s, a, attrs=attrs)


def shadow(w, h=3.6):
    return ell(1, 0.5, w, h, "#7FB7B7", 'opacity=".69"')


def points_d(pairs):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pairs)


def path_d(l):
    if l.is_empty:
        return ""
    if hasattr(l, "geoms"):
        return "".join(path_d(s) for s in l.geoms)
    if l.geom_type == "Polygon":
        return points_d(l.exterior.coords) + "Z"
    if l.geom_type == "LineString":
        return points_d(l.coords)
    return ""


def imported():
    """The original project symbols by Hatari130. Retain editable SVG parts, MIT licence beside source."""
    xml.register_namespace("", "http://www.w3.org/2000/svg")
    xml.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    out = []
    for fn, names in [
        ("icons", ("tree", "cup", "iced", "soda", "doupi", "noodles", "bird")),
        ("jiangnan", ("osmanthus",)),
    ]:
        doc = xml.parse(Path(__file__).resolve().parents[2] / "assets" / (fn + ".svg"))
        for name in names:
            node = doc.find('.//*[@id="' + name + '"]')
            if node is not None:
                out.append(xml.tostring(node, encoding="unicode").strip())
    return cat(out)


def svg_open(w, h, mm=False):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
        + f'viewBox="0 0 {f(w)} {f(h)}" '
        + ('width="210mm" height="297mm"' if mm else f'width="{f(w)}" height="{f(h)}"')
        + ' stroke-linecap="round" stroke-linejoin="round" role="img" aria-labelledby="map-title map-description" id="walk-map">'
    )
