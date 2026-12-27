"""A north-up SVG context map, independent of the rotation and scale of the walk."""

from html import escape
from math import isfinite
from pathlib import Path

from cartography import ASSETS, lonlat, read
from pyproj import CRS, Transformer
from shapely.geometry import shape
from shapely.ops import transform
from wuchang.ink import B, I, P, cat, dot, f, g, move, p, rect, stroke, svg_open, txt

W, H = 326, 149
WATER, LAKE, CORAL = "#347F9C", "#72B4C5", "#D95330"


def load_context(spec, base=Path(".")):
    if isinstance(spec, dict):
        ctx = spec
    else:
        ctx = read(ASSETS / "wuhan-locator.geojson" if spec == "wuhan" else base / spec)
    if ctx.get("type") != "FeatureCollection" or not ctx.get("features") or not ctx.get("layout"):
        raise ValueError("The locator needs a city FeatureCollection and its layout.")
    if ctx.get("crs") and not any(x in str(ctx["crs"]) for x in ("4326", "CRS84")):
        raise ValueError("Supply WGS84 longitude/latitude for the locator.")
    return ctx


def curved(geo, tolerance, project):
    """Round the simplified water silhouette without smoothing the walking geometry."""
    closed = geo.geom_type == "Polygon"
    data = geo.simplify(tolerance, preserve_topology=True)
    pts = [project(*pair) for pair in (data.exterior.coords if closed else data.coords)]

    def coord(a):
        return f(a[0]) + " " + f(a[1])

    def mid(a, b):
        return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2

    start = mid(pts[0], pts[-2]) if closed else pts[0]
    segments = zip(pts if closed else pts[1:], pts[1:] if closed else pts[2:])
    path = "".join("Q" + coord(a) + " " + coord(mid(a, b)) for a, b in segments)
    return "M" + coord(start) + path + ("Z" if closed else "L" + coord(pts[-1]))


def fade(ident, coords, stops):
    return (
        f'<linearGradient id="{ident}" gradientUnits="userSpaceOnUse" {coords}>'
        + "".join(f'<stop offset="{t}" stop-color="{WATER}" stop-opacity="{k}"/>' for t, k in stops)
        + "</linearGradient>"
    )


def render(ctx, coordinates):
    """Locate the centre of the route's metric bounds. Points are the fallback for an untraced walk."""
    layout = ctx["layout"]
    lng, lat = lonlat(layout["center"])
    ox, oy = map(float, layout.get("origin", (W / 2, H / 2)))
    width = float(layout["width_m"])
    if not all(map(isfinite, (ox, oy, width))) or width <= 0:
        raise ValueError("Use a positive locator width in metres and a finite origin.")
    units = W / width
    crs = CRS.from_proj4(f"+proj=aeqd +lon_0={lng} +lat_0={lat} +datum=WGS84 +units=m")
    xy = Transformer.from_crs("EPSG:4326", crs, always_xy=True).transform
    ll = Transformer.from_crs(crs, "EPSG:4326", always_xy=True).transform

    def project(x, y):
        return ox + x * units, oy - y * units

    points = [xy(*lonlat(pair)) for pair in coordinates]
    if not points:
        raise ValueError("A locator needs a walk or verified landmark coordinates.")
    a, b = ((max(col) + min(col)) / 2 for col in zip(*points))
    cx, cy = project(a, b)
    lon, lat = ll(a, b)
    if not (12 < cx < W - 12 and 12 < cy < H - 12):
        raise ValueError(
            "Walk is outside the locator. Change the city extent instead of moving the dot."
        )
    layers = []
    for feature in ctx["features"]:
        info = feature.get("properties") or {}
        source = shape(feature["geometry"])
        if source.is_empty or not source.is_valid or source.has_z:
            raise ValueError("Use nonempty, valid 2D city geometry.")
        geo = transform(xy, source)
        tag = 'data-water="' + escape(info.get("name", "")) + '"'
        for part in getattr(geo, "geoms", [geo]):
            if part.geom_type == "Polygon":
                layers.append(p(curved(part, 2.85 / units, project), LAKE, tag))
            elif part.geom_type == "LineString":
                shade = {"vertical": "url(#river-vertical)", "west": "url(#river-west)"}.get(
                    info.get("fade"), WATER
                )
                weight = float(info.get("width", 7))
                if not 0 < weight < H:
                    raise ValueError("Check the locator river width.")
                layers.append(stroke(curved(part, 0.975 / units, project), shade, weight, tag))
            else:
                raise ValueError("Use river centrelines and lake polygons for the locator.")

    fields = [
        '<defs><clipPath id="locator-extent">' + rect(0, 0, W, H, "white") + "</clipPath>",
        fade(
            "river-vertical",
            f'x1="0" y1="0" x2="0" y2="{H}"',
            [(0, 0), (0.17, 1), (0.81, 1), (1, 0)],
        ),
        fade("river-west", 'x1="0" y1="0" x2="28" y2="0"', [(0, 0), (1, 1)]),
        "</defs>",
        rect(0, 0, W, H, "none", ex='id="locator-hit" pointer-events="all"'),
        g(layers, attrs='clip-path="url(#locator-extent)"'),
    ]
    fonts = {
        "town": (18.6, I, 685, 2),
        "river": (12.95, P, 655, 1.8),
        "tributary": (13.4, "#225970", 610, 1.3),
        "lake": (14.8, "#1D485A", 630, 2.2),
    }
    suppressed = []
    for name, x, y, category, *angle in layout.get("labels", []):
        sz, color, weight, gap = fonts[category]
        options = [[x, y, *angle]] + layout.get("alternates", {}).get(name, [])
        for x, y, *angle in options:
            if abs(x - cx) >= len(name) * (sz + gap) / 2 + 12 or abs(y - sz * 0.36 - cy) >= (
                25 if angle else 21
            ):
                break
        else:
            suppressed.append(name)
            continue
        fields.append(
            move(txt(0, 0, name, sz, color, weight, gap=gap), x, y, 1, angle[0] if angle else 0)
        )

    # Move the orientation symbol rather than the location if the walk is near the NW corner.
    north_x = W - 18 if cx < 44 and cy < 56 else 18
    fields.append(
        move(
            [txt(0, 19, "N", 14.2, I, 800, latin=True), p("M0 22L6 38L0 35L-6 38Z", I)],
            north_x,
            0,
            key="locator-north",
        )
    )
    fields.append(
        g(
            [dot(cx, cy, 11.6, P), dot(cx, cy, 8.75, CORAL)],
            key="locator-focus",
            attrs=f'data-lon="{lon:.7f}" data-lat="{lat:.7f}" data-x="{f(cx)}" data-y="{f(cy)}"',
        )
    )
    city = layout["city"]
    label = escape(city + "区位图，上北下南。红点表示本次步行街区。")
    svg = g(
        fields,
        key="city-locator",
        meta=city + " · 街区位置",
        attrs=f'role="img" aria-label="{label}" data-north="0"',
    )
    return svg, {
        "city": city,
        "north_deg": 0,
        "center_wgs84": [round(lon, 7), round(lat, 7)],
        "dot_xy": [round(cx, 3), round(cy, 3)],
        "omitted_labels": suppressed,
        "attribution": ctx.get("attribution", ""),
    }


def credit(ctx, attribution="© OpenStreetMap contributors"):
    city = ctx["layout"]["city"]
    latin = ctx["layout"].get("latin", "")
    if len(city) > 2 or len(latin) > 6:
        return g(
            [
                txt(0, 0, city, 16, I, 675, "start", 1),
                txt(296, 0, attribution, 12.95, "#345761", 480, "end", 0.08, True),
            ],
            key="locator-credit",
        )
    return g(
        [
            txt(0, 0, city, 16, I, 675, "start", 1),
            txt(39, 0, latin, 12.8, I, 730, "start", 0.72, True),
            txt(296, 0, attribution, 12.95, "#345761", 480, "end", 0.08, True),
        ],
        key="locator-credit",
    )


def standalone(ctx, inset, attribution="© OpenStreetMap contributors"):
    w, h = W + 32, H + 52
    root = (
        svg_open(w, h)
        .replace('id="walk-map"', 'id="city-context"')
        .replace(f'width="{w}" height="{h}"', f'width="{w * 3}" height="{h * 3}"')
    )
    return cat(
        [
            root,
            '<title id="map-title">' + escape(ctx["layout"]["city"]) + " · 街区位置</title>",
            '<desc id="map-description">上北下南，红点表示本次步行街区。</desc>',
            rect(0, 0, w, h, B),
            move(inset, 16, 16),
            move(credit(ctx, attribution), 16 + W - 296, 16 + H + 24),
            "</svg>",
        ]
    )
