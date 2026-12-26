"""Small editable SVG elements. Placement units are 1240 × 1754 per A4 sheet."""

from html import escape
from math import atan2, cos, degrees, hypot, radians, sin
from xml.etree import ElementTree as ET

from cartography import ASSETS, DY, W

PAPER, WHITE, INK, TEAL = "#A6D5DB", "#F9FBFA", "#2E4B53", "#009EAC"
WATER = "#378FB4"
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ICONS = {
    g.get("id"): g
    for sheet in ("icons.svg", "jiangnan.svg")
    for g in ET.parse(ASSETS / sheet).getroot().find("{*}defs")
}
GAP = 1 / DY


def n(v):
    return f"{float(v):.3f}".rstrip("0").rstrip(".")


def group(content, attrs=""):
    return f"<g {attrs}>" + ("".join(content) if not isinstance(content, str) else content) + "</g>"


def layer(name, content, attrs=""):
    return (
        group(content, f'id="{name}" inkscape:groupmode="layer" inkscape:label="{name}" {attrs}') + "\n"
    )


def at(x, y, content, k=1, a=0, attrs=""):
    return group(content, f'transform="translate({n(x)} {n(y)}) rotate({n(a)}) scale({n(k)})" {attrs}')


def width(s, sz, spacing=0):
    return sum(1 if ord(c) > 0x2FF else 0.61 for c in s) * sz + max(len(s) - 1, 0) * spacing


def text(x, y, s, sz=16, weight=550, fill=INK, anchor="middle", space=0, limit=None, attrs=""):
    s = str(s)
    if not s:
        return ""
    estimate = width(s, sz, space)
    if limit and estimate > limit:
        attrs += f' textLength="{n(limit)}" lengthAdjust="spacingAndGlyphs"'
    return (
        f'<text x="{n(x)}" y="{n(y)}" text-anchor="{anchor}" font-size="{n(sz)}" '
        f'font-weight="{weight}" fill="{fill}" letter-spacing="{n(space)}" {attrs}>{escape(s)}</text>'
    )


def rect(x, y, w, h, color, attrs=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{color}" {attrs}/>'


def circle(x, y, r, color, attrs=""):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{color}" {attrs}/>'


def d(points):
    return "M" + " ".join(f"{n(x)} {n(y)}" for x, y in points)


def icon(key, x, y, k=1, angle=0, sign=""):
    if key == "subway":
        return at(
            x,
            y,
            circle(0, 0, 15.9, WHITE) + circle(0, 0, 13.5, "#338473") + text(0, 6, "M", 18, 900, WHITE),
            k,
        )
    if key not in ICONS:
        raise ValueError(f"Unknown icon {key!r}. See assets/icons.svg.")
    symbol = ICONS[key]
    xml = "".join(ET.tostring(el, encoding="unicode") for el in symbol)
    xml = xml.replace(' xmlns="' + NS + '"', "").replace("{{sign}}", escape(str(sign)))
    return at(x, y, xml, k, angle, attrs=f'class="icon" data-icon="{key}"')


def instruments(page):
    a = page.north
    x, y = 1128, 98
    needle = at(
        x,
        y,
        '<path d="M0 -38L9 3L0 0L-9 3Z" fill="#E06641"/>'
        '<path d="M0 -38L0 0L-9 3Z" fill="#BA563E"/>'
        '<path d="M-9 3L0 0L9 3L0 32Z" fill="#F9FBFA"/>' + circle(0, 0, 3, INK),
        a=a,
        attrs='id="north-needle"',
    )
    compass = (
        circle(x, y, 30, "none", 'stroke="#528F97" stroke-width="1.55"')
        + needle
        + text(x + 49 * sin(radians(a)), y - 49 * cos(radians(a)) + 6, "N", 17.5, 850)
    )
    length = page.bar_width
    x, y = 902 - length / 2, 91
    bar = text(902, y - 15, "1 ∶ " + f"{page.scale:,}".replace(",", " "), 17, 700, space=1.35)
    bar += "".join(
        rect(x + length * j / 4, y, length / 4, 6.5, WHITE if j % 2 else INK) for j in range(4)
    )
    bar += rect(x, y, length, 6.5, "none", f'stroke="{INK}" id="scale-bar" data-m="{page.bar:g}"')
    for u, label in ((0, "0"), (0.5, f"{page.bar / 2:g}"), (1, f"{page.bar:g} m")):
        bar += text(x + u * length, y + 27, label, 14.5, 650)
    return group(compass, 'id="true-north"') + group(bar, 'id="map-scale"')


def road_name(name, ax, ay, sz, space, alias, lines):
    nearest = None
    for road in lines:
        if road["kind"] != "street" or road.get("name") != name:
            continue
        for (x, y), (u, v) in zip(road["xy"], road["xy"][1:]):
            dx, dy = u - x, v - y
            if dx == dy == 0:
                continue
            pos = max(0, min(1, ((ax - x) * dx + (ay - y) * dy) / (dx * dx + dy * dy)))
            xx, yy = x + dx * pos, y + dy * pos
            angle = (degrees(atan2(dy, dx)) + 90) % 180 - 90
            candidate = (hypot(xx - ax, yy - ay), xx, yy, angle)
            nearest = min(candidate, nearest) if nearest else candidate
    if not nearest:
        raise ValueError(f"No street geometry for the label {name}.")
    _, x, y, angle = nearest
    label = alias or name
    if abs(angle) > 55 and all(ord(c) > 0x2FF for c in label):
        span = len(label) * (sz + space) + 3
        a = angle - 90 if angle > 0 else angle + 90
        chars = "".join(
            text(0, (i - (len(label) - 1) / 2) * (sz + space) + sz * 0.36, c, sz, 650)
            for i, c in enumerate(label)
        )
        return at(x, y, rect(-5, -span / 2, 10, span, WHITE) + chars, a=a)
    span = width(label, sz, space) + 7
    return at(
        x,
        y,
        rect(-span / 2, -5, span, 10, WHITE) + text(0, sz * 0.36, label, sz, 650, space=space),
        a=angle,
    )


def badge(x, y, num, r=20.8):
    sz = r * (1.2 if num < 10 else 1.01)
    return circle(x, y, r, TEAL) + text(x, y + sz * 0.35, num, sz, 740, WHITE)


def collides(a, b, pad=3):
    return a[0] < b[2] + pad and a[2] > b[0] - pad and a[1] < b[3] + pad and a[3] > b[1] - pad


def markers(points, qa):
    """Fix all marker centres before placing signs or finding clear spots for illustrations."""
    reserved, signs, badges, art, gaps = [], [], [], [], []
    for i, p in enumerate(points):
        x, y = p["xy"]
        metro = p["kind"] == "metro"
        radius = 15.9 * 1.12 if metro else 20.8
        box = (x - radius, y - radius, x + radius, y + radius)
        if any(collides(box, b, 0) for b in reserved):
            qa["warnings"].append(p["name"] + " · markers may overlap. Reframe or split the sheet.")
        reserved.append(box)
        mark = icon("subway", x, y, 1.12) if metro else badge(x, y, p["stop_no"])
        role = f'id="metro-{i}"' if metro else f'id="stop-{p["stop_no"]}" data-stop="{p["stop_no"]}"'
        lon, lat = p["ll"]
        label = escape(p["name"])
        hint = f"<title>{label} · WGS84 {lon:.6f}, {lat:.6f}</title>"
        badges.append(
            group(hint + mark, f'{role} aria-label="{label}" data-lon="{lon}" data-lat="{lat}"')
        )
    for i, p in enumerate(points):
        x, y = p["xy"]
        metro = p["kind"] == "metro"
        if not p.get("caption", metro):
            continue
        r = 15.9 * 1.12 if metro else 20.8
        top = y + r + GAP
        w = min(198, max(85, width(p["name"], 16, 2) + 29))
        en = p.get("name_en", "")
        size = max(w, min(w + 24, width(en, 14)))
        box = (x - size / 2, top, x + size / 2, top + (46 if en else 23))
        if box[0] < 10 or box[2] > W - 10 or box[3] > 1290 or any(collides(box, b) for b in reserved):
            qa["warnings"].append(p["name"] + " · caption omitted to keep markers clear")
            continue
        reserved.append(box)
        sign = rect(-w / 2, 0, w, 23, INK) + text(0, 17, p["name"], 16, 630, WHITE, space=2, limit=w - 9)
        sign += text(0, 41, en, 14, 620, space=0.15, limit=w + 24)
        signs.append(at(x, top, sign, attrs=f'class="caption" data-point="{i}"'))
        gaps.append(f"M{n(box[0] - 2)} {n(top)}h{n(size + 4)}v{n(box[3] - top)}h-{n(size + 4)}Z")
    for p in points:
        key = p.get("icon")
        if not key:
            continue
        if key not in ICONS:
            raise ValueError(f"Unrecognized landmark icon {key}")
        x, y = p["xy"]
        w, h, t = map(float, ICONS[key].get("data-box").split())
        if p.get("art"):
            tries = [p["art"]]
        else:
            tries = []
            for k in (1, 0.82, 0.65):
                tries.extend(
                    [
                        (0, -32 - (h + t) * k, k),
                        (w * k / 2 + 29, -t * k / 2, k),
                        (-w * k / 2 - 29, -t * k / 2, k),
                        (0, 33 - t * k, k),
                    ]
                )
        for a, b, k in tries:
            u, v = x + a, y + b
            box = (u - w * k / 2, v + t * k, u + w * k / 2, v + (t + h) * k)
            bad = (
                box[0] < 5
                or box[1] < 145
                or box[2] > W - 5
                or box[3] > 1300
                or any(collides(box, c, 1) for c in reserved)
            )
            if bad and not p.get("art"):
                continue
            if bad:
                qa["warnings"].append(p["name"] + " · inspect custom illustration offset")
            reserved.append(box)
            art.append(icon(key, u, v, k, sign=p.get("sign", "")))
            break
        else:
            qa["warnings"].append(p["name"] + " · no clear illustration slot, kept marker and index")
    clip = (
        '<defs><clipPath id="route-space"><path clip-rule="evenodd" '
        f'd="M0 148H{W}V1290H0Z' + "".join(gaps) + '"/></clipPath></defs>'
    )
    return layer("illustrations", art) + layer("markers", badges) + layer("captions", signs), clip
