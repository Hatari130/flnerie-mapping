"""Selected street centrelines and elevated Line 1. Distinct artwork never shifts a street pin."""

import math

from ink import (
    YN,
    I,
    P,
    dot,
    layer,
    line,
    move,
    p,
    path_d,
    rect,
    stroke,
    txt,
    use,
)
from shapely.geometry import LineString, Point

from .layout import page, pg

frame, name = page.frame, page.name

# Where traffic lanes split keep one continuous OSM centreline and draw it wide.
WIDTHS = {
    "中山大道": 28.5,
    "山海关路": 31,
    "郝梦龄路": 30,
    "胜利街": 23.5,
    "长春街": 18,
    "大连路": 19,
    "沈阳街": 16.8,
    "旅顺路": 14.5,
    "张自忠路": 25,
    "新兴街": 17,
    "京汉大道": 24,
    "芦沟桥路": 30,
    "沿江大道": 29,
    "陈怀民路": 18,
}
INCLUDE = [
    177782887,
    1589768388,
    1590590380,
    456043523,
    177795028,
    177796799,
    177796832,
    177804348,
    177804345,
    177804346,
    177804347,
    177804349,
    177794593,
    852058777,
    1590590381,
    51404406,
    178329437,
    177632991,
    177802771,
    1589768374,
    178329436,
    1586244422,
    178335368,
    1570890682,
    1587002834,
    177802767,
]


def road_line(i):
    l = pg[i]
    if i in {177794593, 51404406}:
        l = LineString(list(l.coords)[:-1])
    return l.intersection(frame)


def streetlines():
    parts = []
    for i in INCLUDE:
        a = road_line(i)
        if a.is_empty:
            continue
        w = WIDTHS[name(i)]
        parts.append(stroke(path_d(a), P, w, f'id="way-{i}" data-way="{i}" stroke-linecap="butt"'))
        for end in (a.coords[0], a.coords[-1]):
            if Point(end).distance(frame.boundary) > 1:
                parts.append(dot(*end, w / 2, P))
    # Keep both OSM carriageways at the station.
    for osmid in [852060180, 1589768387, 1571456654]:
        parts.append(
            stroke(path_d(road_line(osmid)), P, 19.6, f'id="way-{osmid}" data-way="{osmid}"')
        )
    return layer("street-network", "街道 · OpenStreetMap", parts)


# x/y merely choose the part of the actual line to typeset.
LABELS = [
    (177794593, 938, 1003, 20.5, 7.0),
    (177804346, 480, 767, 19.25, 5.25),
    (1590590380, 398, 725, 17.1, 4.6),
    (456043523, 514, 1259, 15.2, 3.3),
    (177795028, 290, 1102, 13.4, 3.2),
    (177796799, 724, 1154, 14.9, 3.7),
    (177796832, 605, 918, 13.3, 2.2),
    (177804348, 499, 470, 14.5, 2.6),
    (177804345, 569, 556, 13.2, 2.25),
    (177804347, 590, 656, 12.2, 1.7),
    (177804349, 695, 955, 13.9, 3.2),
    (852058777, 831, 1212, 16.2, 4.4),
    (1590590381, 609, 455, 16, 4.2),
    (51404406, 893, 808, 17.8, 5),
    (178329437, 1041, 565, 17.6, 5.2),
    (1589768374, 414, 420, 16.8, 3.9),
    (178335368, 876, 282, 16.5, 4.5),
    (177782887, 305, 294, 15.4, 3.2),
    (1570890682, 138, 771, 15.3, 3.3),
]


def road_label(i, x, y, size, space):
    l = pg[i]
    dist = l.project(Point(x, y))
    x, y = l.interpolate(dist).coords[0]
    title = "沈阳路" if i == 177804349 else name(i)
    span = len(title) * size + (len(title) - 1) * space + 5
    start = l.interpolate(max(0, dist - span * 0.44))
    end = l.interpolate(min(l.length, dist + span * 0.44))
    angle = math.degrees(math.atan2(end.y - start.y, end.x - start.x)) % 180
    if angle > 90:
        angle -= 180
    if abs(angle) < 50:
        part = [
            rect(-span / 2, -size * 0.528, span, size * 1.105, P),
            txt(0, size * 0.365, title, size, I, 690, gap=space),
        ]
    else:
        angle = angle - 90 if angle > 0 else angle + 90
        part = [rect(-size * 0.53, -span / 2, size * 1.05, span, P)]
        part.extend(
            txt(0, (j - (len(title) - 1) / 2) * (size + space) + size * 0.36, ch, size, I, 680)
            for j, ch in enumerate(title)
        )
    return move(part, x, y, 1, angle, attrs=f'class="road-name" data-way="{i}"')


def labels():
    return layer("names", "街名", [road_label(*a) for a in LABELS])


def park():
    area = pg[1525361095].intersection(frame)
    parts = [p(path_d(area), "#90C9B4", 'data-way="1525361095"')]
    # A narrower neighbourhood frame cuts the riverside park before the actual waterline.
    roadline = pg[1056630005].intersection(frame)
    parts.append(stroke(path_d(roadline), "#C4DEBF", 7.8, 'stroke-linecap="butt"'))
    parts += [
        move(
            [txt(0, i * 29, c, 20, "#4A867A", 675) for i, c in enumerate("汉口江滩")],
            1111,
            424,
            1,
            -10.8,
        )
    ]
    for x, y, k in [
        (1066, 329, 0.82),
        (1085, 333, 0.62),
        (1135, 293, 0.92),
        (1155, 280, 0.67),
        (1060, 253, 0.62),
        (1149, 405, 0.57),
        (1118, 618, 0.6),
        (1136, 632, 0.93),
        (1156, 625, 0.72),
        (1144, 811, 0.64),
    ]:
        parts.append(use("tree", x, y, k))
    parts.extend(
        [use("bird", 1129, 373, 0.76), use("bird", 1150, 357, 0.51), use("bird", 1132, 698, 0.63)]
    )
    return layer("riverpark", "汉口江滩二期 · 沿江绿地", parts)


def train_car(i):
    dark = "#246579"
    blue = "#2189AB"
    a = [
        rect(-32, -8.5, 64, 18, "#659A9F", 4),
        rect(-32, -10, 64, 17.8, dark, 4),
        rect(-31, -9.4, 62, 15.7, "#FBF6D7", 3.4),
        rect(-31, -8, 62, 5.1, "#CDD9C5", 2),
        rect(-31, 2.4, 62, 3.1, blue),
        rect(-29, -5.2, 58, 6.6, "#49717B", 1.9),
    ]
    for x in [-20, -4, 12, 23]:
        a.extend(
            [rect(x, -4.8, 5.4, 7.6, "#B7DFDB", 0.9), line(x + 2.7, -4.8, x + 2.7, 2.8, dark, 0.68)]
        )
    for x in [-13, 3, 22]:
        a.append(rect(x, -9, 6, 2.2, "#96B9B5", 0.9))
    a.extend([line(-28, 6.7, 28, 6.7, dark, 1.4), dot(-22, 7.8, 1.7, I), dot(21, 7.8, 1.7, I)])
    if i in [0, 2]:
        a.append(p("M-31 -6L-26 -5L-26 1L-31 1Z" if i == 0 else "M31 -6L27 -5L27 1L31 1Z", I))
        a.append(dot(-30 if i == 0 else 30, 3.7, 1.45, YN))
    return a


def line1():
    l = pg[229772478].intersection(frame)
    d = path_d(l)
    a = [
        stroke(d, "#5F9397", 6.2, 'stroke-linecap="butt" data-way="229772478"'),
        stroke(d, "#E7F5EA", 2.8, 'stroke-linecap="butt" stroke-dasharray="8.4 6.4"'),
    ]
    for i in range(3):
        n = l.project(Point(174, 967)) + (i - 1) * 66
        x, y = l.interpolate(n).coords[0]
        a0, b0 = l.interpolate(n - 24).coords[0]
        a1, b1 = l.interpolate(n + 24).coords[0]
        angle = math.degrees(math.atan2(b1 - b0, a1 - a0)) % 180
        if angle > 90:
            angle -= 180
        a.append(move(train_car(i), x, y, 1, angle))
    return layer("metro-track", "高架地铁一号线", a)
