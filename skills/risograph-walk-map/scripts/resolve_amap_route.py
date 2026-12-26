"""Resolve POIs, metro stations, and real pedestrian walking routes via AMap Web API -> WGS84 JSON."""

from __future__ import annotations

import argparse
import json
import os
import time
from difflib import SequenceMatcher
from pathlib import Path

import requests
from geo_utils import gcj02_to_wgs84_exact
from pyproj import Geod


def load_amap_key(repo_root: Path) -> str:
    env_key = os.environ.get("AMAP_KEY", "").strip()
    if env_key:
        return env_key
    # A single-skill installation and a full checkout can both have local credentials.
    roots = [repo_root]
    if repo_root.parent.name == "skills" and (repo_root.parent.parent / "works/catalog.json").is_file():
        roots.append(repo_root.parent.parent)
    for base in roots:
        local_cfg = base / "config.local.json"
        if not local_cfg.is_file():
            continue
        cfg = json.loads(local_cfg.read_text(encoding="utf-8"))
        key = str(cfg.get("amap", {}).get("api_key", "")).strip()
        if key and "YOUR_" not in key:
            return key
    raise RuntimeError("AMap API key missing. Set AMAP_KEY env var or create config.local.json from config.example.json.")


def _norm(s: str) -> str:
    return "".join(str(s or "").lower().split())


def search_amap_poi(keyword: str, city: str, api_key: str, timeout: int = 12) -> dict:
    r = requests.get(
        "https://restapi.amap.com/v3/place/text",
        params={
            "key": api_key,
            "keywords": keyword,
            "city": city,
            "citylimit": "true",
            "offset": 10,
            "page": 1,
            "extensions": "base",
            "output": "json",
        },
        timeout=timeout,
    )
    r.raise_for_status()
    payload = r.json()
    if payload.get("status") != "1":
        raise RuntimeError(f"AMap search failed for {keyword!r}: {payload.get('info')}")
    pois = payload.get("pois", [])
    if not pois:
        raise RuntimeError(f"No AMap candidates found for {keyword!r} in {city!r}")

    def score(item: dict) -> float:
        q = _norm(keyword)
        n = _norm(item.get("name", ""))
        c = _norm(item.get("cityname", ""))
        s = SequenceMatcher(None, q, n).ratio()
        if q in n or n in q:
            s += 0.2
        if _norm(city) in c:
            s += 0.3
        return min(1.0, s)

    best = max(pois, key=score)
    glon, glat = map(float, best["location"].split(","))
    wlon, wlat = gcj02_to_wgs84_exact(glon, glat)
    addr = best.get("address")
    if isinstance(addr, list):
        addr = "".join(str(x) for x in addr)
    return {
        "input_name": keyword,
        "resolved_name": best.get("name", ""),
        "poi_id": best.get("id", ""),
        "address": str(addr or ""),
        "city": best.get("cityname", ""),
        "district": best.get("adname", ""),
        "lng_gcj02": glon,
        "lat_gcj02": glat,
        "lng_wgs84": round(wlon, 6),
        "lat_wgs84": round(wlat, 6),
        "confidence": round(score(best), 3),
    }


def fetch_amap_walking_leg(origin_gcj: tuple[float, float], dest_gcj: tuple[float, float], api_key: str, timeout: int = 12) -> tuple[int, list[list[float]]]:
    r = requests.get(
        "https://restapi.amap.com/v3/direction/walking",
        params={
            "key": api_key,
            "origin": f"{origin_gcj[0]:.6f},{origin_gcj[1]:.6f}",
            "destination": f"{dest_gcj[0]:.6f},{dest_gcj[1]:.6f}",
        },
        timeout=timeout,
    )
    r.raise_for_status()
    payload = r.json()
    path = payload.get("route", {}).get("paths", [{}])[0]
    dist_m = int(path.get("distance", 0))
    coords_wgs = []
    for step in path.get("steps", []):
        for pair in step.get("polyline", "").split(";"):
            if "," in pair:
                glon, glat = map(float, pair.split(","))
                wlon, wlat = gcj02_to_wgs84_exact(glon, glat)
                coords_wgs.append([round(wlon, 6), round(wlat, 6)])
    return dist_m, coords_wgs


def main() -> None:
    parser = argparse.ArgumentParser(description="Resolve AMap POIs, metros, and real pedestrian route into WGS84 JSON.")
    parser.add_argument("--config", required=True, help="Path to work config.json")
    parser.add_argument("--delay", type=float, default=0.45, help="Seconds between API requests (avoids QPS limit)")
    args = parser.parse_args()

    cfg_path = Path(args.config).resolve()
    work_dir = cfg_path.parent
    repo_root = Path(__file__).resolve().parent.parent
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))

    api_key = load_amap_key(repo_root)
    city = cfg["city"]
    data_dir = work_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    pois = []
    for stop in cfg["stops"]:
        query = stop.get("amap_query") or stop["name"]
        res = search_amap_poi(query, city, api_key)
        pois.append(res)
        print(f"POI   {query:12s} -> {res['resolved_name']} ({res['lng_wgs84']}, {res['lat_wgs84']}) | {res['address']}")
        time.sleep(args.delay)

    metros = []
    for m in cfg.get("metros", []):
        query = m["amap_query"]
        res = search_amap_poi(query, city, api_key)
        metros.append(res)
        print(f"METRO {query:12s} -> {res['resolved_name']} ({res['lng_wgs84']}, {res['lat_wgs84']})")
        time.sleep(args.delay)

    poi_out = work_dir / cfg["files"]["pois_json"]
    poi_out.write_text(json.dumps({"pois": pois, "metros": metros}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved POIs:", poi_out)

    geod = Geod(ellps="WGS84")
    legs = []
    total_m = 0
    for i in range(len(pois) - 1):
        a, b = pois[i], pois[i + 1]
        _, _, straight_m = geod.inv(a["lng_wgs84"], a["lat_wgs84"], b["lng_wgs84"], b["lat_wgs84"])
        dist_m, coords_wgs = fetch_amap_walking_leg(
            (a["lng_gcj02"], a["lat_gcj02"]),
            (b["lng_gcj02"], b["lat_gcj02"]),
            api_key,
        )
        total_m += dist_m
        legs.append({
            "from": a["input_name"],
            "to": b["input_name"],
            "distance_m": dist_m,
            "straight_m": round(straight_m),
            "coords_wgs84": coords_wgs,
        })
        print(f"LEG   {i+1:02d}->{i+2:02d}: straight={straight_m:.0f}m | AMap walk={dist_m}m")
        time.sleep(args.delay)

    route_out = work_dir / cfg["files"]["walking_route_json"]
    route_out.write_text(json.dumps({"total_distance_m": total_m, "legs": legs}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved walking route ({total_m / 1000:.2f} km):", route_out)


if __name__ == "__main__":
    main()
