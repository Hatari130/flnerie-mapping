"""Classified OSM streets and orientation. Wuchang walk, Wuhan."""

import math

from geo import D as DATADIR
from geo import gxy, load, name, road
from ink import (
    I,
    M,
    P,
    T,
    dot,
    f,
    g,
    layer,
    move,
    p,
    path_d,
    points_d,
    rect,
    stroke,
    txt,
)
from layout import NORTH, UNIT, WIDTH, pg, sheet, t, trace
from shapely.geometry import LineString, Point, box

# Corrections for graphic selection without moved or invented street links.
# Minor parallel vehicle lanes on Minzhu Rd merge into a single white ribbon at print scale.
WEIGHTS = {
    "中山路": 25,
    "民主路": 23.3,
    "得胜桥": 21,
    "粮道街": 29,
    "昙华林": 28,
    "云架桥": 22,
    "胭脂路": 21,
    "中华路": 25,
    "青龙巷": 16,
    "棋盘街": 17,
    "后补街": 18,
    "三道街": 16,
    "楚材街": 17,
    "双柏前街": 16,
    "涵三宫": 15.8,
    "古刹巷": 15,
    "戈甲营": 15.3,
    "粮道大巷": 14,
    "横街": 14,
    "沙湖南巷": 15.5,
    "武昌路": 17,
    "鼓架坡": 12,
    "安全巷": 11.5,
    "马家巷": 12.5,
    "郎家巷": 14,
    "黄家巷": 13,
    "楚材巷": 12,
    "江家巷": 12,
    "朱家巷": 14,
    "学道村": 13,
    "荆南街": 13,
    "双柏后街": 12,
    "火炬路": 16,
    "忠孝门": 16,
}
INCLUDE = [
    231776108,
    231776111,
    105855307,
    740776415,
    105570369,
    105571816,
    740776416,
    105855311,
    105570368,
    1411750190,
    911693764,
    105855318,
    105855322,
    105854054,
    105854047,
    105854051,
    105854041,
    1314157063,
    105854035,
    105854039,
    105854055,
    105854050,
    1314157054,
    1228232192,
    1314157068,
    1314157067,
    1314157059,
    1314157066,
    1314157061,
    1314157062,
    1314157065,
    105855308,
    1314157064,
    105855312,
    105855323,
    1314161459,
    1314161460,
    105855306,
    1314161458,
    105855316,
    1314161461,
    1314161464,
    1314161463,
    203964372,
    1228232191,
    1314161462,
    231778171,
    455186807,
    105570468,
    105859630,
    917269324,
]


def cut(i):
    if name(i) == "中山路":
        return box(63, 177, 470, 367)
    if name(i) == "民主路":
        return box(65, 210, 1174, 1265)
    return box(68, 166, 1172, 1249)


def segments():
    chosen = {i: pg[i].intersection(cut(i)) for i in INCLUDE}
    i = 1314157061
    j = road[i]["nodes"].index(12163444146)
    chosen[i] = LineString(list(pg[i].coords)[j:])
    return chosen


def width(i):
    if i == 105854047:
        return 14
    return WEIGHTS.get(name(i), 11.5)


def streetlines():
    parts = []
    for i, l in segments().items():
        if l.is_empty:
            continue
        if l.geom_type == "LineString":
            for v in (l.coords[0], l.coords[-1]):
                if Point(v).distance(cut(i).boundary) > 1 and any(
                    j != i and Point(v).distance(pg[j]) < 0.05 for j in INCLUDE
                ):
                    parts.append(dot(v[0], v[1], width(i) / 2, P))
        parts.append(
            stroke(
                path_d(l),
                P,
                width(i),
                f'id="way-{i}" data-name="{name(i)}" data-osm="{i}" stroke-linecap="butt"',
            )
        )
    approach = load(DATADIR / "north-access.json")["step"]["polyline"].split(";")
    parts.append(
        stroke(
            points_d([sheet(gxy(c)) for c in approach]),
            P,
            10.5,
            'id="wushengmen-north-footway" data-source="AMap"',
        )
    )
    # The connection from Exit B is absent in OSM. AMap routes via this exact short leg.
    pts = list(trace[0].coords)
    parts.append(stroke(points_d(pts[:2]), P, 14, 'id="entry-b-access" data-source="AMap"'))
    return layer("streets", "街巷 · OpenStreetMap 与高德地铁接驳线", parts)


def sign(x, y, r, cn, en, w, key, esz=14.5, fs=16.4):
    gap = WIDTH / 210
    return g(
        [
            rect(-w / 2, 0, w, 23.5, I),
            txt(0, 17.5, cn, fs, P, 630, gap=1.7),
            txt(0, 43, en, esz, I, 670, latin=True),
        ],
        "translate(" + f(x) + " " + f(y + r + gap) + ")",
        key,
        cn,
        'class="caption"',
    )


def metro():
    return dot(0, 0, 17.4, "#fff") + dot(0, 0, 14.2, M) + txt(0, 6.5, "M", 18.7, P, 800, latin=True)


def disc(n, x, y, r=20.7, ring=False):
    return (
        (dot(x, y, r + 2.6, P) if ring else "")
        + dot(x, y, r, T)
        + txt(x, y + r * 0.373, n, r * (1.28 if n < 10 else 1.07), P, 740, latin=True)
    )


def compass():
    ax, ay = 1129, 97
    tick = [
        p("M0 -38L9 3L0 0L-9 3Z", "#E06641"),
        p("M0 -38L0 0L-9 3Z", "#BA563E"),
        p("M-9 3L0 0L9 3L0 32Z", P),
        p("M0 0L9 3L0 32Z", "#DAECEC"),
        dot(0, 0, 3.1, I),
    ]
    needle = [
        dot(ax, ay, 30, "none", 'stroke="#528F97" stroke-width="1.6"'),
        move(tick, ax, ay, 1, NORTH, key="north-needle"),
        txt(ax + 51 * math.sin(t), ay - 51 * math.cos(t) + 5.7, "N", 17.8, I, 850, latin=True),
    ]
    x, y = 782, 91
    L = 300 * UNIT
    rule = [txt(x + L / 2, y - 15, "1 : 7 000", 17, I, 680, gap=1.36, latin=True)]
    for i in range(3):
        rule.append(rect(x + i * L / 3, y, L / 3, 6.6, I if i % 2 == 0 else P))
    rule.append(rect(x, y, L, 6.6, "none", ex=f'stroke="{I}" stroke-width="1" id="scale-300"'))
    for i, z in enumerate(("0", "100", "200", "300 m")):
        rule.append(txt(x + i * L / 3, y + 27, z, 14.9, I, 660, gap=0.14, latin=True))
    return layer("orientation", "真北及图示比例尺", needle + rule)


def title():
    # Monoline lettering, hand drawn in the same family as the original Hankou title.
    han = [
        "M7 3L7 15L30 14L30 2L7 3M8 9L29 8M6 20L31 19M1 26L36 25M16 26Q12 32 6 36L31 33M26 29L34 37",
        "M11 1Q8 9 1 14M8 8L8 19M18 2L18 14Q18 18 24 17L31 17Q35 17 35 12M14 13Q24 10 32 4M2 25L35 24M18 20L18 37",
        "M1 12L16 11M10 2L9 36M9 13L1 28M10 17L16 23M18 11L36 10M26 1L26 36M25 13Q23 23 15 31M28 13Q30 22 37 29",
        "M6 19L31 18M18 6L18 31",
        "M1 6L4 12M15 4L12 11M1 16L15 15M8 2L8 36M8 18L0 31M10 21L15 26M25 1L27 5M19 8L33 7L33 21L19 22M19 15L33 14M19 8L19 36L26 32M23 22Q27 31 37 35M29 28L35 23",
        "M1 4L6 9M1 18L7 17L6 31M2 36L7 31Q13 35 20 35L36 34M15 2L18 6M30 1L27 6M10 9L36 8M22 9L20 13M14 14L33 13L33 30L14 31ZM15 19L32 18M15 25L32 24",
        "M9 2L2 10M10 13L1 23M6 19L6 37M14 7L24 6M19 2L19 13M12 14L26 13M13 22L25 21M19 17L19 31M12 33L26 29M28 5L36 5M27 14L37 13M32 14L32 35L28 35",
    ]
    letters = [
        move(stroke(d, "#fff", 3.25 if i != 3 else 2.9), i * 45, 1.3 * (i % 2), 1, -2)
        for i, d in enumerate(han)
    ]
    a = [
        move(letters, 0, 0, 1.81, key="title-zh"),
        txt(0, 94, "TANHUALIN   +   LIANGDAO ST.", 20.8, "#fff", 820, "start", 2.15, True),
        txt(558, 94, "2.7 km", 21.1, "#fff", 680, "end", 0.45, True),
    ]
    return layer("title", "昙华林＋粮道街", move(a, 55, 43, key="wordmark"))


def walk(show=False):
    return layer(
        "walk",
        "步行路线 · 高德 11 段",
        [
            stroke(
                path_d(l),
                "#D7623C",
                5.6,
                f'stroke-dasharray="3.8 9" id="leg-{i:02d}" data-leg="{i}"',
            )
            for i, l in enumerate(trace)
        ],
        'style="display:' + ("inline" if show else "none") + '"',
    )
