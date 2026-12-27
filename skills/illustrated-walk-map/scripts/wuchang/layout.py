"""A4 paper space, units = 210/1240 mm.  Projection is conformal to paper to first order at centre."""

import math

from geo import D, geom, gxy, load, pathxy
from shapely.affinity import affine_transform
from shapely.geometry import box

WIDTH = 1240
HEIGHT = 1240 * 297 / 210
SCALE = 7000
UNIT = WIDTH / (0.210 * SCALE)
NORTH = -28.0
CX, CY = 619, 568
t = math.radians(NORTH)
cc, ss = math.cos(t) * UNIT, math.sin(t) * UNIT


def sheet(p):
    x, y = p
    return (CX + cc * x + ss * y, CY + ss * x - cc * y)


def back(p):
    u, v = p[0] - CX, p[1] - CY
    return ((cc * u + ss * v) / UNIT**2, (ss * u - cc * v) / UNIT**2)


def paper_geom(g):
    return affine_transform(g, [cc, ss, ss, -cc, CX, CY])


pg = {k: paper_geom(v) for k, v in geom.items()}
stops = load(D / "stops.json")
legs = load(D / "walking.json")
anchors = [sheet(gxy(p["gcj"])) for p in stops]
trace = [paper_geom(pathxy(r)) for r in legs]
frame = box(65, 179, 1177, 1250)
