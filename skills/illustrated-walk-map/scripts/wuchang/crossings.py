"""Street intersection checks independent of route fitting."""

from audit import BASE, nd, save_csv
from geo import D, geom, gxy, load, lonlat, pathxy, road
from layout import legs
from shapely.geometry import Point
from shapely.ops import unary_union

INTERSECTIONS = [
    ("B0FFLKY2WC", 740776416, 105571816),
    ("B0FFLL9A8R", 740776416, 105854041),
    ("B0FFGGLPOH", 740776416, 105854054),
    ("B0FFGGLQ0C", 740776416, 105855323),
    ("B0FFGGLLEQ", 740776416, 911693764),
    ("B0FFLKX0GJ", 740776416, 105855311),
    ("B0FFGGEAN7", 105570368, 105855311),
    ("B0FFGGE3KD", 105570368, 105854054),
]


def inspect():
    a = load(D / "comparison.json")
    rows = []
    track = unary_union([pathxy(l) for l in legs])
    for k, i, j in INTERSECTIONS:
        poi = a[k]
        (node,) = set(road[i]["nodes"]) & set(road[j]["nodes"])
        loc = geom[i].coords[road[i]["nodes"].index(node)]
        lng, lat = lonlat(loc)
        q = Point(gxy(poi["location"]))
        d = q.distance(Point(loc))
        assert d < 15 and track.distance(q) < 14
        row = {
            "交叉口": poi["name"],
            "高德地点ID": k,
            "高德GCJ02": poi["location"],
            "高德转WGS84经度": poi["wgs84"][0],
            "高德转WGS84纬度": poi["wgs84"][1],
            "OSM节点": node,
            "OSM经度": lng,
            "OSM纬度": lat,
            "两源路口间距m": nd(d),
            "高德步行线距OSM节点m": nd(track.distance(Point(loc))),
            "OSM街道I": i,
            "OSM街道II": j,
            "高德": "https://www.amap.com/place/" + k,
            "OSM": "https://www.openstreetmap.org/node/" + str(node),
        }
        rows.append(row)
    save_csv(BASE / "路口对照.csv", rows)
    print("junction errors", [row["两源路口间距m"] for row in rows])
    assert geom[81641900].contains(Point(gxy(a["B001B0I4K0"]["location"])))
    return rows


if __name__ == "__main__":
    inspect()
