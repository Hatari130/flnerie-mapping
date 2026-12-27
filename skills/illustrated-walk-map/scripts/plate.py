"""Shared geographic and print checks for the two hand-composed Wuhan sheets."""

from importlib import import_module
from math import cos, dist, radians, sin
from xml.etree import ElementTree as ET

from cartography import ASSETS, read, write
from city_locator import credit, load_context, render
from coordinates import gcj02_to_wgs84_exact
from ink import I, g, layer, move, stroke, txt
from pyproj import CRS, Transformer
from shapely.affinity import affine_transform
from shapely.geometry import LineString, Point, Polygon, box

WIDTH, HEIGHT = 1240, 1240 * 297 / 210


def lonlat(gcj):
    return gcj02_to_wgs84_exact(*map(float, gcj.split(",")))


def gll(gcj):
    return [round(q, 7) for q in lonlat(gcj)]


class Plate:
    def __init__(self, district):
        home = ASSETS / district
        spec = self.spec = read(home / "sheet.json")
        x, y = spec["origin_wgs84"]
        crs = CRS.from_proj4(f"+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m +no_defs")
        self.xy = Transformer.from_crs("EPSG:4326", crs, always_xy=True).transform
        self.unit = WIDTH / (0.210 * spec["scale"])
        self.t = radians(spec["north"])
        self.cc, self.ss = self.unit * cos(self.t), self.unit * sin(self.t)
        self.x, self.y = spec["paper_origin"]
        self.frame = box(*spec["frame"])
        elements = read(home / "osm.json")["elements"]
        self.osm = {e["id"]: e for e in elements}
        if len(self.osm) != len(elements):
            raise ValueError("This hand-drawn sheet references OSM elements by unique ID.")
        self.geom = {i: self.shape(e) for i, e in self.osm.items()}
        self.pg = {
            i: affine_transform(s, [self.cc, self.ss, self.ss, -self.cc, self.x, self.y])
            for i, s in self.geom.items()
        }
        self.stops = read(home / "stops.json")
        self.anchors = [self.project(a["gcj"]) for a in self.stops]
        self.numbered = [a for a in self.stops if a["kind"] == "landmark"]
        self.city = load_context("wuhan")
        self.city["layout"].update(spec.get("locator_layout", {}))
        self.inset, self.where = render(self.city, [gll(a["gcj"]) for a in self.numbered])

    def shape(self, e):
        if e["type"] == "node":
            return Point(self.xy(e["lon"], e["lat"]))
        pts = [self.xy(a["lon"], a["lat"]) for a in e["geometry"]]
        if pts[0] == pts[-1] and (e["tags"].get("area") == "yes" or not e["tags"].get("highway")):
            return Polygon(pts)
        return LineString(pts)

    def name(self, i):
        return self.osm[i]["tags"].get("name", "")

    def project(self, gcj):
        x, y = self.xy(*lonlat(gcj))
        return self.x + self.cc * x + self.ss * y, self.y + self.ss * x - self.cc * y

    def back(self, point):
        u, v = point[0] - self.x, point[1] - self.y
        return (
            (self.cc * u + self.ss * v) / self.unit**2,
            (self.ss * u - self.cc * v) / self.unit**2,
        )

    def directory(self, disc, symbols, railway):
        """Two columns of numbered places beside the inset and three verified map keys."""
        out = [move(self.inset, 63, 1365, key="locator-block")]
        label, en, dark, light = railway
        rail = stroke("M-26 0H26", dark, 6) + stroke(
            "M-26 0H26", light, 2.8, 'stroke-dasharray="8.4 6.4" stroke-linecap="butt"'
        )
        key = []
        rows = [
            (icon, self.stops[i]["zh"], self.stops[i]["en"], f"key-point-{i}") for i, icon in symbols
        ]
        rows.append((rail, label, en, "key-rail"))
        for j, (icon, zh, en, k) in enumerate(rows):
            y = 1660 - 56 * (len(rows) - 1 - j)
            key.append(
                g(
                    [
                        move(icon, 103, 1),
                        txt(145, 0, zh, 22.1, I, 646, "start", 0.31),
                        txt(145, 22, en, 17.35, I, 480, "start", 0.04, True),
                    ],
                    f"translate(0 {y})",
                    key=k,
                    meta=zh,
                )
            )
        out.append(g(key, key="map-key", meta="图中地标与交通"))
        rows = (len(self.numbered) + 1) // 2
        for a in self.numbered:
            n = a["n"]
            col, row = divmod(n - 1, rows)
            x, y = 441 + 402 * col, 1384 + min(69, 276 / max(1, rows - 1)) * row
            out.append(
                g(
                    [
                        disc(n, x, y + 1, 20.25),
                        txt(x + 38, y, a["zh"], 22.5, I, 645, "start", 0.3),
                        txt(x + 38, y + 22, a["en"], 17.55, I, 480, "start", 0.02, True),
                    ],
                    key=f"index-{n:02d}",
                    meta=a["zh"],
                    attrs=f'class="index" data-stop="{n}"',
                )
            )
        out.append(move(credit(self.city), 881, 1719, key="page-credit"))
        return layer("map-footer", "区位、交通与双语索引", out)

    def check(self, svg):
        tree = ET.fromstring(svg)
        ids = [e.get("id") for e in tree.iter() if e.get("id")]
        if len(ids) != len(set(ids)) or any(
            uri[1:] not in ids
            for e in tree.iter()
            for k, uri in e.attrib.items()
            if k.endswith("href")
        ):
            raise ValueError("Duplicate SVG IDs or missing symbol.")
        spec = self.spec
        bar = tree.find(f'.//*[@id="scale-{spec["bar_m"]}"]')
        if bar is None or abs(float(bar.get("width")) - spec["bar_m"] * self.unit) > 0.002:
            raise ValueError("Scale bar does not match sheet.")
        if [a["n"] for a in self.numbered] != list(range(1, len(self.numbered) + 1)):
            raise ValueError("Check the numbered directory.")
        points, warnings = [], []
        for i, (a, pos) in enumerate(zip(self.stops, self.anchors)):
            x, y = pos
            tag = tree.find(f'.//*[@id="stop-{i:02d}"]')
            pin = self.xy(*lonlat(a["gcj"]))
            ref = a["osm_id"]
            if (
                tag is None
                or a["n"] != i
                or ref not in self.geom
                or dist(pin, self.back(pos)) > 1e-5
                or not self.frame.contains(Point(pos))
                or dist([float(tag.get("data-x")), float(tag.get("data-y"))], pos) > 0.002
            ):
                raise ValueError(f"Verify pin and source for {a['zh']}.")
            if any(dist(pos, other) < 42 for other in self.anchors[:i]):
                warnings.append(a["zh"] + " · check overlapping markers")
            if a["kind"] == "landmark" and f"index-{i:02d}" not in ids:
                raise ValueError("Missing directory entry.")
            poi = Point(self.xy(*lonlat(a["poi"]["location"])))
            points.append(
                dict(
                    name=a["zh"],
                    kind=a["kind"],
                    coordinates=gll(a["gcj"]),
                    xy=[round(x, 3), round(y + spec["offset"], 3)],
                    osm_ref=f"{self.osm[ref]['type']}/{ref}",
                    osm_name=self.name(ref),
                    poi_to_osm_m=round(poi.distance(self.geom[ref]), 1),
                    pin_to_osm_m=round(Point(pin).distance(self.geom[ref]), 1),
                )
            )
        return dict(
            stop_count=len(self.numbered),
            metro_count=sum(a["kind"] == "metro" for a in self.stops),
            scale=spec["scale"],
            north_deg=spec["north"],
            bar_m=spec["bar_m"],
            paper_bar_mm=1000 * spec["bar_m"] / spec["scale"],
            bar_center_x=float(bar.get("x")) + float(bar.get("width")) / 2,
            warnings=warnings,
            points=points,
            locator=self.where,
        )


def build_edition(edition, out, printing=False):
    if edition not in ("wuchang", "shanhaiguan"):
        raise ValueError("Unknown illustrated district.")
    mod = import_module(edition + ".compose")
    svg = mod.build()
    qa = mod.page.check(svg)
    out.mkdir(parents=True, exist_ok=True)
    (out / "walk.svg").write_text(svg, encoding="utf8")
    if printing:
        from print_map import export

        qa["print"] = export(out, qa)
    write(out / "qa.json", qa)
    return qa
