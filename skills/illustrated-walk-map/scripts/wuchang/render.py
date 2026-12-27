"""Rebuild issue 03 from the bundled, public, offline inputs in an isolated process."""

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def render_sheet(out, show=False, printing=False):
    out = out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    os.environ["WUCHANG_BUILD_OUT"] = str(out)
    from audit import BASE, check
    from city_locator import load_context, render, standalone
    from compose import MAP_OFFSET, build
    from geo import D, dump, gll, load, rawcoords
    from layout import UNIT, anchors, legs, stops
    from report import report

    metrics = check()
    report()
    art = build(show)
    guide = load(out / "guide.json")
    template = (D / "guide.html").read_text(encoding="utf-8")
    places = json.dumps(guide, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = template.replace("@@SVG@@", art).replace("@@STOPS@@", places)
    (out / "walk.svg").write_text(art, encoding="utf-8")
    (out / "walk.html").write_text(html, encoding="utf-8")
    ctx = load_context("wuhan")
    inset, where = render(ctx, [gll(p) for leg in legs for p in rawcoords(leg)])
    assert inset in art
    (out / "locator.svg").write_text(standalone(ctx, inset), encoding="utf-8")

    points = load(BASE / "步行点位.geojson")["features"]
    lines = load(BASE / "高德步行路线.geojson")["features"]
    for i, feature in enumerate(points):
        props = feature["properties"]
        props["entry_type"] = props["kind"]
        props.update(kind="metro" if i in (0, 11) else "landmark", name_en=stops[i]["en"])
        if props["kind"] == "landmark":
            props["stop_no"] = i
        else:
            props["endpoint"] = "start" if i == 0 else "finish"
    for j, feature in enumerate(lines):
        props = feature["properties"]
        props.update(kind="walking", from_no=j, to_no=j + 1, distance_m=props["metres"])
    dump(out / "walk.geojson", {"type": "FeatureCollection", "features": points + lines})
    qa = {
        "stop_count": 10,
        "metro_count": 2,
        "leg_count": 11,
        "walking_m": metrics["metres"],
        "scale": metrics["scale_denominator"],
        "north_deg": metrics["rotation_from_true_north_deg"],
        "paper_bar_mm": 300000 / 7000,
        "bar_m": 300,
        "bar_center_x": 782 + 150 * UNIT,
        "locator": where,
        "checks": metrics,
        "route_visible": show,
        "warnings": [],
        "points": [
            {"name": t["zh"], "coordinates": gll(t["gcj"]), "xy": [x, y + MAP_OFFSET]}
            for t, (x, y) in zip(stops, anchors)
        ],
    }
    if printing:
        from print_map import export

        qa["print"] = export(out, qa)
    dump(out / "qa.json", qa)
    print("Wuchang · 10 stops, 2 metro exits, 11 legs · 1:7,000 · 2,727 m")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--show-route", action="store_true")
    parser.add_argument("--print", action="store_true", dest="printing")
    args = parser.parse_args()
    render_sheet(args.out, args.show_route, args.printing)
