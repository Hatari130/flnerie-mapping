"""Illustrated walking map of Tanhualin and Liangdao Street, Wuchang."""

import math
from xml.etree import ElementTree as ET

import miniatures as minis
from base import compass, disc, metro, sign, streetlines, title, walk
from city_locator import credit, load_context, render
from geo import gll, name, rawcoords
from hills import scenic
from ink import B, I, P, cat, f, g, layer, move, rect, stroke, svg_open, txt, use
from layout import HEIGHT, WIDTH, anchors, legs, pg, stops
from shapely.geometry import Point

STEM = "昙华林＋粮道街"
RADIUS = 20.8
ART = {
    1: ("desheng", 270, 888, 0.94),
    2: ("zhao", 437, 816, 1.0),
    3: ("soup", 769, 844, 1.45),
    4: ("school", 866, 683, 0.825),
    5: ("yuan", 1010, 630, 1.03),
    6: ("gym", 990, 248, 0.86),
    7: ("museum", 834, 268, 0.99),
    8: ("renji", 647, 482, 0.93),
    9: ("sweden", 468, 352, 1.01),
    10: ("church", 279, 406, 1.0),
}
TAGS = {
    0: ("司门口黄鹤楼 B口", "Simenkou · Exit B", 158, 14.5, 15.9),
    2: ("赵师傅", "Zhao’s", 96),
    4: ("武汉中学", "Wuhan High School", 114),
    6: ("翟雅阁", "Zhaiyage", 81),
    9: ("瑞典教区", "Swedish Mission", 105),
    11: ("昙华林武胜门 A口", "Wushengmen · Exit A", 165, 14.1, 15.9),
}


def markers():
    out = []
    for i, (a, (x, y)) in enumerate(zip(stops, anchors)):
        station = i in (0, 11)
        r = 17.4 if station else RADIUS
        icon = move(metro(), x, y) if station else disc(i, x, y, r, i in (1, 10))
        xydata = f'data-stop="{i}" class="pin" data-poi="{a["id"]}" data-x="{f(x)}" data-y="{f(y)}" data-lon="{gll(a["gcj"])[0]}" data-lat="{gll(a["gcj"])[1]}"'
        if i in TAGS:
            cn, en, w, *sz = TAGS[i]
            icon += sign(x, y, r, cn, en, w, "tag-" + str(i), *sz)
        out.append(g(icon, key=f"stop-{i:02d}", meta=a["zh"], attrs=xydata))
    return layer("pois", "地铁口与十个停留点", out)


def landmarks():
    parts = []
    for n, (icon, x, y, s) in ART.items():
        parts.append(
            g(
                use(icon, x, y, s),
                key=f"art-{n:02d}",
                meta=stops[n]["zh"],
                attrs=f'data-stop="{n}" class="landmark"',
            )
        )
    return layer("buildings", "沿街小像 · 非等比例", parts)


MAP_OFFSET = 36
DIRECTORY_OFFSET = 24
# Align the top of the inset with the first index disc and the last
# transport label with the last index baseline, in both route states.
INDEX_Y = 1360
INDEX_PITCH = 69
LOCATOR_X, LOCATOR_Y = 63, INDEX_Y - 19
KEY_ROW = INDEX_Y + 4 * INDEX_PITCH
EXIT_ROWS = (KEY_ROW - 112, KEY_ROW - 56)


def map_key(show=False):
    # Only symbols used in the walking map. The city locator is a separate map.
    def row(y, icon, zh, en, ident, attrs="", pos=(106, 149), size=(22.4, 17.35)):
        return g(
            [
                move(icon, pos[0], 1),
                txt(pos[1], 0, zh, size[0], I, 645, "start", 0.35),
                txt(pos[1], 22, en, size[1], I, 480, "start", 0.04, True),
            ],
            f"translate(0 {y})",
            key=ident,
            meta=zh,
            attrs=attrs,
        )

    entries = []
    for n, label, y in [(0, "Start", EXIT_ROWS[0]), (11, "Finish", EXIT_ROWS[1])]:
        a = stops[n]
        attr = f'class="exit-key" data-stop="{n}" data-poi="{a["id"]}"'
        entries.append(
            row(
                y,
                move(metro(), 0, 0, 1.13),
                a["zh"],
                label + "  ·  Metro Line 5",
                "exit-key-" + str(n),
                attr,
            )
        )

    def visible(on):
        return 'style="display:' + ("inline" if on else "none") + '"'

    rail = stroke("M-26 0H26", "#648E8C", 5.75) + stroke(
        "M-26 0H26", "#F8EFDB", 2.81, 'stroke-dasharray="8 6.25" stroke-linecap="butt"'
    )
    entries.append(
        row(KEY_ROW, rail, "京广铁路", "Beijing–Guangzhou Railway", "key-rail", visible(not show))
    )
    symbol = stroke("M-17.5 0H17.5", "#D7623C", 5.6, 'stroke-dasharray="3.8 6.6"')
    entries.append(
        g(
            [
                row(
                    KEY_ROW,
                    move(rail, 0, 0, 0.78),
                    "京广铁路",
                    "Railway",
                    "rail-compact",
                    pos=(94, 129),
                    size=(20.7, 16.8),
                ),
                row(
                    KEY_ROW,
                    symbol,
                    "步行路线",
                    "Walking route",
                    "walk-compact",
                    pos=(253, 284),
                    size=(20.7, 16.8),
                ),
            ],
            key="key-routed",
            attrs=visible(show),
        )
    )
    return g(entries, key="map-key", meta="地铁口、步行线与铁路")


def keys(show=False):
    city = load_context("wuhan")
    inset, _ = render(city, [gll(p) for leg in legs for p in rawcoords(leg)])
    context = move(inset, LOCATOR_X, LOCATOR_Y, key="locator-block")
    out = [context, map_key(show)]
    for a in stops[1:-1]:
        n = a["n"]
        x = 440 if n <= 5 else 843
        y = INDEX_Y + INDEX_PITCH * ((n - 1) % 5)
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
    out.append(move(credit(city), 881, 1719 - DIRECTORY_OFFSET, key="page-credit"))
    return layer("directory", "图例与中英索引", out)


# Placement seeds choose a stretch of road. Type is snapped to its actual direction.
LABELS = [
    (231776108, 216, 233, 16, 4),
    (105855307, 356, 246, 13.3, 2),
    (740776415, 210, 586, 15.6, 4),
    (105570368, 737, 336, 18.6, 6),
    (1411750190, 375, 411, 17, 4),
    (1228232192, 337, 464, 12, 1.4),
    (105855311, 1052, 382, 15.9, 3.4),
    (105854054, 612, 588, 16, 3.8),
    (105854054, 706, 888, 15.3, 4),
    (105854051, 422, 717, 15.3, 3.4),
    (105855306, 914, 608, 13.65, 2.25),
    (911693764, 1048, 504, 14.6, 3.2),
    (105855318, 1096, 833, 15, 3.8),
    (105854055, 121, 854, 14, 3),
    (105570369, 160, 944, 15, 4),
    (740776416, 575, 815, 18.9, 6),
    (740776416, 968, 685, 17.5, 3.5),
    (203964372, 503, 1060, 14.8, 4),
    (455186807, 688, 1043, 17, 4),
    (1314161462, 951, 929, 12.5, 2.4),
    (105571816, 121, 1166, 12.35, 1.36),
    (105854035, 366, 808, 12.8, 1.4),
]


def road_text(i, x, y, size, space):
    l = pg[i]
    dist = l.project(Point(x, y))
    x, y = l.interpolate(dist).coords[0]
    zh = name(i)
    span = len(zh) * size + (len(zh) - 1) * space + 7
    start = l.interpolate(max(0, dist - span * 0.41))
    end = l.interpolate(min(l.length, dist + span * 0.41))
    angle = math.degrees(math.atan2(end.y - start.y, end.x - start.x)) % 180
    if angle > 90:
        angle -= 180
    if abs(angle) < 53:
        part = [
            rect(-span / 2, -size * 0.47, span, size * 0.94, P),
            txt(0, size * 0.359, zh, size, I, 665, gap=space),
        ]
    else:
        angle = angle - 90 if angle > 0 else angle + 90
        part = [rect(-size * 0.47, -span / 2, size * 0.94, span, P)]
        part.extend(
            txt(0, (j - (len(zh) - 1) / 2) * (size + space) + size * 0.375, ch, size, I, 660)
            for j, ch in enumerate(zh)
        )
    return move(part, x, y, 1, angle, attrs=f'class="road-name" data-way="{i}"')


def labels():
    return layer("names", "街名", [road_text(*p) for p in LABELS])


def local_color():
    a = []
    for x, y, s in [
        (103, 439, 0.72),
        (120, 444, 1.02),
        (133, 438, 0.65),
        (547, 202, 0.78),
        (563, 207, 0.6),
        (758, 235, 0.95),
        (1121, 316, 0.9),
        (602, 295, 0.94),
        (618, 298, 0.73),
        (823, 422, 1.08),
        (836, 419, 0.73),
        (961, 535, 0.84),
        (494, 657, 0.7),
        (397, 784, 0.62),
        (340, 621, 0.64),
        (245, 677, 0.75),
        (147, 655, 1.04),
        (160, 658, 0.75),
        (546, 759, 0.68),
        (723, 480, 0.83),
        (660, 955, 0.77),
        (1017, 891, 0.85),
        (852, 855, 0.69),
        (841, 865, 0.91),
        (369, 1004, 0.97),
        (386, 1006, 0.65),
        (613, 966, 0.72),
        (627, 967, 0.92),
        (82, 1044, 0.73),
    ]:
        a.append(use("tree", x, y, s))
    for k, x, y, s, r in [
        ("iced", 370, 318, 0.79, -9),
        ("cup", 677, 264, 0.93, 6),
        ("soda", 1110, 408, 0.86, 8),
        ("iced", 789, 397, 0.84, 8),
        ("cup", 395, 504, 0.89, -12),
        ("soda", 253, 556, 0.83, -7),
        ("iced", 461, 605, 0.78, -6),
        ("noodles", 698, 588, 0.88, -3),
        ("oilcake", 368, 904, 0.95, 6),
        ("doupi", 1003, 737, 0.93, 4),
        ("iced", 593, 904, 0.77, 7),
        ("noodles", 503, 977, 0.92, -7),
        ("soda", 925, 852, 0.86, 6),
    ]:
        a.append(use(k, x, y, s, r))
    return layer(
        "motifs", "树影、饮品与早点 · 装饰插画", a, 'aria-hidden="true" pointer-events="none"'
    )


def build(show=False):
    svg = cat(
        [
            svg_open(WIDTH, HEIGHT, mm=True),
            '<title id="map-title">昙华林＋粮道街 · 武昌漫游</title>',
            '<desc id="map-description">从司门口黄鹤楼地铁站 B 口经粮道街、云架桥到昙华林武胜门站 A 口，十个街边停留点。店址以圆标为准，零散的咖啡杯和小吃图案仅作装饰。左下角是上北下南的武汉三镇区位图，橙红色圆点标出武昌长江东岸的昙华林和粮道街。高德步行与 OpenStreetMap 路网交叉核对。© OpenStreetMap contributors</desc>',
            '<defs><clipPath id="hills-clip"><rect x="60" y="980" width="1118" height="328"/></clipPath>',
            minis.symbols(),
            "</defs>",
            layer("paper", "底色", rect(0, 0, WIDTH, HEIGHT, B)),
            move(
                [
                    streetlines(),
                    walk(show),
                    labels(),
                    scenic(),
                    local_color(),
                    landmarks(),
                    markers(),
                ],
                0,
                MAP_OFFSET,
                key="map-field",
                attrs='inkscape:groupmode="layer" inkscape:label="武昌街区"',
            ),
            title(),
            compass(),
            move(keys(show), 0, DIRECTORY_OFFSET, key="map-footer"),
            "</svg>",
        ]
    )
    ET.fromstring(svg)
    return svg
