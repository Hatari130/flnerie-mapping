"""Independent source checks, route file export and a leg-by-leg reading guide."""

import csv
import math
from urllib.parse import quote, urlencode

import networkx as nx
import numpy as np
from geo import (
    OUT,
    WORK,
    dataset,
    dump,
    eligible,
    geod,
    geom,
    gll,
    gxy,
    ll,
    lonlat,
    name,
    network_graph,
    osm,
    pathxy,
    rawcoords,
    road,
    tog,
)
from layout import NORTH, SCALE, UNIT, anchors, back, legs, sheet, stops
from shapely import distance, line_interpolate_point
from shapely.geometry import LineString, Point
from shapely.ops import substring, unary_union

GYM_JUNCTION = stops[6]["gcj"]
from base import INCLUDE

MAIN = [105571816, 740776416, 105855311, 105570368, 1411750190, 740776415]
CROSS = [1218865132, 1218886699, 1218886839, 1218865066, 1218865193]
DIST = sum(s["metres"] for s in legs)
SEC = sum(s["seconds"] for s in legs)
BASE = OUT / "data"
BASE.mkdir(exist_ok=True, parents=True)


def lines_sample(l, step=2):
    return line_interpolate_point(l, np.append(np.arange(0, l.length, step), l.length))


def checked_corridor():
    # OSM way order and shared node identities precede all screen-space generalisation.
    g = network_graph(MAIN)
    assert nx.is_connected(g)
    assert all(eligible(i) for i in MAIN)
    cross = []
    for i, j, n in zip(MAIN, MAIN[1:], CROSS):
        assert n in set(road[i]["nodes"]) & set(road[j]["nodes"])
        cross.append(Point(g.nodes[n]["p"]))
    p0 = Point(pathxy(legs[0]).coords[1])
    p1 = Point(gxy(stops[-1]["gcj"]))
    pos = [p0] + cross + [p1]
    pts = []
    for i, p, q in zip(MAIN, pos, pos[1:]):
        l = geom[i]
        segment = substring(l, l.project(p), l.project(q))
        if pts:
            assert math.dist(pts[-1], segment.coords[0]) < 0.01
        pts += list(segment.coords)[int(bool(pts)) :]
    for u in [j for j in MAIN if j != 740776415]:
        assert u in INCLUDE
    # No motor tunnels, private access, or gaps created by routing over a geometric crossing.
    assert not any(
        osm[node]["tags"].get("access") in ["no", "private"]
        for node in g.nodes
        if node in osm and osm[node]["type"] == "node"
    )
    return LineString(pts), cross


def osm_href(i):
    return "https://www.openstreetmap.org/" + osm[i]["type"] + "/" + str(i)


def poilink(a):
    return "https://www.amap.com/place/" + a["id"]


def route_href(k):
    a, b = stops[k : k + 2]
    start = a["gcj"] + "," + a["zh"]
    end = b["gcj"] + "," + b["zh"]
    return "https://uri.amap.com/navigation?" + urlencode(
        dict(**{"from": start, "to": end}, mode="walk", src="WuchangWalk", callnative="0"),
        safe=",",
        quote_via=quote,
    )


def save_csv(f, rows):
    with f.open("w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def feature(key, geom, properties):
    return {"type": "Feature", "id": key, "geometry": geom, "properties": properties}


def fc(rows):
    return {"type": "FeatureCollection", "features": rows}


def refid(i):
    return osm[i]["type"] + "/" + str(i)


def nd(x):
    return round(float(x), 1)


def aliases(k):
    return "B" if k == 0 else "A" if k == 11 else str(k)


POINT_CHECKS = [
    ("出口", "OSM 出口 B 与高德相差约18米，采用高德 B 口，按其步行引导接入青龙巷。"),
    (
        "路口",
        "高德标为粮道街与青龙巷交叉口，亦标为中华路与粮道街交叉口。OSM 在此交汇得胜桥、中华路、青龙巷和粮道街。",
    ),
    (
        "临街入口",
        "OSM 标为天天红油赵师傅热干面，描述提及烧麦油饼。与高德店铺中心相差约30米，不能认定为同一店门。按高德粮道街139号的导航入口落点。",
    ),
    (
        "临街入口",
        "OSM 未找到同名店铺。按高德粮道街店入口落点，对照 OSM 粮道街及胭脂路、双柏前街两个相邻路口。",
    ),
    ("校门", "OSM 武汉中学范围覆盖高德学校位置。采用高德南侧临街入口，避免把路线引入校园。"),
    ("临街入口", "OSM 未找到同名店铺。采用高德粮道街店入口，在 OSM 棋盘街口以西的粮道街旁。"),
    (
        "街口",
        "高德场馆位置落在 OSM 翟雅閣健身所内。到门口还需南行38米，主线采用高德进场前的临街转折点，与 OSM 校园支路口核对。",
    ),
    (
        "展馆位置",
        "高德地点在 OSM 标作武昌历史文化博物馆的建筑轮廓内。采用高德和武汉文明网的现名。导航止于临街处，无独立入口字段。",
    ),
    ("临街入口", "高德地点在 OSM 仁济医院旧址建筑内，路线取临昙华林一侧入口。"),
    (
        "临街入口",
        "OSM 地块的别名为瑞典教区旧址。高德入口在建筑群西南侧街边，路线不含上坡及院内游览。",
    ),
    ("临街入口", "高德地点在 OSM 基督教崇真堂建筑内。数字标的是昙华林街边入口，建筑在巷内。"),
    ("出口", "OSM 出口 A 与高德相差约10米，采用高德 A 口。"),
]
READ = [
    "B 口出来，沿青龙巷走到粮道街西端。左手是得胜桥，右转开始逛粮道街。",
    "这个路口一头连着得胜桥的老街巷，一头是粮道街。回望街巷，再向东找早餐铺。",
    "看师傅把烧麦塞进刚出锅的油饼。沿粮道街继续向东，经过胭脂路口。",
    "看招牌上的“原汤”二字。吃完沿粮道街向东，下一站看校门朝街的一面。",
    "站在粮道街看校名石和背后的校园，沿街继续走即可。",
    "看一整锅豆皮翻面、切成方块。再往东过棋盘街，左转进云架桥，走到昙华林再左转。",
    "抬头找一对方烟囱和舒展的屋檐。圆标在临街岔口，沿主街继续向西，无需穿过校园。",
    "看十四中旁的木格门窗和“惟楚有材”匾额。沿街往西，留意另一侧的连续拱廊。",
    "从街边找两层拱廊和中央台阶。往西过胭脂路口，转入昙华林步行街。",
    "从街边入口向坡上望，找陡屋顶和旧楼的拱窗。走进院子需要另计路程。",
    "临街的灰砖门楼是入口，教堂在巷子深处。看过门楼，继续走到得胜桥一带。",
    "从 A 口乘地铁 5 号线离开，也可以在得胜桥附近继续散步。",
]


def check():
    corridor, cross = checked_corridor()
    curve = unary_union([geom[i] for i in MAIN])
    gj = []
    poi_rows = []
    leg_rows = []
    details = []
    guide = []
    total = 0
    all_d = []
    endpoint = []
    gaps = []
    footprints = [
        (i, geom[i])
        for i in osm
        if osm[i]["tags"].get("building") and geom[i].geom_type == "Polygon"
    ]
    assert len(legs) == 11 and len(stops) == 12 and len(anchors) == 12
    for i, a in enumerate(stops):
        z = Point(gxy(a["gcj"]))
        k = a["osm_id"]
        p = a["poi"]
        q = Point(gxy(p["location"]))
        v = gll(a["gcj"])
        assert math.dist(sheet(z.coords[0]), anchors[i]) < 0.005
        assert math.dist(back(anchors[i]), z.coords[0]) < 1e-5
        assert math.dist(gxy(tog(z.coords[0])), z.coords[0]) < 0.1
        assert all(math.dist(z.coords[0], gxy(s["gcj"])) > 30 for s in stops[:i])
        if i in (4, 6, 7, 8, 9, 10):
            assert geom[k].covers(q)
        if i == 6:
            assert (
                Point(gxy(GYM_JUNCTION)).distance(geom[105570368].intersection(geom[105855319])) < 6
            )
        mode, remark = POINT_CHECKS[i]
        nc = name(k) or osm[k]["tags"].get("ref", "")
        poi_rows.append(
            {
                "序号": aliases(i),
                "图上名称": a["zh"],
                "落点类型": mode,
                "高德地点名称": p["name"],
                "高德编号": a["id"],
                "地址": p["address"],
                "高德地点GCJ02": p["location"],
                "高德导航入口GCJ02": a["door"],
                "图上落点GCJ02": a["gcj"],
                "经度WGS84": v[0],
                "纬度WGS84": v[1],
                "地点至落点m": nd(z.distance(q)),
                "OSM参照": nc,
                "OSM对象": refid(k),
                "地点到参照几何m": nd(geom[k].distance(q)),
                "落点到参照几何m": nd(geom[k].distance(z)),
                "落点到主街线m": nd(curve.distance(z)),
                "核对说明": remark,
                "高德地点页": poilink(a),
                "OSM链接": osm_href(k),
            }
        )
        gj.append(
            feature(
                "stop-" + str(i),
                {"type": "Point", "coordinates": v},
                {
                    "order": i,
                    "name": a["zh"],
                    "label": aliases(i),
                    "kind": mode,
                    "amap_id": a["id"],
                    "osm_ref": refid(k),
                    "note": remark,
                    "geo_source": "AMap GCJ-02 → WGS84",
                },
            )
        )
        guide.append(
            {
                "n": i,
                "name": a["zh"],
                "en": a["en"],
                "entry": mode,
                "read": READ[i],
                "note": remark,
                "addr": p["address"],
                "accumulated": total,
                "pin": poilink(a),
                "osm": osm_href(k),
            }
        )
        if i == len(legs):
            continue
        b = stops[i + 1]
        r = legs[i]
        assert r["origin"] == a["gcj"] and r["destination"] == b["gcj"]
        l = pathxy(r)
        raw = rawcoords(r)
        assert len(raw) >= 2 and r["metres"] > 0
        assert not any(l.intersects(poly) for j, poly in footprints)
        samples = lines_sample(l)
        distances = distance(samples, curve)
        ds = np.percentile(distances, [50, 95, 100])
        all_d.extend(list(distances))
        ds0 = Point(l.coords[0]).distance(z)
        ds1 = Point(l.coords[-1]).distance(Point(gxy(b["gcj"])))
        endpoint.extend([ds0, ds1])
        if i:
            gaps.append(math.dist(pathxy(legs[i - 1]).coords[-1], l.coords[0]))
        inst = "，".join(s["instruction"] for s in r["steps"])
        total += r["metres"]
        meta = {
            "number": i + 1,
            "origin": a["zh"],
            "destination": b["zh"],
            "metres": r["metres"],
            "seconds": r["seconds"],
            "nav": route_href(i),
            "instructions": inst,
            "checked_utc": r["checked"],
            "osm_p95_m": nd(ds[1]),
            "osm_max_m": nd(ds[2]),
        }
        guide[-1].update(next=b["zh"], **meta)
        details.append(
            feature(
                "leg-" + str(i + 1),
                {"type": "LineString", "coordinates": [gll(u) for u in raw]},
                dict(**meta, geo_source="AMap walking API v3 · GCJ-02 → WGS84"),
            )
        )
        leg_rows.append(
            {
                "路段": i + 1,
                "起点": a["zh"],
                "终点": b["zh"],
                "高德步行m": r["metres"],
                "累计m": total,
                "高德预计秒": r["seconds"],
                "高德折线投影长m": nd(l.length),
                "折线起点离圆标m": nd(ds0),
                "折线终点离圆标m": nd(ds1),
                "距OSM街线中位m": nd(ds[0]),
                "距OSM街线P95m": nd(ds[1]),
                "距OSM街线最大m": nd(ds[2]),
                "高德步行提示": inst,
                "高德分段链接": route_href(i),
            }
        )
    geom_all = unary_union([pathxy(leg) for leg in legs])
    deviations = [nd(geom_all.distance(p)) for p in cross]
    assert max(deviations) < 15 and max(gaps) < 2
    assert max(endpoint) < 10
    assert max(all_d) < 40 and np.percentile(all_d, 95) < 12
    assert total == DIST == 2727
    assert SEC == 2181
    assert abs(geod.inv(*ll(*back((782, 91))), *ll(*back((782 + 300 * UNIT, 91))))[2] - 300) < 0.01
    save_csv(BASE / "点位对照.csv", poi_rows)
    save_csv(BASE / "逐段核对.csv", leg_rows)
    dump(BASE / "步行点位.geojson", fc(gj))
    dump(BASE / "高德步行路线.geojson", fc(details))
    dump(
        BASE / "OSM路网核对线.geojson",
        fc(
            [
                feature(
                    "walk-corridor",
                    {"type": "LineString", "coordinates": [lonlat(u) for u in corridor.coords]},
                    {
                        "description": "仅用于核对的道路中心线，由青龙巷接入点至得胜桥，未补画 B 口接驳。",
                        "ways": ",".join(map(str, MAIN)),
                        "attribution": "© OpenStreetMap contributors · ODbL",
                    },
                )
            ]
            + [
                feature(
                    str(n),
                    {"type": "Point", "coordinates": lonlat(p.coords[0])},
                    {"osm_node": str(n), "dist_to_amap_m": d},
                )
                for p, n, d in zip(cross, CROSS, deviations)
            ]
        ),
    )
    dump(WORK / "guide.json", guide)
    metrics = {
        "amap_utc": max(leg["checked"] for leg in legs),
        "osm_utc": dataset["timestamp"],
        "legs": len(legs),
        "metres": DIST,
        "seconds": SEC,
        "map_anchors": len(stops),
        "scale_denominator": SCALE,
        "rotation_from_true_north_deg": NORTH,
        "samples": len(all_d),
        "sample_interval_m": 2,
        "p50_m": nd(np.median(all_d)),
        "p95_m": nd(np.percentile(all_d, 95)),
        "max_m": nd(max(all_d)),
        "fraction_within_10m_percent": nd(np.mean(np.array(all_d) <= 10) * 100),
        "max_endpoint_offset_m": nd(max(endpoint)),
        "largest_gap_m": nd(max(gaps)),
        "cartographic_length_m": nd(sum(pathxy(r).length for r in legs)),
        "osm_comparison_length_m": nd(corridor.length),
        "osm_refs": MAIN,
        "osm_nodes": CROSS,
        "amap_offset_at_osm_nodes_m": deviations,
        "unconnected_building_crossings": 0,
        "building_polygons_tested": len(footprints),
    }
    dump(BASE / "检查结果.json", metrics)
    print("GIS checks passed:", DIST, "m,", len(all_d), "samples,", metrics["p95_m"], "m at P95")
    return metrics


if __name__ == "__main__":
    check()
