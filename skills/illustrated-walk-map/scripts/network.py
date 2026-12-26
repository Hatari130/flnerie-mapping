"""Preserve real OSM junctions while selecting and clipping streets for an illustrated sheet."""

from collections import defaultdict

from cartography import GEO, W, lonlat

NOMINAL = (58, 165, W - 58, 1290)
BLEED = (19, 152, W - 19, 1314)
MAJOR = {"trunk", "primary", "secondary", "tertiary", "pedestrian"}
WIDTHS = {
    "motorway": 24,
    "trunk": 23,
    "primary": 22,
    "secondary": 19,
    "tertiary": 16,
    "pedestrian": 16,
    "residential": 13,
    "service": 10,
    "footway": 9,
    "path": 8,
}


def parts(g):
    if g.is_empty:
        return
    if g.geom_type == "LineString":
        yield g
    elif hasattr(g, "geoms"):
        for member in g.geoms:
            yield from parts(member)


def selected_ways(features, page, include=(), extra_ids=()):
    """Include short, evidenced connections. Never snap to a merely nearby street."""
    from shapely.geometry import box, shape

    corners = [page.inverse(x, y) for x, y in box(*BLEED).exterior.coords]
    xs, ys = zip(*corners)
    extent = box(min(xs) - 0.0001, min(ys) - 0.0001, max(xs) + 0.0001, max(ys) + 0.0001)
    ways = []
    nodes = defaultdict(set)
    ends = set()
    for f in features:
        tags = f.get("properties") or {}
        geom = f.get("geometry")
        if not geom or geom["type"] not in ("LineString", "MultiLineString"):
            continue
        hw = tags.get("highway")
        name = tags.get("name") or tags.get("name:zh") or ""
        if (
            tags.get("area") == "yes"
            or tags.get("tunnel") == "yes"
            or tags.get("access") in ("private", "no")
        ):
            continue
        if hw in ("construction", "proposed", "abandoned"):
            continue
        source_id = str(tags.get("osm_id") or f.get("id") or "")
        selected = (name in include if include else hw in MAJOR) or source_id in extra_ids
        if not selected and not hw:
            continue
        obj = shape(geom)
        if not obj.intersects(extent):
            continue
        for g in parts(obj):
            pts = [lonlat(q) for q in g.coords]
            if selected:
                for pt in pts:
                    nodes[pt].add(len(ways))
                ends.update((pts[0], pts[-1]))
            ways.append(
                (
                    selected,
                    pts,
                    {
                        "name": name,
                        "source_id": source_id,
                        "highway": hw,
                        "bridge": tags.get("bridge") not in (None, "", "no", False),
                        "width": WIDTHS.get(hw, 12),
                    },
                )
            )
    for selected, pts, p in ways:
        if selected:
            yield pts, p
            continue
        shared = [i for i, q in enumerate(pts) if q in nodes]
        if len(shared) < 2 or not any(pts[i] in ends for i in shared):
            continue
        incident = set.union(*(nodes[pts[i]] for i in shared))
        if len(incident) < 2:
            continue
        # A complete traffic island carries all its arms. Else retain only the
        # source subline between real, identical junction nodes.
        segment = pts if pts[0] == pts[-1] else pts[shared[0] : shared[-1] + 1]
        length = GEO.line_length(*zip(*segment))
        if length <= 150 or p["bridge"]:
            yield segment, dict(p, connector=True)


def streets(features, page, include=(), extra_ids=()):
    from shapely.geometry import LineString, box

    ways = list(selected_ways(features, page, include, extra_ids))
    junctions = defaultdict(int)
    for pts, _ in ways:
        for q in set(pts):
            junctions[q] += 1
    # A hard clipping box can slice the two arms of a junction without its centre.
    # Extend only the affected edge, using actual shared nodes inside a small margin.
    left, top, right, bottom = NOMINAL
    for pt, count in junctions.items():
        if count < 2:
            continue
        x, y = page.xy(pt)
        if BLEED[0] + 6 < x < BLEED[2] - 6 and BLEED[1] < y < BLEED[3] - 6:
            left = min(left, max(BLEED[0], x - 15))
            right = max(right, min(BLEED[2], x + 15))
            top = min(top, max(BLEED[1], y - 12))
            bottom = max(bottom, min(BLEED[3], y + 12))
    clip = box(left, top, right, bottom)
    found = set()
    for pts, p in ways:
        obj = LineString([page.xy(pt) for pt in pts])
        for piece in parts(obj.intersection(clip)):
            if piece.length < 1:
                continue
            found.add(p["name"])
            coords = [[round(v, 9) for v in page.inverse(x, y)] for x, y in piece.coords]
            yield {
                "type": "Feature",
                "geometry": {"type": "LineString", "coordinates": coords},
                "properties": dict(p, kind="street", source="© OpenStreetMap contributors"),
            }
    for name in sorted(set(include) - found):
        print(f"Check street name or extent: {name}")


def inspect_ends(lines):
    """Report visible near-misses for human review, including cropped corners and broken approaches."""
    roads = [r for r in lines if r["kind"] == "street"]
    if len(roads) < 2:
        return []
    try:
        from shapely import STRtree
        from shapely.geometry import LineString, Point
    except ImportError:
        return None
    shapes = [LineString(r["xy"]) for r in roads]
    index = STRtree(shapes)
    issues = []
    seen = set()
    for i, r in enumerate(roads):
        if shapes[i].is_ring:
            continue
        for end in (r["xy"][0], r["xy"][-1]):
            pt = Point(end)
            near = []
            for j in index.query(pt.buffer(48)):
                if i == j:
                    continue
                gap = (
                    pt.distance(shapes[j])
                    - (float(r.get("width", 13)) + float(roads[j].get("width", 13))) / 2
                )
                near.append((gap, j))
            if not near:
                continue
            gap, j = min(near)
            key = (min(i, int(j)), max(i, int(j)))
            if 1 < gap < 21 and key not in seen:
                seen.add(key)
                issues.append(
                    {
                        "from": r.get("name") or r.get("source_id"),
                        "near": roads[j].get("name") or roads[j].get("source_id"),
                        "end_xy": [round(q, 1) for q in end],
                        "visual_gap_units": round(gap, 1),
                    }
                )
    return issues


def junction_patches(lines):
    """Paint tiny enclosed slivers only, leaving open gaps and traffic island centres intact."""
    try:
        from shapely import union_all
        from shapely.geometry import LineString, Polygon
    except ImportError:
        return []
    roads = [
        LineString(p["xy"]).buffer(float(p.get("width", 13)) / 2, quad_segs=8)
        for p in lines
        if p["kind"] == "street"
    ]
    if not roads:
        return []
    islands = [
        Polygon(p["xy"])
        for p in lines
        if p["kind"] == "street" and len(p["xy"]) >= 4 and p["xy"][0] == p["xy"][-1]
    ]
    surface = union_all(roads)
    result = []
    for poly in surface.geoms if hasattr(surface, "geoms") else [surface]:
        for ring in poly.interiors:
            gap = Polygon(ring)
            a, b, x, y = gap.bounds
            if gap.area < 22 and max(x - a, y - b) < 12:
                if any(island.covers(gap.representative_point()) for island in islands):
                    continue
                result.append(list(gap.buffer(0.65, quad_segs=3).exterior.coords))
    return result
