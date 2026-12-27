"""Original, editable street elevations and breakfast illustrations for this sheet.
Symbols use a baseline at y=0, independent of the surveyed map anchors."""

from ink import (
    DG,
    DK,
    FG,
    GR,
    MG,
    RS,
    SUN,
    YN,
    C,
    D,
    G,
    P,
    R,
    W,
    cat,
    dot,
    ell,
    f,
    g,
    imported,
    line,
    move,
    p,
    rect,
    shadow,
    stroke,
    txt,
    use,
)


def window(x, y, w=7, h=11, glass=DG, frame=W, cross=False):
    s = rect(x - w / 2 - 1, y - 1, w + 2, h + 2, frame, 0.4) + rect(x - w / 2, y, w, h, glass, 0.3)
    if cross:
        s += line(x, y, x, y + h, frame, 1) + line(
            x - w / 2, y + h * 0.36, x + w / 2, y + h * 0.36, frame, 1
        )
    return s


def arch(x, y, w, h, c):
    return move(p(f"M0 {f(h)}V{f(w / 2)}a{f(w / 2)} {f(w / 2)} 0 0 1 {w} 0V{h}Z", c), x - w / 2, y)


def steps(x, w, y, n=3, clr=C, edge=W):
    a = []
    for i in range(n):
        u = w + i * 4
        a += [rect(x - u / 2, y + 3 * i, u, 3.1, clr), rect(x - u / 2, y + 3 * i, u, 1.15, edge)]
    return cat(a)


def shrubs(x, y, s=1):
    return move(
        [
            ell(0, 0, 12, 1.6, "#739E8E"),
            dot(-6, -4, 4, G),
            dot(-2, -6, 6, MG),
            dot(5, -4, 5, FG),
            dot(9, -3, 3, G),
            dot(-3, -6, 1.2, W),
        ],
        x,
        y,
        s,
    )


def pot(x, y, s=1):
    return move(
        [
            p("M-4 -6L-3 0H3L5 -6Z", R),
            rect(-5, -7, 10, 2, SUN),
            dot(-2, -9, 3, MG),
            dot(2, -10, 3.6, G),
            dot(-2, -12, 2, FG),
        ],
        x,
        y,
        s,
    )


def awning(x, y, w, c="#D5573B", count=9):
    u = w / count
    return move(
        [p(f"M3 0H{w - 3}L{w} 10H0Z", C)]
        + [
            p(
                f"M{3 + i * (w - 6) / count:.2f} 0H{3 + (i + 1) * (w - 6) / count:.2f}L{(i + 1) * u:.2f} 9H{i * u:.2f}Z",
                W if i % 2 else c,
            )
            + rect(i * u, 8, u + 0.1, 4, "#EBD6AB" if i % 2 else c, 1.85)
            for i in range(count)
        ],
        x - w / 2,
        y,
    )


def brick(x, y, c):
    return move([rect(0, 0, 6, 1.9, c), rect(3, 3, 6, 1.9, c)], x, y)


def desheng():
    a = [
        shadow(56),
        p("M-48 -12L-5 -28L45 -15L51 0H-50Z", "#E3BF92"),
        p("M-7 -25L9 -26L29 -1H-27Z", "#F6E0AC"),
        p("M0 -33L15 -39L24 -31V-17H0Z", "#C58B62"),
        p("M-22 -28L-10 -38L4 -30V-17H-22Z", "#ECC28B"),
        p("M-25 -28L-10 -40L6 -31L5 -28L-10 -36L-21 -26Z", GR),
        rect(-10, -24, 6, 7, DK),
        rect(4, -28, 4, 6, DK),
        rect(-6, -31, 5, 4, W),
        p("M-46 -49L-16 -39L-16 -12L-46 -1Z", "#B75B3F"),
        p("M-53 -41L-37 -56L-15 -43L-15 -38L-38 -50L-51 -37Z", DG),
        p("M-49 -41L-37 -51L-29 -45L-29 -7L-49 -1Z", "#F0C783"),
        p("M-44 -22L-35 -24V-5L-44 -3Z", DK),
        window(-40, -38, 6, 7, GR, W),
        p("M-52 -26L-29 -28L-23 -23L-52 -20Z", R),
        p("M15 -40L42 -56L50 -40L50 -1L15 -12Z", "#D58B61"),
        p("M15 -42L29 -52V-7L15 -12Z", "#F1CF99"),
        p("M11 -40L27 -58H47L55 -39L48 -40L42 -53H30L16 -38Z", GR),
        rect(31, -46, 16, 4, "#C56F46"),
        window(38, -38, 8, 10, DK, "#F1BC7C", True),
        rect(34, -16, 10, 14, DK),
        rect(16, -31, 6, 16, RS),
        rect(18, -28, 2, 9, C),
        p("M26 -25H51L54 -18H24Z", FG),
        rect(25, -18, 28, 3, G),
        stroke("M-39 -56Q-2 -32 37 -53", "#5A5B4D", 1.3),
        line(8, -44, 8, -37, DK, 1),
        ell(8, -34, 3.4, 4, "#D95635"),
        rect(6, -39, 4, 1.6, YN),
        rect(7, -30, 2, 4, YN),
        line(-23, -48, -23, -59, DK, 1.7),
        line(-26, -57, -20, -57, DK, 1.6),
        rect(-25, -33, 7, 12, YN),
        rect(-23, -31, 3, 8, R),
        pot(-22, -7, 0.76),
        pot(26, -3, 0.9),
    ]
    return cat(a)


def zhao():
    a = [
        shadow(55),
        rect(-43, -52, 88, 51, "#D2864D"),
        rect(-47, -53, 94, 5, D),
        rect(-46, -59, 92, 6, C),
        rect(-42, -60, 84, 3, DK),
        rect(-47, -51, 94, 20, "#673C2A"),
        rect(-44, -49, 88, 16, "#8F4025"),
        txt(0, -36, "赵师傅", 14, "#FFD471", 850, gap=3),
        rect(-38, -28, 76, 27, DK),
        rect(-34, -15, 68, 14, C),
        rect(-38, -15, 76, 3, "#F9D888"),
        rect(-28, -10, 55, 8, "#E9A047"),
        rect(19, -27, 3, 12, "#E8AE60"),
        awning(0, -32, 94, YN, 11),
        rect(-47, -29, 94, 3, "#E9AA50"),
        rect(-14, -19, 14, 5, GR, 1),
        ell(-7, -19, 7, 1.8, DG),
        rect(-33, -20, 15, 5, "#BB6A32", 1),
        ell(-25, -20, 8, 2.4, "#F39533"),
        ell(-28, -21, 4, 1.7, "#FFDB78"),
        rect(8, -22, 8, 7, W, 1.4),
        rect(24, -21, 7, 6, R, 1),
        line(-42, -3, 41, -3, RS, 3),
        p("M-26 -63Q-31 -67 -26 -72Q-25 -67 -23 -65Z", W),
        stroke("M-18 -64Q-21 -68 -18 -71T-18 -77", P, 2.2),
        pot(47, 1),
    ]
    return cat(a)


def dumpling(x, y, k, a):
    return move(
        [
            p("M-8 0Q-4 -9 3 -6Q7 -5 8 1Q0 6 -8 0Z", "#F1C980"),
            p("M-8 0Q-4 -10 3 -7Q7 -5 8 0Q4 -3 0 -2Q-4 -2 -8 0Z", "#FFFAE2"),
            stroke("M-5 -4L-4 -2M-2 -6L-1 -4M1 -6L2 -4M4 -5L5 -3", "#E6BF79", 0.8),
        ],
        x,
        y,
        k,
        a,
    )


def soup():
    a = [
        ell(1, 16, 19, 3, "#81B9BC"),
        rect(-11, 12, 22, 5, FG, 2.2),
        p("M-25 -5Q-24 16 0 16Q24 16 25 -5Z", FG),
        p("M-23 1Q-7 9 23 1L20 6Q1 12 -20 6Z", "#EFC87B"),
        ell(0, -5, 25.4, 9.6, "#FFFAEE"),
        ell(0, -5, 21, 7.5, "#EEAD57"),
        dumpling(-10, -6, 0.94, -16),
        dumpling(6, -7, 1, 9),
        dumpling(1, -2, 0.82, -6),
    ]
    for x, y in [(-5, -7), (7, -2), (13, -5), (-14, -3), (-9, -12), (0, -10)]:
        a.append(move(rect(-1, -0.8, 3.3, 1.75, G, 0.4), x, y, 1, 25))
    a += [
        stroke("M-11 -17Q-15 -20 -11 -24T-11 -29M-3 -17Q-6 -20 -3 -24", "#F9FCED", 1.5),
        line(9, -15, 25, -31, "#7A412F", 1.7),
        line(8, -14, 29, -28, "#905238", 1.7),
        dumpling(8, -15, 0.96, -21),
    ]
    return cat(a)


def oilcake():
    a = [
        ell(0, 13, 23, 3, "#81B9BC"),
        ell(0, 8, 25, 7, "#F5E6C7"),
        ell(0, 6, 25, 7, W),
        ell(0, 6, 20, 4, "#E5B373"),
        p("M-20 1Q-19 -14 1 -15Q21 -14 20 0L18 6Q-1 13 -18 6Z", "#D88B34"),
        ell(0, -1, 20, 10, "#F7B642"),
        p("M-15 0Q-8 -9 9 -7L16 0Q3 7 -15 0Z", "#A95829"),
    ]
    for x, y in [(-9, -4), (0, -7), (10, -4)]:
        a += [
            move(
                p("M-4 3Q-7 0 -3 -5L-5 -9L-1 -8L1 -11L4 -8L6 -9L4 -5Q8 3 4 4Z", "#FFF0B6")
                + p("M-3 -5L2 -7L4 -4L3 -1L-1 0Z", "#B45E30")
                + dot(0, -3, 1.2, SUN)
                + dot(2, -5, 0.9, G),
                x,
                y,
                0.93,
                -5 * x / 4,
            )
        ]
    a += [
        p("M-19 0Q1 6 19 0Q14 9 -1 9Q-15 8 -19 0Z", YN),
        stroke("M-15 2L-12 5M-8 4L-6 6M3 5L6 6M12 4L14 3", "#D1832D", 1.5),
    ]
    return cat(a)


def school():
    a = [
        shadow(58),
        rect(-35, -42, 72, 37, "#B75B43"),
        p("M-40 -43L-30 -51H29L41 -43V-40H-40Z", RS),
        rect(-37, -41, 75, 3, C),
        rect(-39, -24, 78, 2, C),
        rect(-10, -50, 20, 37, "#D0835D"),
        p("M-14 -49L0 -55L15 -49V-46H-14Z", W),
        line(0, -52, 0, -65, GR, 1.5),
        p("M1 -65Q9 -68 18 -64V-56Q9 -60 1 -57Z", "#D54F36"),
    ]
    for x in (-29, -19, 19, 29):
        for y in (-35, -20):
            a.append(window(x, y, 5, 8, DG, C))
    a.extend(
        [
            rect(-4, -42, 8, 11, "#774334"),
            rect(-7, -28, 14, 20, DK),
            rect(-9, -30, 18, 3, W),
            use("tree", -40, -5, 1.1),
            use("tree", 42, -8, 0.96),
            rect(-45, -8, 89, 7, "#A66A49"),
            rect(-32, -17, 58, 16, "#46534E", 1),
            p("M-32 -17L-28 -20H29L26 -17Z", "#A9A386"),
            txt(-3, -5, "武汉中学", 10.5, "#F5DC9A", 720, gap=0.8),
            shrubs(-37, 0, 0.85),
            shrubs(34, 0.3, 1.05),
        ]
    )
    return cat(a)


def yuan():
    a = [
        shadow(46),
        rect(-36, -46, 72, 45, "#DBA56B"),
        rect(-40, -48, 80, 5, DK),
        rect(-31, -28, 62, 24, DK),
        window(22, -25, 10, 13, "#9EC0AE", C, True),
        rect(-40, -45, 80, 17, "#B53E28"),
        rect(-40, -44, 80, 1.8, "#FFBC65"),
        txt(0, -32, "元氏豆皮", 11.7, W, 780, gap=1.2),
        p("M-38 -28H38L43 -20H-43Z", "#E46D41"),
        rect(-43, -20, 86, 3, "#A03B2C"),
        rect(-35, -9, 69, 8, R),
        rect(-36, -11, 73, 3, C),
        rect(-28, -8, 55, 3, "#FFBD52"),
        ell(-8, -11, 19, 3, "#353F3E"),
        ell(-7, -12, 15, 2.5, YN),
        line(-23, -13, -28, -19, W, 1.4),
        pot(38, 0, 0.85),
    ]
    return cat(a)


def gym():
    """Zhaiyage: red brick, two square chimneys, broad roof and a projecting entrance bay."""
    a = [shadow(83, 5.6)]
    for x in (-49, 49):
        a += [
            rect(x - 5, -111, 10, 40, "#BD5B3F"),
            rect(x - 5, -108, 3, 35, "#DF8258"),
            rect(x - 6.5, -113, 13, 4, "#82422D"),
            rect(x - 6, -109, 12, 2, "#F6CF96"),
            rect(x - 6, -101, 12, 2, "#F0B97D"),
        ]
    a += [
        rect(-70, -70, 140, 66, "#C05A3D"),
        rect(-68, -66, 136, 5, "#843D31"),
        p("M-82 -72Q-67 -70 -54 -83L-36 -100H36L55 -83Q68 -70 82 -72L74 -64H-74Z", "#3A5762"),
        p("M-75 -73Q-64 -73 -51 -85L-34 -98H34L51 -85Q66 -73 75 -73Q26 -76 -75 -73Z", "#5B7478"),
        stroke("M-42 -103Q-39 -98 -31 -98H30Q38 -98 42 -103", "#435966", 4),
        line(-35, -96, 35, -96, "#AFB49A", 2.1),
        stroke("M-82 -73Q0 -69 82 -73", "#E9B96B", 2.7),
        rect(-73, -66, 146, 3.3, "#F4BE79"),
        rect(-68, -35, 136, 4, C),
        rect(-73, -7, 146, 6, "#9B633F"),
    ]
    for x in range(-32, 33, 8):
        a.append(line(x, -94, x * 1.6, -76, "#8B9D91", 1.1))
    for x in (-64, -39, 39, 64):
        a += [
            rect(x - 2, -61, 4, 53, "#E69465"),
            rect(x - 3, -61, 6, 4, C),
            rect(x - 3.2, -14, 6.4, 6, C),
        ]
    for x in (-56, -46, -31, 31, 46, 56):
        a += [
            window(x, -54, 6.5, 15, "#653A32", "#FFCE8A", True),
            arch(x, -29, 9, 19, C),
            arch(x, -27, 6.1, 17, "#6C392C"),
        ]
    a += [
        rect(-25, -65, 50, 59, "#DF7950"),
        rect(-24, -59, 48, 26, "#A2422F"),
        rect(-23, -33, 46, 28, "#F5B778"),
    ]
    for x in (-14, 0, 14):
        a += [
            arch(x, -57, 11, 21, "#F5CE89"),
            arch(x, -54, 7.6, 18, "#58372D"),
            line(x, -53, x, -37, C, 1),
            rect(x - 5, -30, 10, 21, "#77412C"),
        ]
    a += [
        p("M-35 -62Q-22 -62 -16 -71L-8 -82H8L16 -71Q22 -62 35 -62L29 -55H-29Z", "#374F59"),
        p("M-30 -62Q-19 -63 -8 -80H8Q18 -63 30 -62Z", "#607D7F"),
        stroke("M-12 -84Q-8 -81 0 -81Q8 -81 12 -84", DG, 3.5),
        stroke("M-34 -63Q0 -60 34 -63", "#F7C578", 2.5),
        rect(-27, -57, 54, 3, C),
        rect(-30, -36, 60, 4, W),
        p("M-27 -34H27L32 -29H-32Z", DG),
        rect(-18, -32, 36, 6, "#794630"),
        rect(-13, -64, 26, 11, "#8D3C28", 1),
        txt(0, -55.5, "翟雅阁", 7.6, "#FFE3A4", 720, gap=0.25),
    ]
    for x in (-25, -19, 19, 25):
        a += [rect(x - 1.8, -28, 3.6, 21, "#F8D698"), rect(x - 2.8, -12, 5.6, 5, W)]
    a += [
        steps(0, 38, -9, 3, "#C58056", "#FFE4B0"),
        brick(-61, -33, "#8D442D"),
        shrubs(-62, -2, 1.2),
        shrubs(66, -1, 1.35),
    ]
    return cat(a)


def museum():
    a = [
        shadow(54),
        rect(-45, -51, 90, 47, "#C59364"),
        rect(-40, -40, 80, 34, "#764A36"),
        rect(-43, -7, 86, 5, "#A0734E"),
        rect(-46, -48, 92, 5, "#6E4535"),
        p("M-55 -51Q-37 -51 -31 -66H31Q37 -51 55 -51L49 -44H-49Z", "#354F58"),
        p("M-47 -52Q-37 -52 -30 -64H30Q37 -52 47 -52Z", "#627B7E"),
        stroke("M-36 -68L-30 -65H30L36 -68", DG, 3),
        stroke("M-54 -51Q-3 -48 54 -51", "#EEE0B1", 2),
    ]
    for x in range(-28, 29, 7):
        a.append(line(x, -62, x * 1.27, -53, "#91A598", 1))
    for x in (-32, -20, 20, 32):
        a += [
            window(x, -34, 9, 22, "#54817A", "#F4C584", True),
            line(x - 4, -18, x + 4, -18, "#F4C584", 0.9),
        ]
    a += [
        rect(-14, -38, 28, 33, "#474333"),
        rect(-10, -32, 20, 25, "#386060"),
        line(0, -31, 0, -6, C, 1.8),
        rect(-20, -48, 40, 14, "#E49E58"),
        rect(-19, -47, 38, 12, "#463C32"),
        txt(0, -37.8, "惟楚有材", 8, "#FFE4AA", 750, gap=0.55),
        line(-42, -42, -42, -7, "#8A422B", 4),
        line(42, -42, 42, -7, "#8A422B", 4),
        steps(0, 23, -7, 2, "#D7B083", W),
        pot(-38, 0, 0.85),
        pot(38, 0, 0.85),
    ]
    return cat(a)


def renji():
    a = [
        shadow(72, 4.5),
        rect(-62, -59, 124, 55, "#CE9C66"),
        rect(-61, -57, 122, 25, "#F7DCA5"),
        rect(-61, -30, 122, 21, "#E9BE87"),
        p("M-70 -59L-54 -75H50L68 -59V-56H-70Z", "#A74D35"),
        p("M-69 -60L-54 -75H37L47 -60Z", "#D97348"),
        rect(-67, -59, 134, 4, W),
        rect(-64, -8, 128, 6, "#9E7754"),
    ]
    for x in (-51, -34, -17, 0, 17, 34, 51):
        a += [
            arch(x, -51, 12.6, 19, "#89543D"),
            arch(x, -49, 9, 17, "#5D4C3C"),
            arch(x, -27, 12.5, 18, "#8B624A"),
            arch(x, -25, 9.5, 16, "#674532"),
            rect(x - 7, -37, 14, 2, "#F7D59C"),
        ]
    a += [rect(-65, -33, 130, 3.8, W), line(-63, -39, 62, -39, "#F2D39A", 1.4)]
    for x in range(-59, 60, 4):
        a.append(rect(x, -39, 1.2, 6, C))
    for side in (-1, 1):
        a += [rect(61 * side - 2, -54, 4, 44, C), rect(58 * side - 2, -49, 4, 39, W)]
    a += [
        rect(-19, -61, 38, 53, "#FDE4AD"),
        p("M-25 -56L0 -73L25 -56Z", "#FFEDD2"),
        p("M-17 -58L0 -69L17 -58Z", "#D5A36C"),
        dot(0, -62.2, 3, "#8A6A51"),
        rect(-22, -56, 44, 4, W),
        rect(-15, -49, 30, 18, "#865844"),
        rect(-14, -27, 28, 18, "#865032"),
        rect(-10, -24, 20, 16, "#4F4236"),
        rect(-22, -33, 44, 3.7, W),
    ]
    for x in (-15, -6, 6, 15):
        a += [rect(x - 1.7, -51, 3.4, 20, "#FFF0CD"), rect(x - 2.6, -50, 5.2, 3, W)]
    for x in (-15, 15):
        a += [rect(x - 1.8, -29, 3.6, 20, W), rect(x - 3, -28, 6, 3, C)]
    a += [
        rect(-17, -39, 34, 9, "#6D5943"),
        txt(0, -31.8, "仁济医院", 7.3, W, 680, gap=0.44),
        steps(0, 21, -13, 4, "#BA8158", "#FFE3AB"),
        pot(-26, -2),
        pot(26, -2),
    ]
    return cat(a)


def sweden():
    a = [
        shadow(55, 4.2),
        rect(-40, -52, 82, 49, "#D98D5B"),
        rect(-37, -54, 77, 46, "#EDD19E"),
        rect(-35, -83, 7, 24, RS),
        rect(-37, -84, 11, 4, C),
        rect(27, -85, 7, 25, RS),
        rect(25, -85, 11, 3.5, C),
        p("M-49 -51L-28 -80H25L50 -50Z", "#A64730"),
        p("M-46 -54L-28 -80H23L34 -54Z", "#D75A36"),
        stroke("M-48 -52H48", "#863B2E", 4),
        rect(-45, -51, 90, 3.1, "#FFE6AB"),
    ]
    for x in (-32, -19, 19, 32):
        a += [
            arch(x, -45, 10, 18, "#A7583B"),
            arch(x, -43, 7, 16, "#694E3B"),
            arch(x, -23, 10.5, 16, "#7C4832"),
            rect(x - 5, -34, 10, 1.4, "#E2B977"),
        ]
    a += [
        rect(-42, -28, 86, 3.5, W),
        rect(-42, -7, 85, 4, "#955937"),
        p("M-17 -7V-65L0 -88L17 -65V-7Z", "#F7DDAE"),
        p("M-22 -61L0 -93L23 -61H17L0 -84L-16 -61Z", RS),
        stroke("M-19 -61L0 -87L20 -61", "#FFE2AF", 2),
        window(0, -71, 8, 13, FG, D, True),
        rect(-14, -53, 28, 3, "#B16542"),
        window(-6, -46, 7, 15, "#563E32", "#B66843"),
        window(6, -46, 7, 15, "#563E32", "#B66843"),
        rect(-18, -31, 36, 6, W),
        arch(0, -23, 16, 17, "#8C4D34"),
        rect(-6, -17, 12, 10, DK),
    ]
    for x in (-13, 13):
        a += [rect(x - 1.8, -26, 3.6, 20, W), rect(x - 2.8, -26, 5.6, 3, C)]
    a += [steps(0, 16, -8, 3, "#C58C5C", W), shrubs(43, -2, 1.1), shrubs(-37, -1, 0.8)]
    return cat(a)


def church():
    a = [
        shadow(47),
        rect(-35, -39, 70, 33, "#94A59E"),
        p("M-39 -46L-12 -68H14L39 -46Z", DG),
        p("M-29 -41L0 -75L29 -41V-6H-29Z", "#DDD4AD"),
        stroke("M-31 -40L0 -75L31 -40", "#48676A", 4),
        p("M-6 -39V-50Q-6 -57 0 -61Q6 -57 6 -50V-39Z", FG),
        line(-5, -50, 5, -50, W, 1),
        line(0, -58, 0, -40, W, 1),
    ]
    for x in (-19, 19):
        a.append(move(p("M-3 -29V-37L0 -43L3 -37V-29Z", DG), x, 0))
    a += [
        rect(-39, -24, 78, 22, "#889C92"),
        rect(-40, -25, 80, 4, "#546B68"),
        rect(-27, -37, 54, 36, "#9EA9A0"),
        rect(-24, -35, 48, 34, "#BCBCA5"),
        rect(-29, -39, 58, 5, "#576D67"),
        rect(-22, -32, 44, 11, "#465C5A"),
        txt(0, -23.7, "崇真堂", 9, W, 690, gap=1),
        arch(0, -19, 23, 18, "#EFE3C2"),
        arch(0, -17, 18, 16, "#4F5144"),
        line(0, -10, 0, -2, "#897861", 1.4),
    ]
    for x in (-23, 23):
        a += [
            line(x, -39, x, -50, "#BF4F38", 2.5),
            line(x - 3.4, -46, x + 3.4, -46, "#BF4F38", 2.3),
            brick(x - 4, -14, "#8F9888"),
        ]
    a += [
        line(0, -74, 0, -86, RS, 2.8),
        line(-4, -82, 4, -82, RS, 2.35),
        use("tree", 39, -1, 0.86),
        shrubs(-33, -1, 0.9),
    ]
    return cat(a)


def tower():
    """Five yellow-tile eave levels. Roof ends turn upwards over the open galleries."""
    a = [shadow(64, 4.4), rect(-47, -9, 94, 7, "#B28256"), steps(0, 94, -7, 3, "#D8AE72", W)]
    for i in range(5):
        q = 46 - 2.65 * i
        y = -10 - 21 * i
        w = q * 0.75
        r = q + 12
        a += [
            rect(-w, y - 21, 2 * w, 22, "#983D28"),
            rect(-w * 0.68, y - 16, w * 1.36, 16, "#62382B"),
        ]
        for j in (-3, -2, -1, 0, 1, 2, 3):
            x = j * w * 0.32
            a += [rect(x - 1.8, y - 17, 3.6, 17, "#E16F40"), rect(x - 2.4, y - 16, 4.8, 3, YN)]
        a += [rect(-q, y - 2, 2 * q, 3.8, "#9B3E2C"), rect(-q + 1, y - 3, 2 * q - 2, 1.5, C)]
        for j in range(-6, 7):
            a.append(rect(j * (q - 2) / 6 - 0.7, y - 7, 1.4, 4.7, "#FAE1AC"))
        a += [rect(-q, y - 8, 2 * q, 1.9, "#FFE8B6")]
        if i < 4:
            d = f"M{-r} -21Q{-q} -15 {-q + 13} -22H{q - 13}Q{q} -15 {r} -21L{q - 4} -10H{-q + 4}Z"
        else:
            d = f"M{-r} -24Q-28 -18 -16 -38L0 -47L16 -38Q28 -18 {r} -24L{q - 4} -10H{-q + 4}Z"
        a += [
            move(
                [
                    p(d, "#D98735"),
                    stroke(
                        f"M{-r} {-24 if i == 4 else -21}Q{-q} -13 {-q + 10} -16H{q - 10}Q{q} -13 {r} {-24 if i == 4 else -21}",
                        "#FFD56F",
                        3,
                    ),
                    line(-q + 4, -10, q - 4, -10, "#8B4227", 2.3),
                ],
                0,
                y,
            )
        ]
    a += [
        p("M-19 -33L0 -47L19 -33V-6H-19Z", "#BD4B2C"),
        p("M-29 -28L0 -48L29 -28L20 -25H-20Z", "#E18C2E"),
        stroke("M-29 -30Q-20 -31 0 -46Q20 -31 29 -30", "#FFD473", 3),
        rect(-13, -27, 26, 18, DK),
        rect(-15, -29, 30, 4, C),
        steps(0, 25, -9, 3, "#CF9058", W),
        rect(-8, -112, 16, 32, "#294D4E", 1.2),
        rect(-6.8, -111, 13.6, 30, "none", 1, 'stroke="#FFDB78" stroke-width="1.25"'),
        txt(0, -102, "黄", 8.4, "#FFE586", 690),
        txt(0, -93, "鹤", 8.4, "#FFE586", 690),
        txt(0, -84, "楼", 8.4, "#FFE586", 690),
        p("M-15 -130L0 -145L15 -130L9 -129L0 -136L-9 -129Z", "#F6B33B"),
        line(0, -142, 0, -157, "#AC6627", 2),
        dot(0, -146, 3, YN),
        dot(0, -152, 2.4, YN),
    ]
    return cat(a)


def symbols():
    return imported() + cat(
        [
            g(fn(), key=fn.__name__)
            for fn in (
                desheng,
                zhao,
                soup,
                oilcake,
                school,
                yuan,
                gym,
                museum,
                renji,
                sweden,
                church,
                tower,
            )
        ]
    )
