"""Shared metric projection and source records. x east and y north, metres."""

import json
import math
import os
from itertools import pairwise
from pathlib import Path

import networkx as nx
from coordinates import gcj02_to_wgs84_exact, wgs84_to_gcj02
from pyproj import CRS, Geod, Transformer
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, unary_union

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "assets" / "wuchang"
OUT = Path(os.environ["WUCHANG_BUILD_OUT"])
WORK = OUT


def load(path):
    return json.loads(path.read_text("utf-8-sig"))


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf8")


LON, LAT = 114.3038, 30.55245
crs = CRS.from_proj4(f"+proj=aeqd +lon_0={LON} +lat_0={LAT} +datum=WGS84 +units=m +no_defs")
xy = Transformer.from_crs("EPSG:4326", crs, always_xy=True).transform
ll = Transformer.from_crs(crs, "EPSG:4326", always_xy=True).transform
geod = Geod(ellps="WGS84")


def gxy(p):
    return xy(*gcj02_to_wgs84_exact(*map(float, p.split(","))))


def gll(p):
    return [round(a, 7) for a in gcj02_to_wgs84_exact(*map(float, p.split(",")))]


def lonlat(p):
    return [round(a, 7) for a in ll(*p)]


def tog(p):
    lon, lat = wgs84_to_gcj02(*ll(*p))
    return f"{lon:.6f},{lat:.6f}"


def shape(a):
    if a["type"] == "node":
        return Point(xy(a["lon"], a["lat"]))
    p = [xy(e["lon"], e["lat"]) for e in a["geometry"]]
    return (
        Polygon(p)
        if p[0] == p[-1] and (a["tags"].get("area") == "yes" or not a["tags"].get("highway"))
        else LineString(p)
    )


dataset = load(D / "osm.json")
osm = {z["id"]: z for z in dataset["elements"]}
assert len(osm) == len(dataset["elements"])
geom = {i: shape(a) for i, a in osm.items()}
road = {
    i: a
    for i, a in osm.items()
    if a["type"] == "way" and a["tags"].get("highway") and geom[i].geom_type == "LineString"
}


def name(i):
    return osm[i]["tags"].get("name", "")


def hw(i):
    return osm[i]["tags"].get("highway", "")


def eligible(i):
    t = road[i]["tags"]
    return (
        t.get("access") not in ("private", "no", "customers")
        and t.get("foot") not in ("private", "no")
        and t.get("indoor") != "yes"
        and t.get("highway")
        not in [
            "motorway",
            "trunk",
            "cycleway",
            "primary_link",
            "secondary_link",
            "corridor",
            "construction",
        ]
        and t.get("tunnel") != "yes"
        and t.get("area") != "yes"
    )


network = [i for i in road if eligible(i)]


def network_graph(subset=network):
    g = nx.Graph()
    for i in subset:
        a = road[i]
        ids = a["nodes"]
        for n, p in zip(ids, geom[i].coords):
            g.add_node(n, p=p)
        for x, y in pairwise(ids):
            g.add_edge(x, y, way=i, metres=math.dist(g.nodes[x]["p"], g.nodes[y]["p"]))
    return g


def near(geom1, way_ids):
    return nearest_points(geom1, unary_union([geom[i] for i in way_ids]))[1]


def rawcoords(r):
    points = []
    for s in r["steps"]:
        for coord in s["polyline"].split(";"):
            if coord and (not points or coord != points[-1]):
                points.append(coord)
    return points


def pathxy(r):
    return LineString([gxy(p) for p in rawcoords(r)])
