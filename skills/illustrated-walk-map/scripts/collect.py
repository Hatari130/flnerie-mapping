"""Collect a small district's POI candidates and OSM ways, or convert cached results offline."""

import argparse
import json
import os
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from cartography import lonlat, read, write
from coordinates import gcj02_to_wgs84_exact
from prepare import feature


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request_json(url, body=None):
    req = Request(url, data=body, headers={"User-Agent": "FlanerieMapping/1.0 (neighborhood sheet)"})
    try:
        with build_opener(NoRedirect).open(req, timeout=70) as response:
            return json.load(response)
    except (ValueError, OSError) as exc:
        raise SystemExit(
            f"Map service unavailable ({type(exc).__name__}). Check access or use a local file."
        ) from None


def amap(city, keywords, ids):
    key = os.environ.get("AMAP_KEY", "").strip()
    if not key and os.environ.get("MAP_CONFIG"):
        key = read(os.environ["MAP_CONFIG"]).get("amap", {}).get("api_key", "").strip()
    if not key:
        raise SystemExit("Set AMAP_KEY or MAP_CONFIG locally, or provide --amap-file.")
    queries = [
        (
            "v3/place/text",
            dict(keywords=name, city=city, citylimit="true", offset=12, page=1, extensions="base"),
        )
        for name in keywords
    ]
    queries += [("v5/place/detail", dict(id=code, show_fields="navi")) for code in ids]
    for i, (path, fields) in enumerate(queries):
        if i:
            time.sleep(0.45)
        response = request_json(
            "https://restapi.amap.com/"
            + path
            + "?"
            + urlencode(dict(key=key, output="json", **fields))
        )
        if response.get("status") != "1":
            code = str(response.get("infocode", ""))
            raise SystemExit(
                "AMap error " + (code if code.isdigit() and len(code) <= 6 else "unknown")
            )
        yield from response.get("pois", [])


def cached_places(obj):
    if isinstance(obj, list):
        yield from obj
    elif "pois" in obj:
        yield from obj["pois"]
    elif "location" in obj:
        yield obj
    else:
        for entry in obj.values():
            if isinstance(entry, dict):
                yield from cached_places(entry)


def as_wgs(value):
    return list(map(lambda v: round(v, 7), gcj02_to_wgs84_exact(*lonlat(value.split(",")))))


def candidates(places):
    output = {}
    for row in places:
        if not row.get("id") or not row.get("location") or not row.get("name"):
            continue
        code = row["id"]
        centre = as_wgs(row["location"])
        entrance = (
            (row.get("navi") or {}).get("entr_location")
            if isinstance(row.get("navi"), dict)
            else None
        )
        item = feature(
            "Point",
            centre,
            "landmark",
            source="高德地图",
            amap_id=code,
            name=row["name"],
            address=row.get("address") or "",
            district=row.get("adname") or "",
            source_review_flag=True,
        )
        if isinstance(entrance, str) and entrance:
            item["properties"]["entrance_wgs84"] = as_wgs(entrance)
        elif code in output:
            continue
        output[code] = item
    return list(output.values())


def osm_data(bbox):
    west, south, east, north = bbox
    lonlat([west, south])
    lonlat([east, north])
    if west >= east or south >= north:
        raise SystemExit("Expected west south east north.")
    rect = f"({south},{west},{north},{east})"
    clauses = "".join(
        f"way[{tag}]{rect};"
        for tag in ('"highway"', '"railway"', '"building"', '"natural"="water"', '"leisure"="park"')
    )
    query = (
        f'[out:json][timeout:50];({clauses}node["railway"="subway_entrance"]{rect};);out body geom;'
    )
    return request_json(
        "https://overpass-api.de/api/interpreter", urlencode(dict(data=query)).encode()
    )


def convert_osm(data):
    if data.get("remark") or "elements" not in data:
        raise ValueError("OSM query incomplete. Reduce the district or use a complete extract.")
    streets, context = [], []
    for e in data["elements"]:
        tags = e.get("tags", {})
        key = f"{e['type']}/{e['id']}"
        props = {
            k: tags[k]
            for k in (
                "name",
                "name:zh",
                "highway",
                "junction",
                "bridge",
                "tunnel",
                "layer",
                "area",
                "access",
                "ref",
                "railway",
                "building",
                "natural",
                "leisure",
            )
            if k in tags
        }
        if e["type"] == "node" and tags.get("railway") == "subway_entrance":
            context.append(feature("Point", [e["lon"], e["lat"]], "metro", osm_id=key, **props))
            continue
        if e["type"] != "way" or not e.get("geometry"):
            continue
        coords = [[p["lon"], p["lat"]] for p in e["geometry"]]
        if len(coords) < 2:
            continue
        if tags.get("highway"):
            streets.append(feature("LineString", coords, "street", osm_id=key, **props))
        elif coords[0] == coords[-1] and len(coords) > 3:
            kind = "water" if tags.get("natural") == "water" else "context"
            context.append(feature("Polygon", [coords], kind, osm_id=key, **props))
        elif tags.get("railway"):
            context.append(feature("LineString", coords, "rail", osm_id=key, **props))
    return streets, context


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--city", help="AMap adcode or city name")
    ap.add_argument("--query", action="append", default=[], help="Name to check, repeatable")
    ap.add_argument(
        "--poi-id", action="append", default=[], help="Known AMap ID to retrieve entrance details"
    )
    ap.add_argument(
        "--amap-file", type=Path, action="append", default=[], help="Local GCJ-02 place responses"
    )
    modes = ap.add_mutually_exclusive_group()
    modes.add_argument("--bbox", type=float, nargs=4, metavar=("W", "S", "E", "N"))
    modes.add_argument("--overpass-file", type=Path, help="Existing Overpass out geom JSON")
    args = ap.parse_args()
    if args.query and not args.city:
        ap.error("Supply --city when searching by name.")
    use_pois = args.query or args.poi_id or args.amap_file
    use_osm = args.bbox or args.overpass_file
    if not use_pois and not use_osm:
        ap.error("Supply POI or OSM input.")
    args.out.mkdir(parents=True, exist_ok=True)
    for part in (["candidates"] if use_pois else []) + (["roads", "context"] if use_osm else []):
        if (args.out / (part + ".geojson")).exists():
            ap.error("Select a fresh output folder to preserve reviewed files.")

    def save(name, features, source):
        write(
            args.out / (name + ".geojson"),
            dict(type="FeatureCollection", attribution=source, features=features),
        )
        print(f"{name} · {len(features)}")

    if use_pois:
        rows = [p for file in args.amap_file for p in cached_places(read(file))]
        if args.query or args.poi_id:
            rows.extend(amap(args.city, args.query, args.poi_id))
        save("candidates", candidates(rows), "高德地图")
    if use_osm:
        data = read(args.overpass_file) if args.overpass_file else osm_data(args.bbox)
        streets, other = convert_osm(data)
        for name, features in (("roads", streets), ("context", other)):
            save(
                name,
                features,
                "© OpenStreetMap contributors · https://www.openstreetmap.org/copyright",
            )


if __name__ == "__main__":
    main()
