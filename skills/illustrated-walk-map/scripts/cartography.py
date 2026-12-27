"""WGS84 to physical A4. Keep map distances separate from artwork offsets."""

import json
from math import atan2, ceil, cos, degrees, floor, hypot, isfinite, log10, radians, sin
from pathlib import Path

from pyproj import Geod

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
W, H = 1240, 1754
DX, DY = 210 / W, 297 / H  # millimetres per viewBox unit
GEO = Geod(ellps="WGS84")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write(path, data):
    Path(path).write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def lonlat(point):
    lon, lat = map(float, point[:2])
    if not (-180 <= lon <= 180 and -90 <= lat <= 90):
        raise ValueError(f"Expected WGS84 [longitude, latitude], got {point}")
    return lon, lat


def unpack(data):
    """Accept a small, selected collection. Keep geographic positions out of styling code."""
    if data.get("type") != "FeatureCollection":
        raise ValueError("Expected a GeoJSON FeatureCollection.")
    if data.get("crs") and not any(x in str(data["crs"]) for x in ("4326", "CRS84")):
        raise ValueError("Convert source to WGS84 longitude/latitude before rendering.")
    points, lines, water = [], [], []
    for f in data["features"]:
        p, geom = f["properties"].copy(), f["geometry"]
        k, t, coords = p["kind"], geom["type"], geom["coordinates"]
        if k in ("landmark", "metro") and t == "Point":
            if not p.get("name"):
                raise ValueError("Give each point a name.")
            points.append(dict(p, ll=lonlat(coords)))
        elif k in ("street", "walking", "shore") and t in ("LineString", "MultiLineString"):
            if k != "street" and t != "LineString":
                raise ValueError(f"Use one LineString per {k} feature.")
            for line in [coords] if t == "LineString" else coords:
                if len(line) < 2:
                    raise ValueError(f"Empty {k} geometry.")
                lines.append(dict(p, ll=[lonlat(x) for x in line]))
        elif k == "water" and t in ("Polygon", "MultiPolygon"):
            for poly in [coords] if t == "Polygon" else coords:
                water.append(dict(p, ll=[[lonlat(x) for x in ring] for ring in poly]))
        else:
            raise ValueError(f"Unsupported geometry {t} for {k}. See references/data.md.")
    stops = sorted((p for p in points if p["kind"] == "landmark"), key=lambda p: int(p["stop_no"]))
    stations = [p for p in points if p["kind"] == "metro"]
    if not 1 <= len(stops) <= 18 or [p["stop_no"] for p in stops] != list(range(1, len(stops) + 1)):
        raise ValueError(
            "Use consecutive numeric stop_no values starting at 1. Split long walks into sheets of up to 18."
        )
    return stops, stations, lines, water


class Projection:
    """Local ellipsoidal azimuthal equidistant coordinates, north clockwise from page top."""

    def __init__(self, cfg, points):
        self.cx = W / 2
        self.cy = float(cfg.get("center_y", 710))
        self.north = float(cfg.get("north", 0)) % 360
        if not isfinite(self.north) or not 210 < self.cy < 1180:
            raise ValueError("Invalid north angle or vertical page centre.")
        if "center" in cfg:
            self.center = lonlat(cfg["center"])
        else:
            self.center = tuple((min(v) + max(v)) / 2 for v in zip(*points))
        metres = [self.offset(p) for p in points]
        # Leave breathing room for the masthead, façades and the bilingual index.
        need = (
            max(
                max(abs(x) / (518 * DX), abs(y) / (min(self.cy - 202, 1190 - self.cy) * DY))
                for x, y in metres
            )
            * 1000
        )
        step = 10 ** max(2, floor(log10(max(1, need))) - 1)
        self.scale = int(cfg.get("scale") or max(1000, step * ceil(need / step)))
        if self.scale <= 0:
            raise ValueError("Scale denominator must be positive.")
        self.kx, self.ky = 1000 / (self.scale * DX), 1000 / (self.scale * DY)
        target = 246 / self.kx
        exponent = floor(log10(target))
        self.bar = min(
            (
                m * 10**e
                for m in (1, 2, 2.5, 5)
                for e in (exponent - 1, exponent, exponent + 1)
                if m * 10**e * self.kx <= 290
            ),
            key=lambda n: abs(n - target),
        )
        self.bar_width = self.bar * self.kx

    def offset(self, point):
        az, _, d = GEO.inv(*self.center, *point)
        a = radians(az + self.north)
        return sin(a) * d, -cos(a) * d

    def xy(self, point):
        x, y = self.offset(point)
        return self.cx + self.kx * x, self.cy + self.ky * y

    def inverse(self, x, y):
        u, v = (x - self.cx) / self.kx, (y - self.cy) / self.ky
        return GEO.fwd(*self.center, degrees(atan2(u, -v)) - self.north, hypot(u, v))[:2]

    def check(self):
        distances = []
        for x in (100, self.cx, W - 100):
            for y in (220, self.cy, 1190):
                for a, b in ((1, 0), (0, 1), (0.6, 0.8)):
                    dx, dy = a * self.bar_width / 2, b * self.ky * self.bar / 2
                    distances.append(
                        GEO.inv(*self.inverse(x - dx, y - dy), *self.inverse(x + dx, y + dy))[2]
                    )
        error = max(abs(d - self.bar) for d in distances) / self.bar
        if error > 0.001:
            raise ValueError(
                "Ground-scale variation exceeds 0.1%. Reduce the mapped extent or split the walk."
            )
        return {
            "center": self.center,
            "north_deg": self.north,
            "scale": self.scale,
            "bar_m": self.bar,
            "paper_bar_mm": self.bar_width * DX,
            "sampled_distances_m": [min(distances), max(distances)],
        }


def district_groups(stops, diameter=1800):
    """Propose compact groups by straight-line extent. Do not invent new walking legs."""
    remaining = list(stops)
    result = []
    while remaining:
        group = [remaining.pop(0)]
        for p in remaining[:]:
            if all(GEO.inv(*p["ll"], *s["ll"])[2] <= diameter for s in group):
                group.append(p)
                remaining.remove(p)
        result.append([p["stop_no"] for p in group])
    return result


def project(cfg, data):
    stops, stations, lines, water = unpack(data)
    walk = [p for p in lines if p["kind"] == "walking"]
    focus = [p["ll"] for p in stops + stations] + [q for p in walk for q in p["ll"]]
    page = Projection(cfg, focus)
    qa = page.check()
    qa.update(warnings=[], points=[], route_end_offsets_m=[])
    qa["sheet_width_m"] = round(210 * page.scale / 1000, 1)
    if page.scale > 15000:
        qa["suggested_districts"] = district_groups(stops)
        qa["scope_note"] = (
            f"整页宽约 {qa['sheet_width_m']:g} 米。建议改为一个连续步行街区，检查远处的地铁站、"
            f"折返路线与同名地点。可按这些编号分区复核 {qa['suggested_districts']}。"
        )
        qa["warnings"].append(qa["scope_note"])
    for p in stops + stations:
        x, y = page.xy(p["ll"])
        p["xy"] = (x, y)
        if not (28 < x < W - 28 and 165 < y < 1260):
            raise ValueError(
                f"{p['name']} is off the map. Reframe or increase the scale denominator."
            )
        qa["points"].append(
            {"name": p["name"], "coordinates": p["ll"], "xy": [round(x, 3), round(y, 3)]}
        )
        if p.get("source_review_flag"):
            qa["warnings"].append(p["name"] + " · check source match and entrance")
    for line in lines:
        line["xy"] = [page.xy(pt) for pt in line["ll"]]
    for p in water:
        p["xy"] = [[page.xy(pt) for pt in ring] for ring in p["ll"]]
    if water:
        from shapely.geometry import Point, Polygon

        polys = [Polygon(p["xy"][0], p["xy"][1:]) for p in water]
        for p in stops + stations:
            if p.get("feature_type") != "bridge" and any(
                poly.contains(Point(p["xy"])) for poly in polys
            ):
                qa["warnings"].append(
                    p["name"] + " · marker falls inside water. Check centroid, landing and access."
                )
    # Optional start/finish metro exits are part of the itinerary, but not numbered attractions.
    itinerary = {p["stop_no"]: p for p in stops}
    for station in stations:
        role = station.get("endpoint")
        if not role:
            continue
        if role not in ("start", "finish"):
            raise ValueError("Set endpoint to start or finish on a verified metro exit.")
        number = 0 if role == "start" else len(stops) + 1
        if number in itinerary:
            raise ValueError(f"More than one {role} metro exit.")
        itinerary[number] = station
    pairs = set()
    for leg in walk:
        i, j = leg["from_no"], leg["to_no"]
        if i not in itinerary or j not in itinerary or j != i + 1 or (i, j) in pairs:
            raise ValueError("Give each walking leg a unique consecutive from_no and to_no.")
        pairs.add((i, j))
        if any(not (0 <= x <= W and 148 <= y <= 1290) for x, y in leg["xy"]):
            raise ValueError(f"Leg {i}–{j} is outside the map. Reframe to show the whole route.")
        gaps = [
            round(GEO.inv(*stop["ll"], *pt)[2], 1)
            for stop, pt in ((itinerary[i], leg["ll"][0]), (itinerary[j], leg["ll"][-1]))
        ]
        qa["route_end_offsets_m"].append({"leg": [i, j], "metres": gaps})
        if max(gaps) > 30:
            qa["warnings"].append(f"Check endpoints of leg {i}–{j} ({max(gaps):g} m from marker)")
    complete = (
        len(walk) == len(itinerary) - 1
        and walk
        and all(
            isfinite(float(p.get("distance_m") or 0)) and float(p.get("distance_m") or 0) > 0
            for p in walk
        )
    )
    qa["walking_m"] = sum(float(p["distance_m"]) for p in walk) if complete else None
    if walk and not complete:
        qa["warnings"].append("Incomplete walking data. Total distance omitted.")
    return page, stops, stations, lines, water, qa
