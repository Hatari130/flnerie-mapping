"""Nine hand-lettered glyphs for the Hankou plate. Each path is editable."""

from math import cos, sin

from ink import I, P, dot, layer, move, p, rect, stroke, txt

from .layout import page

NORTH, STEM, UNIT, t = page.spec["north"], page.spec["title"], page.unit, page.t

HAN = {
    "山": "M18 2Q17 13 18 32M3 11Q2 23 3 34L34 32M34 10Q33 21 34 34",
    "海": "M3 4L8 8M1 14L6 17M8 23L2 35M18 1Q15 8 11 12M16 6L35 5M10 22L38 20M16 13L32 12Q32 25 30 34Q29 38 24 36M16 13L13 31L36 29M22 15L25 18M21 24L24 27",
    "关": "M8 2L13 8M29 1Q27 5 24 8M5 12L32 11M2 21L36 20M19 12Q20 30 3 36M20 21Q26 31 36 35",
    "路": "M2 4L14 3L14 14L2 15ZM9 15L9 32M2 21L3 34M9 22L14 21M1 35L15 31M24 1Q21 9 17 12M22 6L33 5Q29 16 16 22M21 10Q27 17 37 21M20 25L34 24L34 35L20 36Z",
    "＋": "M5 20L31 18M18 6L18 32",
    "郝": "M4 7L19 6M11 1L11 14M1 15L21 14M8 15Q9 31 2 36M15 15L15 33Q15 37 11 35M4 21L1 27M18 21L21 27M25 36L24 4L36 3L30 15Q42 30 29 29",
    "梦": "M1 7L16 6M10 1L10 18M9 8L1 17M10 9L16 14M20 7L36 6M27 1L27 17M26 8L18 17M28 8L37 15M16 17Q13 23 4 27M14 21L30 20Q23 33 7 37M12 26L18 30",
    "龄": "M5 6L5 14M11 1L11 13M11 7L17 6M1 15L18 14M2 20L2 35L17 34L17 19M10 18Q10 24 5 29M10 24L14 28M28 2Q24 11 18 16M28 2Q31 10 38 15M26 15L29 18M20 22L35 21L29 31M23 28L33 36",
}


def title():
    glyphs = []
    for i, char in enumerate(STEM):
        weight = 2.76 if char in "海郝龄梦路" else 3.15
        glyphs.append(
            move(
                stroke(HAN[char], "#fff", weight),
                i * 44,
                (i % 3) * 0.78,
                1,
                (-2.2, -1.4, 0, -1.2)[i % 4],
                attrs=f'data-glyph="{char}"',
            )
        )
    content = [
        move(glyphs, 0, 0, 1.61, key="title-zh"),
        txt(0, 91, "SHANHAIGUAN RD.   +   HAOMENGLING RD.", 20.2, "#fff", 800, "start", 2.0, True),
    ]
    return layer("title", STEM, move(content, 57, 42, key="wordmark"))


BAR = 150


def compass():
    ax, ay = 1134, 98
    tick = [
        p("M0 -38L9 3L0 0L-9 3Z", "#E06641"),
        p("M0 -38L0 0L-9 3Z", "#BA563E"),
        p("M-9 3L0 0L9 3L0 32Z", P),
        p("M0 0L9 3L0 32Z", "#DAECEC"),
        dot(0, 0, 3.1, I),
    ]
    needle = [
        dot(ax, ay, 30.2, "none", 'stroke="#528F97" stroke-width="1.7"'),
        move(tick, ax, ay, 1, NORTH, key="north-needle"),
        txt(ax + 52 * sin(t), ay - 52 * cos(t) + 5.7, "N", 17.8, I, 850, latin=True),
    ]
    x, y = 797, 91
    L = BAR * UNIT
    rule = [txt(x + L / 2, y - 15, "1 : 4 000", 17.6, I, 680, gap=1.52, latin=True)]
    for i in range(3):
        rule.append(rect(x + i * L / 3, y, L / 3, 6.6, I if i % 2 == 0 else P))
    rule.append(rect(x, y, L, 6.6, "none", ex=f'stroke="{I}" stroke-width="1" id="scale-150"'))
    for i, z in enumerate(("0", "50", "100", "150 m")):
        rule.append(txt(x + i * L / 3, y + 27, z, 15.2, I, 660, gap=0.16, latin=True))
    return layer("orientation", "真北与比例尺", needle + rule)
