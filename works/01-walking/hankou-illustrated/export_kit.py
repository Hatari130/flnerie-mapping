"""Rebuild the standalone skill's portable illustrations and geographic example from Issue 02."""

import json
from pathlib import Path
from xml.etree import ElementTree as ET

import mapped
import minis
import plate
import pocket
import riverside
from project_map import Page

BASE = Path(__file__).resolve().parent
DEST = BASE.parents[2] / "skills" / "illustrated-walk-map" / "assets"
SYMBOLS = [
    "clock",
    "emporium",
    "baoyuan",
    "xianan",
    "brick_corner",
    "villa",
    "street",
    "cafe",
    "gate",
    "ferry",
]
LABELS = ["江汉关", "", "保元里", "咸安坊", "", "", "", "", "坤厚里", ""]
# width, height, vertical offset of the top relative to the placement origin
BOUNDS = [
    (156, 154, -148),
    (102, 73, -68),
    (114, 70, -65),
    (146, 92, -86),
    (184, 126, -119),
    (112, 72, -65),
    (102, 68, -62),
    (110, 66, -60),
    (118, 69, -62),
    (136, 110, -96),
    (54, 53, -32),
    (54, 37, -18),
    (36, 56, -29),
    (25, 47, -23),
    (51, 36, -16),
    (28, 42, -38),
    (138, 103, -87),
    (86, 74, -8),
    (29, 11, -8),
    (43, 9, -2),
]


def save(name, obj, indent=2):
    data = json.dumps(obj, ensure_ascii=False, indent=indent, separators=None if indent else (",", ":"))
    (DEST / name).write_text(data + "\n", encoding="utf-8")


def illustrations():
    plate.OUTLINE = False
    saved = minis.letters

    def sign(x, y, label, w, col=minis.GLASS, size=10):
        return (
            f'<text x="{x}" y="{y}" fill="{col}" text-anchor="middle" '
            f'font-size="{size}" font-weight="600" data-width="{w}">{{{{sign}}}}</text>'
        )

    library = {}
    for name in SYMBOLS + ["noodles", "doupi", "iced", "soda", "cup", "tree"]:
        minis.letters = sign if name in ("clock", "baoyuan", "xianan", "gate") else saved
        library[name] = getattr(minis, name)()
    minis.letters = saved
    library.update(
        sail=riverside.sail(),
        jetty=riverside.jetty().split(">", 1)[1][:-4],
        bird=minis.bird(0, 0),
        wave=minis.wave(0, 0),
    )
    icons = []
    samples = []
    for i, ((key, symbol), (w, h, t)) in enumerate(zip(library.items(), BOUNDS, strict=True)):
        icons.append(f'<g id="{key}" data-box="{w} {h} {t}">{symbol}</g>')
        x, y = 92 + 184 * (i % 4), 85 + 160 * (i // 4)
        k = min(1.9, 148 / w, 114 / h)
        name = LABELS[i] if i < len(LABELS) else ""
        art = symbol.replace("{{sign}}", name) if name else f'<use xlink:href="#{key}"/>'
        samples.append(
            f'<g transform="translate({x} {y - (t + h / 2) * k:.2f}) scale({k:.3f})">{art}</g>'
            f'<text text-anchor="middle" font-size="15" fill="#2E4B53" x="{x}" y="{y + 70}">{key}</text>'
        )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'viewBox="0 0 736 817" font-family="Noto Sans SC,Microsoft YaHei,sans-serif" '
        'stroke-linecap="round" stroke-linejoin="round"><title>插画图册 · Street illustrations</title>'
        "<defs>\n"
        + "\n".join(icons)
        + '\n</defs><rect width="736" height="817" fill="#A6D5DB"/>\n'
        + "\n".join(samples)
        + "</svg>\n"
    )
    ET.fromstring(svg)
    (DEST / "icons.svg").write_text(svg, encoding="utf-8")
    # Keep hand lettering and local marginalia confined to the Hankou example.
    head = pocket.title().split(">", 1)[1].split("<text", 1)[0]
    river = riverside.river_type(0.54, 0.58, 25.8).split(">", 1)[1].split("<text", 1)[0]
    waves = (
        mapped.waterfront()
        .split('id="ripples"', 1)[1]
        .split(">", 1)[1]
        .split('</g><g id="river-lettering"', 1)[0]
    )
    scene = {
        "lettering": head,
        "river_lettering": river,
        "land": mapped.motifs() + mapped.promenade(),
        "waves": waves
        + plate.place(riverside.sail(), 211, 1192, 1.02)
        + plate.place(riverside.jetty(), 83, -60),
    }
    for name in ("land", "waves"):
        scene[name] = (
            scene[name]
            .replace('font-family="Noto Sans SC"', "")
            .replace('font-family="Artifakt Element"', "")
        )
    save("hankou-art.json", scene)


def dataset():
    data = mapped.DATA
    geo = json.loads(mapped.geojson())
    page = Page(data["stops"][0]["wgs84"])

    def ll(x, y):
        return [round(v, 9) for v in page.inverse(x, y)]

    for i, feature in enumerate(geo["features"][:10]):
        p = feature["properties"]
        x, y = data["stops"][i]["xy"]
        ax, ay, k = mapped.ART[i]
        p.update(
            icon=SYMBOLS[i],
            art=[round(ax - x, 3), round(ay - y, 3), k],
            name_en=pocket.STOPS[i][1],
            caption=i in (3, 4),
            sign=LABELS[i],
        )
        if i == 9:
            p.update(name="粤汉码头售票处", name_en="Yuehan Wharf Ticket Office")
    for feature in geo["features"][10:13]:
        p = feature["properties"]
        p.update(name_en=mapped.METROS[p["name"]][1], name=p["name"].replace("地铁站", "站"))
    for i, (name, w, points) in enumerate(data["streets"]):
        geo["features"].append(
            {
                "type": "Feature",
                "id": f"street-{i + 1}",
                "properties": {
                    "kind": "street",
                    "name": name,
                    "width": w,
                    "source": "© OpenStreetMap contributors",
                },
                "geometry": {"type": "LineString", "coordinates": [ll(*pt) for pt in points]},
            }
        )
    geo["features"].append(
        {
            "type": "Feature",
            "id": "bank",
            "properties": {"kind": "shore", "name": "长江", "source": "© OpenStreetMap contributors"},
            "geometry": {"type": "LineString", "coordinates": [ll(*pt) for pt in data["bank"]]},
        }
    )
    geo["features"] = [f for f in geo["features"] if f["properties"].get("kind") != "walking"]
    geo["name"] = "汉口漫游 · 高德地标 · © OpenStreetMap contributors"
    save("hankou.geojson", geo, indent=None)
    cfg = {
        "title": "汉口漫游",
        "subtitle": "HANKOU WALK",
        "data": "hankou.geojson",
        "center": ll(620, 600),
        "center_y": 600,
        "north": data["meta"]["north"],
        "scale": data["meta"]["scale"],
        "artwork": "hankou",
        "source_note": "点位取自高德地图。",
        "locator": "wuhan",
        "street_labels": [
            ["京汉大道", 487, 302, 16, 4.5],
            ["中山大道", 269, 591, 16.9, 4.5],
            ["沿江大道", 527, 892, 16.7, 4.5],
            ["江汉路步行街", 228, 363, 16, 4.5, "江汉路"],
            ["大智路", 664, 445, 15.6, 3.6],
            ["南京路", 335, 614, 15.4, 3.6],
            ["一元路", 1062, 718, 14.9, 3.8],
            ["鄱阳街", 284, 755, 14.6, 3.6],
            ["洞庭街", 420, 817, 14.5, 4],
            ["胜利街", 925, 654, 14.6, 3.9],
            ["车站路", 900, 472, 13.6, 2.6],
            ["解放南路", 729, 241, 13.3, 3.4],
        ],
    }
    save("hankou.json", cfg)


if __name__ == "__main__":
    DEST.mkdir(parents=True, exist_ok=True)
    illustrations()
    dataset()
