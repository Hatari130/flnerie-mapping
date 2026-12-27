"""Hand-placed Hankou elevations with geographic markers and a bilingual index."""

from html import escape
from xml.etree import ElementTree as ET

from art import ICONS
from ink import (
    B,
    I,
    M,
    P,
    T,
    W,
    cat,
    dot,
    f,
    g,
    imported,
    layer,
    move,
    p,
    rect,
    svg_open,
    txt,
    use,
)
from plate import HEIGHT, WIDTH, gll

from .base import labels, line1, park, streetlines
from .layout import anchors, page, stops
from .lettering import compass, title


def symbols():
    # Instantiate each verified shop sign here. Other maps see blank reusable storefronts.
    groups = []
    for key, source in page.spec["symbols"].items():
        markup = ET.tostring(ICONS[source], encoding="unicode")
        markup = markup.replace(f'id="{source}"', f'id="{key}"')
        groups.append(markup.replace("{{sign}}", escape(page.spec["signs"].get(key, ""))))
    return "<defs>" + imported() + cat(groups) + "</defs>"


ART = {
    1: ("school", 283, 602, 0.99),
    2: ("shop", 353, 897, 0.99),
    3: ("li", 381, 1039, 0.99),
    4: ("bao", 554, 1043, 0.94),
    5: ("corner", 925, 1128, 1.085),
    6: ("consulate", 989, 935, 1.02),
    7: ("florist", 750, 708, 1.09),
    8: ("coffee", 471, 726, 0.89),
    9: ("office", 428, 538, 0.86),
    10: ("headquarters", 723, 463, 1.065),
    11: ("quay", 657, 282, 0.94),
}
TAGS = {
    4: ("毛氏汽水包", "Mao’s Buns", 112),
    5: ("胜利街口", "Shengli St", 99),
    6: ("旧领事馆", "Old Consulate", 101),
    7: ("生活美学社", "Thanks Nature", 112),
    9: ("八办旧址", "8th Route Army", 100),
    11: ("武汉新天地", "Wuhan Xintiandi", 123),
}


def sign(x, y, r, cn, en, w, key, esz=14.55, fs=16.4):
    pos = f"translate({f(x)} {f(y + r + WIDTH / 210)})"
    return g(
        [
            rect(-w / 2, 0, w, 23.5, I),
            txt(0, 17.65, cn, fs, P, 640, gap=1.7),
            txt(0, 43, en, esz, I, 670, latin=True),
        ],
        pos,
        key,
        cn,
        'class="caption"',
    )


def metro():
    return dot(0, 0, 18.8, P) + dot(0, 0, 15.4, M) + txt(0, 7, "M", 20, P, 815, latin=True)


def district():
    # A street-front arch marks a shopping district entrance.
    return g(
        [
            dot(0, 0, 18.8, P),
            dot(0, 0, 15.7, "#CB6139"),
            p("M-10 8V-4L0-10L10-4V8H4V3A4 4 0 0 0-4 3V8Z", W),
            rect(-1.5, -6, 3, 3, "#CB6139", 0.4),
        ]
    )


def disc(n, x, y, r=20.8, ring=False):
    return (
        (dot(x, y, r + 2.6, P) if ring else "")
        + dot(x, y, r, T)
        + txt(x, y + r * 0.373, n, r * (1.28 if n < 10 else 1.07), P, 740, latin=True)
    )


def markers():
    parts = []
    for n, (a, (x, y)) in enumerate(zip(stops, anchors)):
        r = 18.8 if n in (0, 11) else 20.8
        sym = (
            move(metro(), x, y)
            if n == 0
            else move(district(), x, y)
            if n == 11
            else disc(n, x, y, r, n in (1, 10))
        )
        loc = gll(a["gcj"])
        attrs = f'data-stop="{n}" class="pin" data-poi="{a["id"]}" data-x="{f(x)}" data-y="{f(y)}" data-lon="{loc[0]}" data-lat="{loc[1]}"'
        if n in TAGS:
            sym += sign(x, y, r, *TAGS[n], "tag-" + str(n))
        parts.append(g(sym, key=f"stop-{n:02d}", meta=a["zh"], attrs=attrs))
    return layer("pois", "站口、十个编号与街区入口", parts)


def landmarks():
    return layer(
        "buildings",
        "沿街小像 · 插画示意",
        [
            g(
                use(key, x, y, sz),
                key=f"art-{n:02d}",
                meta=stops[n]["zh"],
                attrs=f'data-stop="{n}" class="landmark"',
            )
            for n, (key, x, y, sz) in ART.items()
        ],
    )


def spot_details():
    a = []
    trees = [
        (150, 270, 0.81),
        (165, 273, 0.6),
        (234, 431, 1.06),
        (255, 437, 0.79),
        (450, 346, 0.9),
        (466, 351, 0.67),
        (540, 306, 0.87),
        (851, 351, 0.87),
        (871, 353, 0.65),
        (945, 449, 1.05),
        (216, 720, 1.02),
        (232, 723, 0.71),
        (292, 792, 0.93),
        (310, 797, 0.78),
        (161, 1192, 0.74),
        (558, 466, 0.82),
        (575, 472, 0.62),
        (560, 827, 0.58),
        (796, 526, 0.98),
        (814, 530, 0.68),
        (904, 630, 1.28),
        (924, 632, 0.96),
        (943, 637, 0.7),
        (960, 711, 0.98),
        (267, 994, 0.9),
        (275, 1249, 1.02),
        (292, 1256, 0.75),
        (388, 1165, 0.67),
        (708, 916, 0.7),
        (721, 918, 0.54),
        (885, 916, 0.93),
        (698, 1104, 0.73),
        (639, 1284, 1.08),
        (659, 1289, 0.79),
        (1024, 1141, 1.04),
        (1041, 1144, 0.73),
        (1071, 1248, 1.15),
        (1089, 1256, 0.76),
    ]
    for x, y, s in trees:
        a.append(use("tree", x, y, s))
    others = [
        ("cup", 227, 356, 0.87, -10),
        ("books", 384, 265, 0.88, -9),
        ("iced", 532, 250, 0.75, 6),
        ("soda", 912, 388, 0.76, 9),
        ("lantern", 850, 436, 0.77, 4),
        ("bike", 300, 735, 0.95, -4),
        ("books", 219, 836, 0.81, -6),
        ("cup", 500, 838, 0.87, -8),
        ("bouquet", 708, 763, 0.77, 10),
        ("bike", 880, 562, 1.12, -5),
        ("iced", 826, 586, 0.79, -9),
        ("soda", 989, 697, 0.76, 7),
        ("noodles", 434, 1240, 1.03, -7),
        ("dumplings", 327, 1197, 0.77, -8),
        ("dumplings", 695, 1020, 0.6, 8),
        ("cup", 846, 903, 0.81, -7),
        ("soda", 735, 1217, 0.79, 7),
        ("tabby", 947, 1253, 1.38, 0),
        ("doupi", 1029, 1244, 0.87, 8),
        ("iced", 877, 1195, 0.69, -7),
        ("cup", 575, 1267, 0.92, 7),
    ]
    for k, x, y, s, rot in others:
        a.append(use(k, x, y, s, rot))
    return layer(
        "motifs", "街树、过早猫、书和花 · 点缀", a, 'aria-hidden="true" pointer-events="none"'
    )


def keys():
    return page.directory(
        disc,
        [(0, move(metro(), 0, 0, 1.07)), (11, move(district(), 0, 0, 1.07))],
        ("地铁 1 号线", "Metro Line 1", "#5F9397", "#E7F5EA"),
    )


def build():
    svg = cat(
        [
            svg_open(WIDTH, HEIGHT, mm=True),
            '<title id="map-title">山海关路＋郝梦龄路 · 汉口漫游</title>',
            '<desc id="map-description">汉口山海关路与郝梦龄路。十处编号对应双语索引，另标黄浦路地铁站 A 口和武汉新天地街口。圆心定位，街景小像仅作示意。左下武汉区位图独立朝北。© OpenStreetMap contributors</desc>',
            symbols(),
            layer("paper", "纸底", rect(0, 0, WIDTH, HEIGHT, B)),
            layer(
                "map-field",
                "汉口街区",
                [
                    park(),
                    streetlines(),
                    line1(),
                    labels(),
                    spot_details(),
                    landmarks(),
                    markers(),
                ],
            ),
            title(),
            compass(),
            keys(),
            "</svg>",
        ]
    )
    ET.fromstring(svg)
    return svg
