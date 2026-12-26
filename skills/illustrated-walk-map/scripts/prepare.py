"""Prepare an editable map project from AMap JSON or local point GeoJSON and OSM exports."""

import argparse
import itertools
from math import dist
from pathlib import Path

from cartography import W, lonlat, project, read, write
from coordinates import gcj02_to_wgs84_exact

OSM = "© OpenStreetMap contributors"


def feature(typ, coords, kind, **props):
    return {
        "type": "Feature",
        "geometry": {"type": typ, "coordinates": coords},
        "properties": dict(kind=kind, **props),
    }


def amap_features(places, route=None):
    """Maintain route order even when a POI search file is in a different order."""
    table = {p["input_name"]: p for p in places["pois"]}
    if len(table) != len(places["pois"]):
        raise ValueError("Disambiguate duplicate input_name values before matching routes.")
    legs = route["legs"] if route else []
    order = [p["from"] for p in legs] + [legs[-1]["to"]] if legs else list(table)
    if (
        len(order) != len(table)
        or set(order) != set(table)
        or any(leg["to"] != order[i + 1] for i, leg in enumerate(legs))
    ):
        raise ValueError("Walking legs and POI names do not form a continuous itinerary.")
    result = []
    for index, p in enumerate([table[key] for key in order] + places.get("metros", [])):
        metro = index >= len(order)
        if "lng_gcj02" in p and "lat_gcj02" in p:
            ll = gcj02_to_wgs84_exact(*lonlat([p["lng_gcj02"], p["lat_gcj02"]]))
        else:
            ll = lonlat([p["lng_wgs84"], p["lat_wgs84"]])
        props = {
            "name": p["input_name"],
            "source_name": p.get("resolved_name", p["input_name"]),
            "source": "高德地图",
            "source_review_flag": p.get("needs_review", p.get("confidence", 0) < 0.9),
        }
        if not metro:
            props["stop_no"] = index + 1
        result.append(feature("Point", ll, "metro" if metro else "landmark", **props))
    for j, leg in enumerate(legs, 1):
        if leg.get("coords_wgs84"):
            line = [lonlat(p) for p in leg["coords_wgs84"]]
        elif leg.get("coords_gcj02"):
            line = [gcj02_to_wgs84_exact(*lonlat(p)) for p in leg["coords_gcj02"]]
        else:
            raise ValueError(f"No walk geometry for leg {j}. Provide a polyline or omit the route.")
        result.append(
            feature(
                "LineString",
                line,
                "walking",
                from_no=j,
                to_no=j + 1,
                source="高德地图",
                distance_m=leg.get("distance_m"),
                name=leg["from"] + " → " + leg["to"],
            )
        )
    return result


def osm_features(path, page, kind, include, extra_ids=()):
    """Clip local OSM GeoJSON in paper coordinates before saving a small WGS84 extract."""
    from shapely import make_valid
    from shapely.geometry import Polygon, box, shape

    clip = box(0, 148, W, 1314)
    corners = [page.inverse(x, y) for x, y in clip.exterior.coords]
    xs, ys = zip(*corners)
    bounds = box(min(xs) - 0.0001, min(ys) - 0.0001, max(xs) + 0.0001, max(ys) + 0.0001)

    def xy(line):
        return [page.xy(lonlat(ll)) for ll in line.coords]

    def ll(line):
        return [[round(a, 8), round(b, 8)] for a, b in (page.inverse(x, y) for x, y in line.coords)]

    def pieces(g):
        if g.is_empty:
            return
        if g.geom_type in ("Polygon", "LineString"):
            yield g
        elif hasattr(g, "geoms"):
            for child in g.geoms:
                yield from pieces(child)

    raw = read(path)
    if raw.get("crs") and not any(t in str(raw["crs"]) for t in ("4326", "CRS84")):
        raise ValueError("Reproject the OSM file to WGS84 before preparing it.")
    if kind == "street":
        from network import streets

        yield from streets(raw["features"], page, include, extra_ids)
        return
    matched = set()
    for f in raw["features"]:
        attrs = f["properties"]
        name = attrs.get("name") or attrs.get("name:zh") or ""
        if include and name not in include:
            continue
        if not f.get("geometry"):
            continue
        g = shape(f["geometry"])
        if not g.intersects(bounds):
            continue
        for part in pieces(g):
            if kind == "water" and part.geom_type == "Polygon":
                obj = Polygon(xy(part.exterior), [xy(r) for r in part.interiors])
            else:
                continue
            if not obj.is_valid:
                obj = make_valid(obj)
            for piece in pieces(obj.intersection(clip).simplify(0.32)):
                if kind == "water" and piece.geom_type == "Polygon" and piece.area > 32:
                    rings = [ll(piece.exterior)] + [ll(r) for r in piece.interiors]
                    yield feature("Polygon", rings, kind, name=name, source=OSM)
                    matched.add(name)
    for name in sorted(set(include) - matched):
        print(f"Check {kind} name or extent: {name}")


def tune_roads(page, features, markers):
    """Reduce ink in dense networks. Choose well-separated street labels for the first proof."""
    candidates = []
    coverage = 0
    for f in features:
        p = f["properties"]
        pts = [page.xy(q) for q in f["geometry"]["coordinates"]]
        label = p["name"]
        for u, v in itertools.pairwise(pts):
            length = dist(u, v)
            coverage += length * p["width"]
            if not label or len(label) > 22 or length < max(98, len(label) * 16 + 20):
                continue
            for frac in (0.5, 0.3, 0.7):
                mid = tuple(a * (1 - frac) + b * frac for a, b in zip(u, v))
                if length * min(frac, 1 - frac) < len(label) * 8 or not (
                    115 < mid[0] < 1125 and 210 < mid[1] < 1234
                ):
                    continue
                candidates.append((min(250, length) * p["width"] * (1 - abs(0.5 - frac)), label, mid))
    factor = max(0.36, min(1, 1124 * 1125 * 0.205 / max(coverage, 1)))
    for f in features:
        p = f["properties"]
        p["width"] = round(p["width"] * factor, 1)
    labels = {}
    for _, name, pt in sorted(candidates, reverse=True):
        if name in labels or any(dist(pt, q) < 195 for q in labels.values()):
            continue
        if any(dist(pt, q["xy"]) < 133 for q in markers):
            continue
        labels[name] = pt
        if len(labels) == 8:
            break
    return [[name, round(pt[0]), round(pt[1]), 14, 2.8] for name, pt in labels.items()]


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    input_group = arg.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--amap", type=Path, help="AMap POI result JSON, including optional metro points."
    )
    input_group.add_argument(
        "--points",
        type=Path,
        help="Map-ready GeoJSON or simple named WGS84 point features in walk order.",
    )
    arg.add_argument("--route", type=Path, help="Companion AMap walking route JSON.")
    arg.add_argument("--roads", type=Path, help="OSM road GeoJSON in WGS84.")
    arg.add_argument("--water", type=Path, help="OSM water polygons in WGS84.")
    arg.add_argument(
        "--street", action="append", default=[], help="Repeat to whitelist roads by exact name."
    )
    arg.add_argument(
        "--way",
        action="append",
        default=[],
        help="Also keep this OSM way ID, e.g. way/123. Repeat for links without names.",
    )
    arg.add_argument("--water-name", action="append", default=[])
    arg.add_argument("--title", required=True)
    arg.add_argument("--subtitle", default="")
    arg.add_argument("--north", type=float, default=0)
    arg.add_argument("--scale", type=int)
    arg.add_argument("--out", type=Path, required=True)
    args = arg.parse_args()
    cfg = {"title": args.title, "subtitle": args.subtitle, "data": "map.geojson", "north": args.north}
    if args.scale:
        cfg["scale"] = args.scale
    if args.amap:
        features = amap_features(read(args.amap), read(args.route) if args.route else None)
        cfg["credits"] = "高德地图    ·    以编号圆心定位，插画不按比例绘制"
    else:
        if args.route:
            arg.error("--route is the companion file to --amap. Put GeoJSON walking lines in --points.")
        raw = read(args.points)
        features = raw["features"]
        index = 0
        for f in features:
            p = f["properties"]
            if f["geometry"]["type"] == "Point":
                p.setdefault("kind", "landmark")
                if p["kind"] == "landmark":
                    index += 1
                    p.setdefault("stop_no", index)
                p.setdefault("name", p.get("name_zh", ""))
    data = {"type": "FeatureCollection", "features": features}
    if args.points and raw.get("crs"):
        data["crs"] = raw["crs"]
    page, stops, stations, *_ = project(cfg, data)
    cfg.update(scale=page.scale, center=list(page.center))
    if args.roads:
        roads = list(osm_features(args.roads, page, "street", args.street, args.way))
        cfg["street_labels"] = tune_roads(page, roads, stops + stations)
        features.extend(roads)
    if args.water:
        features.extend(osm_features(args.water, page, "water", args.water_name))
    *_, report = project(cfg, data)
    args.out.mkdir(exist_ok=True, parents=True)
    if any((args.out / key).exists() for key in ("map.json", "map.geojson")):
        arg.error("Choose a new --out folder to preserve existing map edits.")
    write(args.out / "map.json", cfg)
    write(args.out / "map.geojson", data)
    if "scope_note" in report:
        print(report["scope_note"])
    print(f"{len(features)} features · {len(report['points'])} markers · {args.out / 'map.json'}")


if __name__ == "__main__":
    main()
