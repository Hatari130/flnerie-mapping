"""Context vignette. Green is drawn as scenery, not a legal or administrative boundary."""

import math

from ink import C, W, dot, g, layer, move, p, path_d, rect, stroke, txt, use
from .layout import pg
from shapely.geometry import Point, box
from shapely.ops import linemerge


def train():
    # Stylised passenger locomotive and three coaches. Local rotation follows the actual rail.
    a = []
    for i in range(4):
        x = 788 + i * 71
        l = rail
        t = l.project(Point(x, 1075 - (x - 790) * 0.21))
        pos = l.interpolate(t)
        u, v = l.interpolate(t - 32), l.interpolate(t + 32)
        ang = math.degrees(math.atan2(v.y - u.y, v.x - u.x))
        items = [rect(-36, -11, 73, 2.5, "#3B5A5B", 1), rect(-27, -7, 54, 3, "#40555A", 1)]
        for xw in (-25, -18, 18, 25):
            items += [dot(xw, -3.3, 3.6, "#304B50"), dot(xw, -3.3, 1.5, "#A6BCAC")]
        if i < 3:
            items += [
                rect(-34, -25, 68, 19, "#215E58", 2.5),
                rect(-33.8, -15, 67.6, 2, "#FFD56B"),
                rect(-33.8, -10, 67.6, 1, "#F5BD5C"),
                rect(-33, -28, 66, 4.7, "#E8DAC1", 2),
                rect(-30, -29, 60, 1.8, "#517272", 0.8),
            ]
            for j in range(7):
                items.append(
                    rect(-24.5 + j * 7.1, -21.5, 4.8, 5.4, "#FFF0C8" if j % 3 else "#B6DACE", 0.6)
                )
            for j in (-31, 27):
                items += [
                    rect(j, -22.5, 4, -7 + 22.5, "#478675", 0.3),
                    rect(j + 0.6, -21, 2.7, 4, W, 0.35),
                ]
        else:
            items += [
                p("M-34 -6V-25Q-34 -29 -30 -29H21Q27 -29 29 -23L34 -13V-6Z", "#225D5A"),
                rect(-34, -30, 57, 4.6, "#426667", 2),
                rect(-30, -22.5, 8, 6, C, 1),
                rect(14, -23.6, 8, 6, W, 1),
                p("M25 -24H28L32 -17H25Z", "#AAD6D4"),
                p("M-34 -14H23L33 -11V-8L24 -11H-34Z", "#F5B941"),
                rect(14, -10.5, 19, 4.5, "#DA5D35"),
                dot(31, -14, 1.8, W),
                rect(-17, -22, 27, 6, "#294C4B", 1),
                rect(-17, -32, 29, 3, "#6E7369"),
                stroke("M-9 -33L-17 -38L-4 -42L6 -42", "#516966", 1.5),
            ]
            for j in range(5):
                items.append(rect(-15 + 4.9 * j, -21, 2.2, 4, "#699286", 0.4))
        a.append(move(items, pos.x, pos.y, 1, ang))
    return g(a, key="train", meta="京广线列车")


rail_ids = [230473757, 1215198153, 859784455]
rail = linemerge([pg[i] for i in rail_ids]).intersection(box(130, 945, 1178, 1289))
if rail.coords[0][0] > rail.coords[-1][0]:
    rail = rail.reverse()


def scenic():
    a = [
        p(
            "M155 1295Q240 1272 292 1265Q345 1249 417 1223Q457 1207 487 1206C555 1196 623 1136 686 1127Q744 1113 803 1096C865 1077 920 1082 980 1058Q1058 1035 1123 1031Q1161 1025 1200 1012L1200 1252C1041 1256 928 1287 768 1275Q626 1271 539 1288Q386 1304 155 1295Z",
            "#92CBB6",
        ),
        p(
            "M396 1295C478 1285 532 1248 626 1243C734 1237 752 1201 876 1196C986 1191 1082 1114 1200 1125V1256C1041 1260 928 1289 768 1279Q626 1275 539 1291Q448 1298 396 1295Z",
            "#84BFAE",
        ),
        p(
            "M799 1170C885 1163 921 1137 987 1136M480 1258Q546 1232 591 1232M936 1233Q1003 1226 1056 1203M1076 1196Q1119 1186 1171 1188",
            "none",
            'stroke="#AFD6BE" stroke-width="2.2"',
        ),
        stroke(
            "M688 1217L735 1206M784 1252L822 1252M1126 1152L1174 1148M1026 1104L1055 1097",
            "#BBDFC6",
            2.3,
        ),
    ]
    a = [
        g(a, attrs='clip-path="url(#hills-clip)"'),
        stroke(path_d(rail), "#648E8C", 4.6, 'data-osm="230473757 1215198153 859784455"'),
        stroke(path_d(rail), "#F8EFDB", 2.25, 'stroke-dasharray="6.4 5" stroke-linecap="butt"'),
        train(),
    ]
    for x, y, s in [
        (292, 1287, 0.87),
        (313, 1282, 0.68),
        (426, 1263, 0.85),
        (448, 1258, 1.04),
        (467, 1256, 0.63),
        (497, 1230, 0.64),
        (593, 1218, 0.76),
        (614, 1214, 1.0),
        (632, 1207, 0.62),
        (727, 1156, 0.76),
        (743, 1152, 1.0),
        (758, 1147, 0.61),
        (850, 1113, 0.85),
        (871, 1109, 1.1),
        (884, 1106, 0.68),
        (1010, 1149, 0.91),
        (1029, 1145, 0.65),
        (1131, 1075, 0.75),
        (1148, 1070, 1.12),
        (1163, 1066, 0.72),
        (1087, 1237, 0.8),
        (1102, 1232, 1.1),
        (1120, 1228, 0.76),
        (795, 1265, 0.6),
        (811, 1262, 0.88),
    ]:
        a.append(use("tree", x, y, s))
    x, y = pg[81641900].centroid.coords[0]
    a += [
        use("tower", x, y, 0.86, attrs='id="yellow-crane-tower"'),
        move(
            [
                txt(0, 0, "蛇山", 25, "#3D7569", 575, gap=9.8),
                txt(0, 22, "SHE SHAN", 13.4, "#447F72", 640, gap=2.6, latin=True),
            ],
            878,
            1209,
            1,
            -7,
        ),
        move([txt(0, 0, "京广铁路", 14, "#496E6D", 635, gap=3.2)], 594, 1168, 1, -22),
    ]
    for x, y, s, a1 in [
        (688, 1180, 1, 3),
        (713, 1165, 0.6, 5),
        (1068, 1108, 1, -8),
        (1095, 1091, 0.72, 6),
        (548, 1255, 0.68, 8),
        (521, 1244, 0.51, -5),
    ]:
        a.append(use("bird", x, y, s, a1))
    return layer("sheshan", "蛇山、黄鹤楼与京广铁路 · 山色示意", a)
