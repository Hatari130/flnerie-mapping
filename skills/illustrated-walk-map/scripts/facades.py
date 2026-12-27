"""Small editable elevations for many cities. All geometry uses a pavement baseline at (0, 0)."""

import argparse
import json
import re
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

# wall, shadow, roof, glazing, trim, painted detail
PALETTES = {
    "brick": ("#CA704B", "#984732", "#724037", "#344F51", "#FFEDCA", "#217971"),
    "cream": ("#F4D59D", "#C88B5E", "#BB5532", "#386365", "#FFF6DA", "#24847B"),
    "chalk": ("#F5EFD9", "#C0BBA3", "#445858", "#35565A", "#FFFBEC", "#AB4E38"),
    "sage": ("#ACC4A3", "#668C79", "#346561", "#284D4C", "#FFF2CC", "#CF603A"),
    "ochre": ("#EAB753", "#BC7847", "#AF4D39", "#34565D", "#FFF0C9", "#2D7776"),
    "blue": ("#7FABB5", "#527986", "#304F63", "#253F50", "#F5E5C5", "#D36238"),
    "plum": ("#CC886F", "#9C5347", "#534652", "#3B4354", "#FFE4BC", "#753C45"),
    "timber": ("#BA7952", "#7B4936", "#434E53", "#364F4B", "#FFE6BA", "#A33427"),
}
# caption, roof, ground floor, floors, bays, palette
STYLES = {
    "small-shop": ("沿街小店", "flat", "shop", 1, 3, "cream"),
    "stripe-shop": ("遮阳篷店铺", "hip", "awning", 2, 4, "sage"),
    "arcade": ("拱廊街屋", "parapet", "arcade", 3, 4, "ochre"),
    "tile-gate": ("瓦顶门楼", "tile", "gate", 1, 3, "chalk"),
    "timber-hall": ("木构厅堂", "tile", "gallery", 2, 5, "timber"),
    "gable-house": ("山墙住宅", "gable", "porch", 2, 3, "cream"),
    "step-house": ("阶梯山墙", "steps", "shop", 3, 3, "brick"),
    "attic-house": ("折顶街屋", "mansard", "awning", 3, 4, "blue"),
    "civic-hall": ("柱廊公馆", "pediment", "porch", 2, 5, "chalk"),
    "mill": ("工业厂房", "sawtooth", "factory", 2, 5, "brick"),
    "flat-block": ("现代街楼", "flat", "glass", 3, 5, "sage"),
    "clock-house": ("钟楼", "clock", "arcade", 2, 3, "plum"),
}
KEY = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,60}")


def palette(value):
    if isinstance(value, str) and value in PALETTES:
        return PALETTES[value]
    if (
        isinstance(value, (tuple, list))
        and len(value) == 6
        and all(re.fullmatch(r"#[0-9a-fA-F]{6}", x) for x in value)
    ):
        return tuple(value)
    raise ValueError("Choose a listed palette or six #RRGGBB colours.")


def make(key, spec=None):
    opts = dict(spec or {})
    if not KEY.fullmatch(key):
        raise ValueError("Use an SVG-safe building ID.")
    parent = opts.pop("base", key)
    if parent not in STYLES:
        raise ValueError(f"Unknown facade base {parent}.")
    _, roof, front, floors, bays, col = STYLES[parent]
    roof, front = opts.pop("roof", roof), opts.pop("front", front)
    floors, bays = opts.pop("floors", floors), opts.pop("bays", bays)
    wall, shade, top, glass, ivory, accent = palette(opts.pop("palette", col))
    if (
        opts
        or roof not in {r[1] for r in STYLES.values()}
        or front not in {r[2] for r in STYLES.values()}
    ):
        raise ValueError(f"Unknown facade options for {key}. Check roof, front or property names.")
    if not (type(floors) is int and 1 <= floors <= 4 and type(bays) is int and 2 <= bays <= 6):
        raise ValueError("A street elevation accepts 1–4 floors and 2–6 bays.")
    w = 11 * bays + 7
    h = 36 + 21 * (floors - 1)
    high = (
        h
        + {
            "flat": 7,
            "hip": 19,
            "parapet": 13,
            "tile": 24,
            "gable": 29,
            "steps": 29,
            "mansard": 23,
            "pediment": 22,
            "sawtooth": 17,
            "clock": 42,
        }[roof]
    )
    a = []

    def r(x, y, u, v, c, rx=0):
        a.append(f'<rect x="{x:g}" y="{y:g}" width="{u:g}" height="{v:g}" rx="{rx:g}" fill="{c}"/>')

    def path(d, c):
        a.append(f'<path d="{d}" fill="{c}"/>')

    def stroke(d, c, s=1):
        a.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{s}"/>')

    def dot(x, y, r, c):
        a.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

    def arch(x, y, half, height, c):
        path(f"M{x - half} {y}v-{height - half}a{half} {half} 0 0 1 {half * 2} 0V{y}Z", c)

    def window(x, y, wide=False):
        b = 8 if wide else 5.5
        r(x - b - 1.3, y - 1, 2 * b + 2.6, 14.5, ivory)
        r(x - b, y, 2 * b, 12, glass)
        r(x - b + 1, y + 1, b - 1, 9, "#719799")
        r(x - 0.5, y, 1, 12, ivory)
        r(x - b, y + 3.6, 2 * b, 0.9, ivory)
        r(x - b - 2, y + 12.5, 2 * b + 4, 1.6, shade)
        r(x - b - 2, y + 11.7, 2 * b + 4, 1.45, ivory)

    centers = [(2 * j + 1 - bays) * 11 for j in range(bays)]
    a.append(f'<ellipse cx="1" cy="1.6" rx="{w + 10}" ry="3.4" fill="#335E58" opacity=".23"/>')
    r(-w, -h, 2 * w, h, wall)
    r(w - 5, -h, 5, h, shade)
    r(-w, -4, 2 * w, 4, shade)
    r(-w - 2, -2, 2 * w + 4, 2, ivory)
    for side in (-w + 2, w - 6):
        r(side, -h, 3, h - 3, ivory)
    for j in range(floors - 1):
        y = -h + 5 + 21 * j
        if front == "gallery":
            r(-w + 6, y - 1, 2 * w - 12, 16, glass)
        for x in centers:
            if front == "gallery":
                for u in range(-8, 9, 4):
                    r(x + u, y, 1.25, 14, ivory)
                r(x - 10, y + 8.5, 20, 1.4, ivory)
                r(x - 11, y - 2, 2, 19, shade)
            elif front == "arcade" or (roof == "steps" and j == 0):
                arch(x, y + 13, 7, 15, ivory)
                arch(x, y + 12, 5.4, 12, glass)
                r(x - 0.55, y + 1, 1.1, 11, ivory)
                r(x - 5, y + 5, 10, 1, ivory)
            else:
                window(x, y, front in ("glass", "factory"))
        if front not in ("factory", "glass"):
            r(-w, y + 16, w * 2, 1.6, shade)
            r(-w - 1, y + 15, 2 * w + 2, 1.3, ivory)
    # Ground floor
    d = 2 * w - 12
    if front in ("arcade", "gate"):
        for x in centers:
            arch(x, -2, 9.4, 24, ivory)
            arch(x, -2, 7.4, 22, glass)
            r(x - 6, -17, 12, 15, shade if front == "gate" else "#668B8A")
            r(x - 0.65, -17, 1.3, 15, ivory)
            r(x - 7, -17, 14, 1, ivory)
        r(-w, -18, 2 * w, 1.2, ivory)
    elif front in ("porch", "gallery"):
        r(-w + 6, -27, d, 25, shade)
        for x in centers:
            if abs(x) < 13:
                r(x - 7, -23, 14, 21, glass)
                r(x - 5, -19, 10, 17, top)
                r(x - 0.4, -19, 0.8, 17, ivory)
                dot(x + 2, -11, 0.75, ivory)
            else:
                window(x, -22)
        for x in range(-bays * 11, bays * 11 + 1, 22):
            r(x - 2, -28, 4, 26, ivory)
            r(x - 3.6, -27, 7.2, 2, ivory)
            r(x - 3.6, -5, 7.2, 3, ivory)
        for j in range(3):
            r(-16 - j * 3, -3 + j * 1.6, 32 + j * 6, 1.5, [ivory, wall, ivory][j])
    else:
        r(-w + 6, -26, d, 24, glass)
        for x in centers:
            if front == "factory":
                r(x - 9, -24, 18, 22, top)
                for yy in range(-21, -3, 4):
                    r(x - 9, yy, 18, 0.8, shade)
                r(x - 8, -20, 16, 4, "#83B0AC")
            elif x == centers[bays // 2]:
                r(x - 7, -24, 14, 23, ivory)
                r(x - 5.5, -23, 11, 22, accent)
                r(x - 4, -21, 8, 12, glass)
                dot(x + 3, -7, 0.7, ivory)
            else:
                r(x - 9, -23, 18, 17, "#83AAA6")
                path(f"M{x - 9} -23h12l-12 12Z", "#A4C7BA")
                r(x - 0.6, -24, 1.2, 19, ivory)
                r(x - 10, -19, 20, 1.1, ivory)
                if front == "awning":
                    r(x - 7, -9, 14, 4, shade)
                    for k in (-5, 0, 5):
                        dot(x + k, -10, 2.4, "#527856")
                    for k in (-4, 3):
                        dot(x + k, -11, 1.5, "#F7CB65")
                r(x - 10, -5, 20, 2, ivory)
    if front in ("awning", "shop"):
        n = 2 * bays + 1
        for j in range(n):
            x0, x1 = -w + 2 + j * (2 * w - 4) / n, -w + 2 + (j + 1) * (2 * w - 4) / n
            b0, b1 = -w - 2 + j * (2 * w + 4) / n, -w - 2 + (j + 1) * (2 * w + 4) / n
            color = (ivory if j % 2 else accent) if front == "awning" else top
            path(f"M{x0:.2f} -27H{x1:.2f}L{b1:.2f} -20H{b0:.2f}Z", color)
            r(b0, -21, b1 - b0, 4, color, 1.7)
        r(-w - 2, -21, 2 * w + 4, 1, shade)
    signhalf = min(31, w - 6)
    r(-signhalf - 1, -36, signhalf * 2 + 2, 10.5, ivory)
    r(-signhalf, -35.5, signhalf * 2, 9.4, accent)
    a.append(
        '<text x="0" y="-28.2" data-sign="true" font-size="7.5" text-anchor="middle" font-weight="700" letter-spacing=".75" fill="#FFF6DE">{{sign}}</text>'
    )
    # Roof silhouette
    y = -h
    if roof == "hip":
        path(f"M{-w - 4} {y}l14 -16H{w - 10}l14 16Z", top)
        for x in centers:
            stroke(f"M{x * 0.8} {y - 15}L{x} {y}", shade, 1.3)
        r(-w + 9, y - 18, 2 * w - 18, 2.5, top)
    elif roof == "tile":
        path(
            f"M{-w - 10} {y - 5}Q{-w + 5} {y - 4} {-w + 15} {y - 19}H{w - 15}Q{w - 5} {y - 4} {w + 10} {y - 5}L{w} {y + 1}H{-w}Z",
            top,
        )
        for x in centers:
            stroke(f"M{x * 0.7} {y - 17}L{x} {y - 2}", "#81928C", 1.5)
        stroke(f"M{-w + 9} {y - 22}l5 3H{w - 14}l5 -3", top, 2.7)
        for x in (-w + 4, w - 4):
            r(x - 0.75, y, 1.5, 9, top)
            r(x - 3.5, y + 6, 7, 10, "#DD6234", 3)
            r(x - 3.5, y + 5, 7, 1.7, "#F6C35C")
            r(x - 0.5, y + 16, 1, 3, "#F6C35C")
    elif roof in ("gable", "pediment"):
        hh = 26 if roof == "gable" else 19
        path(f"M{-w} {y}L0 {y - hh}L{w} {y}Z", wall)
        stroke(f"M{-w - 4} {y + 1}L0 {y - hh}L{w + 4} {y + 1}", top, 4)
        stroke(f"M{-w + 9} {y - 1}L0 {y - hh + 5}L{w - 9} {y - 1}", ivory, 1.5)
        dot(0, y - 8, 4, ivory)
        dot(0, y - 8, 2.5, glass)
    elif roof == "steps":
        for j in range(4):
            half = w - (w - 7) * j / 3
            r(-half, y - 6 * (j + 1), 2 * half, 6, wall)
            r(-half - 1, y - 6 * (j + 1) - 1.8, half * 2 + 2, 2.4, ivory)
        arch(0, y - 2, 4.5, 13, ivory)
        arch(0, y - 2, 3, 11, glass)
        dot(0, y - 20, 1.9, top)
    elif roof == "mansard":
        path(f"M{-w - 2} {y}l6 -18H{w - 4}l6 18Z", top)
        r(-w + 4, y - 20, 2 * w - 8, 2, shade)
        for x in centers:
            arch(x, y, 6, 14, ivory)
            arch(x, y, 4, 12, glass)
            r(x - 0.6, y - 10, 1.2, 10, ivory)
    elif roof == "sawtooth":
        for x in centers:
            path(f"M{x - 12} {y}l23 -15v15Z", top)
            path(f"M{x - 5} {y - 2}l13 -8v8Z", "#A8C4B3")
        r(-w, y - 3, 2 * w, 4, top)
    elif roof == "clock":
        r(-w, y - 7, 2 * w, 8, top)
        r(-13, y - 27, 26, 30, wall)
        path(f"M-16 {y - 25}L0 {y - 40}L16 {y - 25}Z", top)
        dot(0, y - 14, 10, shade)
        dot(0, y - 14, 8.5, ivory)
        stroke(f"M0 {y - 20}v6l5 2", glass, 1.6)
        dot(0, y - 14, 1.3, accent)
    else:
        r(-w, y - 5, 2 * w, 5, shade)
        r(-w - 2, y - 6, 2 * w + 4, 2, top)
        if roof == "parapet":
            for x in centers:
                r(x - 6, y - 10, 12, 6, wall)
                r(x - 7, y - 12, 14, 2, ivory)
    r(-w - 3, y - 2, 2 * w + 6, 2, ivory)
    r(-w - 3, y, 2 * w + 6, 1.7, shade)
    return f'<g id="{key}" data-box="{2 * w + 23} {high + 7} {-high - 1}">' + "".join(a) + "</g>"


def symbols(extra=None):
    for key in STYLES:
        yield key, ET.fromstring(make(key))
    for key, options in (extra or {}).items():
        if key in STYLES:
            raise ValueError(f"Choose a different ID for {key}.")
        yield key, ET.fromstring(make(key, options))


def atlas():
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 800" width="960" height="800" stroke-linecap="round" stroke-linejoin="round" font-family="Noto Sans SC,Microsoft YaHei,sans-serif">',
        '<title>街角建筑 · 通用 SVG 图形</title><rect width="960" height="800" fill="#A6D5DB"/>',
        '<text x="40" y="54" font-size="32" font-weight="750" fill="white" letter-spacing="3">街角建筑</text>',
        '<text x="920" y="50" font-size="15" font-weight="700" text-anchor="end" letter-spacing="2" fill="#2E4B53">STREET FRONTS　/　12</text>',
        '<path d="M40 80H920" stroke="#F6F5DC" stroke-width="1.5"/>',
    ]
    for i, (key, row) in enumerate(STYLES.items()):
        x, y = 138 + i % 4 * 228, 217 + i // 4 * 202
        shape = make(key).replace(
            "{{sign}}",
            (
                "小店",
                "花店",
                "书店",
                "茶室",
                "会馆",
                "旅舍",
                "画室",
                "咖啡",
                "展馆",
                "工坊",
                "书屋",
                "钟楼",
            )[i],
        )
        w, h, t = map(float, ET.fromstring(shape).get("data-box").split())
        k = min(1.65, 187 / w, 132 / h)
        lines.extend(
            [
                f'<g transform="translate({x} {y}) scale({k:.3f})">{shape}</g>',
                f'<text text-anchor="middle" x="{x}" y="{y + 33}" font-size="18" font-weight="680" fill="#2E4B53">{escape(row[0])}</text>',
                f'<text text-anchor="middle" x="{x}" y="{y + 56}" font-size="14" font-family="Consolas,monospace" fill="#2C5B62">{key}</text>',
            ]
        )
    for i, (n, p) in enumerate(PALETTES.items()):
        x = 53 + i * 110
        for j, c in enumerate(p):
            lines.append(f'<rect x="{x + j * 14}" y="719" width="14" height="17" fill="{c}"/>')
        lines.append(
            f'<text x="{x + 42}" y="761" fill="#284B53" font-size="14" text-anchor="middle" font-family="Consolas,monospace">{n}</text>'
        )
    return "\n".join(lines + ["</svg>"])


def individual(base, overrides=None, sign=""):
    item = make("building", dict(overrides or {}, base=base)).replace("{{sign}}", escape(sign))
    w, h, t = map(int, ET.fromstring(item).get("data-box").split())
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-w / 2} {t} {w} {h}" width="{w * 4}" height="{h * 4}" '
        'stroke-linecap="round" stroke-linejoin="round" font-family="Noto Sans SC,sans-serif">'
        + item
        + "</svg>"
    )


def batch(plan, target):
    """Prepare all files before writing them, keeping user-edited icons intact."""
    results = {}
    for name, row in plan.items():
        if not KEY.fullmatch(name):
            raise ValueError("Use plain icon IDs for batch file names.")
        opts = dict(row)
        base = opts.pop("base", name)
        sign = opts.pop("sign", "")
        dest = target / (name + ".svg")
        if dest.exists() or dest in results:
            raise FileExistsError(f"Use a fresh output folder. Icon already exists: {dest}")
        results[dest] = individual(base, opts, sign)
    target.mkdir(exist_ok=True, parents=True)
    for dest, svg in results.items():
        with dest.open("x", encoding="utf8") as output:
            output.write(svg + "\n")
    return len(results)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True)
    modes = ap.add_mutually_exclusive_group()
    modes.add_argument("--base", choices=STYLES)
    modes.add_argument(
        "--batch", type=Path, help="JSON object of icon names, properties and optional sign text"
    )
    modes.add_argument(
        "--all", action="store_true", help="Export each preset to a separate transparent SVG"
    )
    ap.add_argument("--options", type=Path, help="JSON file with per-building overrides")
    ap.add_argument("--sign", default="")
    args = ap.parse_args()
    if not args.base and (args.sign or args.options):
        ap.error("Use --sign or --options with --base, or put per-building settings in a batch file.")
    if args.batch or args.all:
        plan = (
            json.loads(args.batch.read_text("utf-8-sig")) if args.batch else {k: {} for k in STYLES}
        )
        print(batch(plan, args.out), "SVG")
    else:
        options = json.loads(args.options.read_text("utf-8-sig")) if args.options else {}
        svg = individual(args.base, options, args.sign) if args.base else atlas()
        args.out.parent.mkdir(exist_ok=True, parents=True)
        args.out.write_text(svg + "\n", encoding="utf8")
