"""Coordinate conversion (GCJ-02 / BD09 / BD09MC -> exact iterative WGS84) and AOI / real-road boundary utilities."""

from __future__ import annotations

import math
from typing import Iterable

import numpy as np
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union

PI = 3.1415926535897932384626
X_PI = PI * 3000.0 / 180.0
EARTH_A = 6378245.0
EARTH_EE = 0.00669342162296594323


def out_of_china(lng: float, lat: float) -> bool:
    return not (73.66 < lng < 135.05 and 3.86 < lat < 53.55)


def _transform_lng(lng: float, lat: float) -> float:
    ret = 300.0 + lng + 2.0 * lat + 0.1 * lng * lng + 0.1 * lng * lat + 0.1 * math.sqrt(abs(lng))
    ret += (20.0 * math.sin(6.0 * lng * PI) + 20.0 * math.sin(2.0 * lng * PI)) * 2.0 / 3.0
    ret += (20.0 * math.sin(lng * PI) + 40.0 * math.sin(lng / 3.0 * PI)) * 2.0 / 3.0
    ret += (150.0 * math.sin(lng / 12.0 * PI) + 300.0 * math.sin(lng / 30.0 * PI)) * 2.0 / 3.0
    return ret


def _transform_lat(lng: float, lat: float) -> float:
    ret = -100.0 + 2.0 * lng + 3.0 * lat + 0.2 * lat * lat + 0.1 * lng * lat + 0.2 * math.sqrt(abs(lng))
    ret += (20.0 * math.sin(6.0 * lng * PI) + 20.0 * math.sin(2.0 * lng * PI)) * 2.0 / 3.0
    ret += (20.0 * math.sin(lat * PI) + 40.0 * math.sin(lat / 3.0 * PI)) * 2.0 / 3.0
    ret += (160.0 * math.sin(lat / 12.0 * PI) + 320.0 * math.sin(lat * PI / 30.0)) * 2.0 / 3.0
    return ret


def wgs84_to_gcj02(lng: float, lat: float) -> tuple[float, float]:
    if out_of_china(lng, lat):
        return lng, lat
    dlat = _transform_lat(lng - 105.0, lat - 35.0)
    dlng = _transform_lng(lng - 105.0, lat - 35.0)
    radlat = lat / 180.0 * PI
    magic = 1.0 - EARTH_EE * (math.sin(radlat) ** 2)
    sqrtmagic = math.sqrt(magic)
    dlat = (dlat * 180.0) / ((EARTH_A * (1.0 - EARTH_EE)) / (magic * sqrtmagic) * PI)
    dlng = (dlng * 180.0) / (EARTH_A / sqrtmagic * math.cos(radlat) * PI)
    return lng + dlng, lat + dlat


def gcj02_to_wgs84_exact(gcj_lng: float, gcj_lat: float, tol: float = 1e-10, max_iter: int = 25) -> tuple[float, float]:
    """Invert GCJ-02 -> WGS84 iteratively to ~1e-10 degree accuracy."""
    if out_of_china(gcj_lng, gcj_lat):
        return gcj_lng, gcj_lat
    wlng, wlat = gcj_lng, gcj_lat
    for _ in range(max_iter):
        glng, glat = wgs84_to_gcj02(wlng, wlat)
        dlng, dlat = gcj_lng - glng, gcj_lat - glat
        wlng += dlng
        wlat += dlat
        if abs(dlng) < tol and abs(dlat) < tol:
            break
    return wlng, wlat


def bd09_to_gcj02(bd_lon: float, bd_lat: float) -> tuple[float, float]:
    x = bd_lon - 0.0065
    y = bd_lat - 0.006
    z = math.sqrt(x * x + y * y) - 0.00002 * math.sin(y * X_PI)
    theta = math.atan2(y, x) - 0.000003 * math.cos(x * X_PI)
    return z * math.cos(theta), z * math.sin(theta)


def parse_amap_aoi_shape(shape_str: str) -> Polygon | MultiPolygon:
    """Parse an AMap GCJ-02 AOI shape string ('lon,lat;...|...') into a valid WGS84 geometry."""
    rings = [r.strip() for r in (shape_str or "").strip().split("|") if r.strip()]
    polys: list[Polygon] = []
    for ring in rings:
        pts = []
        for pair in ring.split(";"):
            if "," not in pair:
                continue
            lon_s, lat_s = pair.strip().split(",", 1)
            pts.append(gcj02_to_wgs84_exact(float(lon_s), float(lat_s)))
        if len(pts) < 3:
            continue
        if pts[0] != pts[-1]:
            pts.append(pts[0])
        poly = Polygon(pts)
        if not poly.is_valid:
            poly = poly.buffer(0)
        if not poly.is_empty:
            polys.append(poly)
    if not polys:
        raise ValueError("No valid polygon rings found in AMap AOI shape string.")
    return polys[0] if len(polys) == 1 else MultiPolygon(polys)


def extend_road_along_axis(geom, ext_m: float = 450.0):
    """Extend extreme ends of a projected road geometry along its PCA tangent to close intersections."""
    if geom.geom_type == "LineString":
        geoms = [geom]
    elif geom.geom_type == "MultiLineString":
        geoms = list(geom.geoms)
    else:
        return geom
    all_xy = np.vstack([np.array(g.coords)[:, :2] for g in geoms if len(g.coords) >= 2])
    mean_xy = all_xy.mean(axis=0)
    _, _, vh = np.linalg.svd(all_xy - mean_xy)
    axis = vh[0] / np.linalg.norm(vh[0])
    proj = (all_xy - mean_xy) @ axis
    p_min = all_xy[int(np.argmin(proj))]
    p_max = all_xy[int(np.argmax(proj))]
    e1 = LineString([tuple(p_min), tuple(p_min - axis * ext_m)])
    e2 = LineString([tuple(p_max), tuple(p_max + axis * ext_m)])
    return unary_union(geoms + [e1, e2])


def build_road_bounded_district(clip_box: Polygon, barriers: Iterable, seed_point: Point) -> Polygon:
    """Split clip_box by real physical barriers (avenues / rivers) and return the piece containing seed_point."""
    split_land = clip_box.difference(unary_union(list(barriers)))
    candidates = [split_land] if split_land.geom_type == "Polygon" else list(split_land.geoms)
    matched = next((g for g in candidates if g.contains(seed_point)), None)
    if matched is None:
        raise RuntimeError("Could not find a closed region containing the seed point.")
    return matched
