"""Build an A4 illustrated walking guide from a local GeoJSON collection."""

import argparse
from html import escape
from math import ceil
from pathlib import Path
from xml.etree import ElementTree as ET

from art import (
    ICONS,
    INK,
    PAPER,
    WATER,
    WHITE,
    Symbols,
    at,
    badge,
    d,
    group,
    icon,
    instruments,
    layer,
    markers,
    n,
    rect,
    road_name,
    text,
)
from cartography import ASSETS, DX, H, W, project, read, write


def water_surfaces(polys):
    """Merge shared banks for printing, keeping islands and separate channels intact."""
    if not polys:
        return
    from shapely import get_parts, make_valid, union_all
    from shapely.geometry import Polygon

    shapes = [Polygon(p["xy"][0], p["xy"][1:]) for p in polys]
    surface = union_all([s if s.is_valid else make_valid(s) for s in shapes])
    for part in get_parts(surface):
        if part.geom_type == "Polygon":
            yield [part.exterior.coords, *(r.coords for r in part.interiors)]


def map_layers(lines, polys, cfg, local, qa, place):
    from network import junction_patches

    streets, water = [], []
    for rings in water_surfaces(polys):
        shape = "".join(d(ring) + "Z" for ring in rings)
        water.append(f'<path fill="{WATER}" fill-rule="evenodd" d="{shape}"/>')
    for p in lines:
        geom = d(p["xy"])
        if p["kind"] == "street":
            width = float(p.get("width", 13))
            title = escape(p.get("name", ""))
            streets.append(f'<path aria-label="{title}" d="{geom}" stroke-width="{n(width)}"/>')
        else:
            # Shore polylines run left to right. Their bottom edge is an editorial crop.
            pts = min((p["xy"], p["xy"][::-1]), key=lambda seq: seq[0][0])
            if abs(pts[0][0]) > 1 or abs(pts[-1][0] - W) > 1:
                raise ValueError(
                    "Shore must span the sheet from x=0 to x=1240. Use a water polygon for other river shapes."
                )
            edge = d(pts)
            trim = (
                "V1215C1050 1211 905 1246 733 1255S438 1294 267 1280S107 1281 0 1291Z"
                if local
                else f"L{W} 1290H0Z"
            )
            shore = d([(x, y + 16) for x, y in pts[::-1]])
            water.append(
                f'<path fill="{WATER}" d="{edge}{trim}"/>'
                f'<path fill="#68B8CD" d="{edge}L{shore[1:]}Z"/>'
                f'<path fill="none" stroke="#D9F0ED" stroke-width="3.4" d="{edge}"/>'
            )
            if local:
                water.append(
                    '<path fill="#2E85AC" d="M0 1269C170 1244 276 1275 432 1263C739 1243 1038 1179 1240 1195'
                    + trim
                    + '"/>'
                )
    if local:
        lettering = local["river_lettering"] + text(
            0, 54, "YANGTZE RIVER", 25.8, 680, WHITE, space=3.9
        )
        water.append(at(620, 1147, lettering, 0.54, -4.8, 'id="river-lettering" opacity=".58"'))
        water.append(local["waves"])
    names = []
    for name, x, y, *params in cfg.get("street_labels", []):
        size, space, alias = params + [15, 3.5, None][len(params) :]
        names.append(road_name(name, x, y, size, space, alias, lines))
    for label in cfg.get("water_labels", []):
        x, y = label["at"]
        title = text(0, 0, label["name"], label.get("size", 33), 520, WHITE, space=5)
        title += text(0, 22, label.get("name_en", ""), 14, 650, WHITE, space=1.8)
        names.append(at(x, y, title, 1, label.get("angle", 0), 'opacity=".58"'))
    for p in cfg.get("decorations", []):
        names.append(place(*p))
    if not streets:
        qa["warnings"].append(
            "No streets provided. Do not infer a street network from the numbered points."
        )
    patches = junction_patches(lines) if cfg.get("clean_junctions", True) else []
    qa["closed_slivers"] = len(patches)
    streets.extend(
        f'<path d="{d(pts)}Z" fill="{WHITE}" stroke="none" class="junction"/>' for pts in patches
    )
    return (
        layer("water", water, 'clip-path="url(#map-window)"')
        + layer(
            "streets",
            streets,
            f'fill="none" stroke="{WHITE}" stroke-linecap="round" clip-path="url(#map-window)"',
        )
        + layer("street-labels", names)
        + layer("corners", local.get("land", ""))
    )


def heading(cfg, local):
    title = cfg["title"]
    lettering = (
        at(0, 0, local["lettering"], 1.08)
        if local
        else text(0, 41, title, 58, 750, "#FFFFFF", "start", 2.6, 640)
    )
    phrase = cfg.get("subtitle", "")
    subwidth = min(530, max(124, len(phrase) * 10.2))
    sub = text(0, 68, phrase, 16, 770, "#FFFFFF", "start", 0.8, subwidth)
    return at(54, 62, lettering + sub, attrs='id="wordmark" aria-label="' + escape(title) + '"')


def contextual_key(stations):
    """Explain verified metro points only. Keep the key compact on dense sheets."""
    rows = stations if len(stations) <= 3 else [dict(name="地铁站", name_en="Metro station")]
    parts = []
    for i, station in enumerate(rows):
        y = 1548 + i * 56
        parts.append(
            group(
                [
                    icon("subway", 106, y + 1, 1.2),
                    text(149, y, station["name"], 22.4, 650, INK, "start", 0.3, 231),
                    text(
                        149, y + 22, station.get("name_en", ""), 17.35, 480, INK, "start", limit=231
                    ),
                ],
                f'id="key-metro-{i}"',
            )
        )
    return group(parts, 'id="map-key"')


def directory(stops, legend, context="", place=icon, library=ICONS):
    if len(legend) > 6:
        raise ValueError("Choose up to six legend motifs.")
    cols = 2 if context or legend or len(stops) <= 12 else 3
    if len(stops) > cols * 6:
        raise ValueError("With a pictorial legend use up to 12 stops, or split the guide.")
    rows = ceil(len(stops) / cols)
    if len(stops) <= 3:
        cols, rows = 1, len(stops)

    def height(j, count):
        return 1509 + (j - (count - 1) / 2) * min(75, 300 / max(count - 1, 1))

    index = [context]
    for j, (key, cn, en) in enumerate(legend):
        y = height(j, len(legend))
        if key == "subway":
            symbol = place(key, 109, y, 1.22)
        else:
            w, h, t = map(float, library[key].get("data-box").split())
            k = min(1.12, 62 / w, 51 / h)
            symbol = place(key, 109, y + 2 - (t + h / 2) * k, k)
        index.extend(
            [
                symbol,
                text(151, y, cn, 22.5, 670, INK, "start", 0.35, 221),
                text(151, y + 22, en, 17.7, 480, INK, "start", limit=224),
            ]
        )
    left = 440 if context else (432 if legend else 96)
    step = (1176 - left) / cols
    if (legend or context) and cols == 2:
        step = 403 if context else 408
    for j, p in enumerate(stops):
        x = left + step * (j // rows)
        y = 1384 + (j % rows) * min(69, 276 / max(1, rows - 1)) if context else height(j % rows, rows)
        num = p["stop_no"]
        limit = min(step - 83, 1168 - x - 36)
        letters = text(x + 38, y, p["name"], 22.5, 670, INK, "start", 0.35, limit)
        letters += text(x + 38, y + 22, p.get("name_en", ""), 17.6, 480, INK, "start", limit=limit)
        index.append(
            group(
                badge(x, y + 1, num, 20.2) + letters,
                f'id="index-{num}" data-stop="{num}" aria-label="{escape(p["name"])}"',
            )
        )
    return layer("directory", index)


def draw(cfg, data, *, base=Path(".")):
    page, stops, stations, lines, polys, qa = project(cfg, data)
    local = read(ASSETS / "hankou-art.json") if cfg.get("artwork") == "hankou" else {}
    if local and (cfg["title"] != "汉口漫游" or not any(p["kind"] == "shore" for p in lines)):
        raise ValueError("Remove artwork=hankou when changing city or shoreline.")
    from network import inspect_ends

    qa["street_end_checks"] = inspect_ends(lines)
    if qa["street_end_checks"] is None:
        qa["warnings"].append("Install Shapely 2 for street endpoint checks.")
    elif qa["street_end_checks"]:
        qa["warnings"].append(
            f"Review {len(qa['street_end_checks'])} possible road gaps against source geometry."
        )
    symbols = Symbols(cfg, base)
    pins = markers(stops + stations, qa, symbols.place, symbols.library)
    cartography = map_layers(lines, polys, cfg, local, qa, symbols.place)
    osm = any("OpenStreetMap" in str(f["properties"].get("source", "")) for f in data["features"])
    note = cfg.get("source_note", cfg.get("credits", "以编号圆心定位，插画不按比例绘制"))
    context = ""
    legend = []
    if cfg.get("locator"):
        from city_locator import credit, load_context, render

        city = load_context(cfg["locator"])
        osm = osm or "OpenStreetMap" in city.get("attribution", "")
        inset, qa["locator"] = render(city, [p["ll"] for p in stops])
        context = at(63, 1365, inset, attrs='id="locator-block"') + contextual_key(stations)
        if cfg.get("legend"):
            qa["warnings"].append("The locator layout uses only the mapped transport key.")
    else:
        on_map = {p["icon"] for p in stops if p.get("icon")}
        if stations:
            on_map.add("subway")
        for entry in cfg.get("legend", []):
            if entry[0] in on_map:
                legend.append(entry)
            else:
                qa["warnings"].append(f"Skipped legend icon without a mapped feature: {entry[0]}")
    attribution = "© OpenStreetMap contributors" if osm else cfg.get("attribution", "")
    if context:
        footer = at(881, 1719, credit(city, attribution))
    else:
        footer = text(1177, 1719, attribution, 13.4, 500, "#355E66", "end", limit=550)
    if cfg.get("print_note"):
        footer += text(64, 1719, cfg["print_note"], 13.4, 500, "#355E66", "start", limit=550)
    top = 148 if local else 186
    if not local and any(p["xy"][1] < 215 for p in stops + stations):
        top = 148
        qa["warnings"].append(
            "Check title clearance. Reframe the whole map to keep entrances visible."
        )
    title = escape(cfg["title"])
    index = directory(stops, legend, context, symbols.place, symbols.library)
    svg = "".join(
        [
            (
                '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
                'width="210mm" height="297mm" viewBox="0 0 1240 1754" preserveAspectRatio="none" role="img" '
                'font-family="Artifakt Element,Arial,Noto Sans SC,Noto Sans CJK SC,Microsoft YaHei,PingFang SC,sans-serif" '
                'stroke-linecap="round" stroke-linejoin="round" aria-labelledby="heading desc">'
            ),
            (
                f'<title id="heading">{title}</title><desc id="desc">{escape(attribution)} · {escape(note)} · '
                f"A4 1∶{page.scale:,} · 真北顺时针 {page.north:.2f}°</desc>"
            ),
            f'<defs><clipPath id="map-window"><rect y="{top}" width="1240" height="{1314 - top}"/></clipPath></defs>',
            symbols.defs(),
            layer("paper", rect(0, 0, W, H, PAPER)),
            cartography,
            layer("heading-art", heading(cfg, local)),
            layer("orientation", instruments(page)),
            pins,
            index,
            layer("credits", footer),
            "</svg>",
        ]
    )
    root = ET.fromstring(svg)
    ids = [e.get("id") for e in root.iter() if e.get("id")]
    if len(ids) != len(set(ids)) or len(root.findall(".//*[@data-stop]")) != 2 * len(stops):
        raise ValueError("Invalid SVG object IDs or directory.")
    if any(
        not uri.startswith("#") or uri[1:] not in ids
        for el in root.iter()
        for key, uri in el.attrib.items()
        if key.endswith("href")
    ):
        raise ValueError("Missing or external SVG symbol.")
    bar = root.find('.//*[@id="scale-bar"]')
    if abs(float(bar.get("width")) * DX - page.bar * 1000 / page.scale) > 0.001:
        raise ValueError("Unexpected physical bar width.")
    qa.update(
        stop_count=len(stops),
        metro_count=len(stations),
        street_count=sum(p["kind"] == "street" for p in lines),
        caption_count=svg.count('class="caption"'),
    )
    return svg, qa


def build(config, out, printing=False):
    cfg = read(config)
    data = read(config.parent / cfg["data"])
    if cfg.get("locator"):
        from city_locator import load_context

        cfg["locator"] = load_context(cfg["locator"], config.parent)
    svg, qa = draw(cfg, data, base=config.parent)
    out.mkdir(parents=True, exist_ok=True)
    (out / "walk.svg").write_text(svg, encoding="utf-8")
    write(out / "qa.json", qa)
    if printing:
        from print_map import export

        qa["print"] = export(out, qa)
        write(out / "qa.json", qa)
    return qa


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    pick = parser.add_mutually_exclusive_group(required=True)
    pick.add_argument(
        "--config", type=Path, help="JSON sheet settings. Paths are relative to this file."
    )
    pick.add_argument("--demo", action="store_true", help="Render the bundled Hankou example.")
    pick.add_argument(
        "--demo-wuchang",
        action="store_true",
        help="Rebuild the Tanhualin + Liangdao walk, including both metro exits and a north-up inset.",
    )
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument(
        "--print",
        dest="printing",
        action="store_true",
        help="Also make a 300 dpi PNG, small preview and vector PDF.",
    )
    pick.add_argument(
        "--demo-shanhaiguan",
        action="store_true",
        help="Render the Hankou breakfast and flower district.",
    )
    args = parser.parse_args()
    if args.demo_wuchang or args.demo_shanhaiguan:
        from plate import build_edition

        edition = "wuchang" if args.demo_wuchang else "shanhaiguan"
        report = build_edition(edition, args.out, args.printing)
    else:
        report = build(ASSETS / "hankou.json" if args.demo else args.config, args.out, args.printing)
    print(f"{report['stop_count']} landmarks · 1:{report['scale']} · N {report['north_deg']:.2f}°")
    if "scope_note" in report:
        print(report["scope_note"])
    print(f"{len(report['warnings'])} checks for the designer in {args.out / 'qa.json'}")
