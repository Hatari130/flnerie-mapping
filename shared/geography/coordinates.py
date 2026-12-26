"""GCJ-02 conversion. Source: shared/geography/coordinates.py. Bundled for standalone use."""

import math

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


def gcj02_to_wgs84_exact(
    gcj_lng: float, gcj_lat: float, tol: float = 1e-10, max_iter: int = 25
) -> tuple[float, float]:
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
