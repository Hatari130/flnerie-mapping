"""Render the pure GIS map layer for Flânerie Mapping (real road/AOI whole blocks + AMap walking route + Songti labels)."""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import numpy as np
from pyproj import Geod, Transformer
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from geo_utils import build_road_bounded_district, extend_road_along_axis


def pick_font(candidates: list[str], fallback: str = r"C:\Windows\Fonts\msyh.ttc") -> str:
    for p in candidates:
        if os.path.exists(p):
            return p
    return fallback


def main() -> None:
    parser = argparse.ArgumentParser(description="Render pure Risograph GIS map layer from a work config.json.")
    parser.add_argument("--config", required=True, help="Path to work config.json")
    parser.add_argument("--osm-dir", required=True, help="Directory containing roads.geojson, water_poly.geojson, green_poly.geojson, railways.geojson")
    args = parser.parse_args()

    cfg_path = Path(args.config).resolve()
    work_dir = cfg_path.parent
    osm_dir = Path(args.osm_dir).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))

    usr_fonts = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts")
    font_en = FontProperties(fname=pick_font([r"C:\Windows\Fonts\Artifakt Element Bold.ttf", r"C:\Windows\Fonts\bahnschrift.ttf"]))
    font_zh = FontProperties(fname=pick_font([
        os.path.join(usr_fonts, "SourceHanSerifSC-Bold.otf"),
        os.path.join(usr_fonts, "SourceHanSerifSC-SemiBold.otf"),
    ]))

    amap_data = json.loads((work_dir / cfg["files"]["pois_json"]).read_text(encoding="utf-8"))
    poi_by_name = {p["input_name"]: p for p in amap_data["pois"]}
    amap_pois = [poi_by_name[s.get("amap_query") or s["name"]] for s in cfg["stops"]]
    amap_metros = amap_data.get("metros", [])
    walk_data = json.loads((work_dir / cfg["files"]["walking_route_json"]).read_text(encoding="utf-8"))

    utm_epsg = cfg["map"]["utm_epsg"]
    t_to_utm = Transformer.from_crs("EPSG:4326", utm_epsg, always_xy=True)
    t_to_ll = Transformer.from_crs(utm_epsg, "EPSG:4326", always_xy=True)

    cx, cy = t_to_utm.transform(*cfg["map"]["center_wgs84"])
    map_w_px, map_h_px = cfg["layout"]["map_px"]
    span_y = float(cfg["map"]["span_y_m"])
    span_x = span_y * (map_w_px / map_h_px)
    xmin, xmax = cx - span_x / 2.0, cx + span_x / 2.0
    ymin, ymax = cy - span_y / 2.0, cy + span_y / 2.0
    clip_box = box(xmin, ymin, xmax, ymax)

    # Exact geodesic width verification for print scalebar
    lon_w, lat_c = t_to_ll.transform(xmin, cy)
    lon_e, _ = t_to_ll.transform(xmax, cy)
    _, _, true_w_m = Geod(ellps="WGS84").inv(lon_w, lat_c, lon_e, lat_c)
    a4_map_mm = (map_w_px / 1240.0) * 210.0
    true_scale = round(true_w_m / (a4_map_mm / 1000.0))
    scalebar_m = int(cfg["map"].get("scalebar_m", 500))
    scalebar_px = round(scalebar_m / true_w_m * map_w_px)

    roads = gpd.clip(gpd.read_file(osm_dir / "roads.geojson").to_crs(utm_epsg), clip_box)
    water = gpd.read_file(osm_dir / "water_poly.geojson").to_crs(utm_epsg)
    water["geometry"] = water.geometry.make_valid()
    water = gpd.clip(water, clip_box)
    green = gpd.read_file(osm_dir / "green_poly.geojson").to_crs(utm_epsg)
    green["geometry"] = green.geometry.make_valid()
    green = gpd.clip(green, clip_box)
    rails = gpd.clip(gpd.read_file(osm_dir / "railways.geojson").to_crs(utm_epsg), clip_box)

    water["area"] = water.geometry.area
    w_major = water[water["area"] >= 150000]
    w_ponds = water[water["area"] < 150000]
    major_water_u = w_major.geometry.union_all() if len(w_major) > 0 else Polygon()
    water_u = water.geometry.union_all() if len(water) > 0 else Polygon()
    green_u = green.geometry.union_all() if len(green) > 0 else Polygon()

    # Build real focal boundary (either external AOI vector file or real road enclosure!)
    bcfg = cfg["boundary"]
    if bcfg["mode"] == "aoi_file":
        aoi_gdf = gpd.read_file(work_dir / bcfg["aoi_path"]).to_crs(utm_epsg)
        real_district = aoi_gdf.geometry.union_all()
    else:
        barriers = []
        for road_spec in bcfg["bounding_roads"]:
            geoms = []
            for kw in road_spec["keywords"]:
                src_gdf = rails if road_spec.get("source") == "railways" else roads
                sub = src_gdf[src_gdf["name"].fillna("").str.contains(kw)]
                if len(sub) > 0:
                    geoms.append(sub.geometry.union_all())
            if geoms:
                barriers.append(extend_road_along_axis(unary_union(geoms), ext_m=float(road_spec.get("extend_m", 450))).buffer(16))
        if bcfg.get("include_major_water", True) and not major_water_u.is_empty:
            barriers.append(major_water_u.buffer(12))
        seed_poi = poi_by_name[bcfg["seed_poi"]]
        seed_pt = Point(*t_to_utm.transform(seed_poi["lng_wgs84"], seed_poi["lat_wgs84"]))
        real_district = build_road_bounded_district(clip_box, barriers, seed_pt)

    # Carve ALL whole urban blocks cleanly (zero blocks ever sliced!)
    width_map = {"trunk": 14.5, "primary": 12.5, "secondary": 10.0, "tertiary": 7.8, "residential": 5.2, "unclassified": 5.2, "living_street": 4.4, "pedestrian": 5.0}
    road_buffers = [
        row.geometry.buffer(width_map[str(row.get("highway", ""))], cap_style=2, join_style=2)
        for _, row in roads.iterrows()
        if str(row.get("highway", "")) in width_map and row.geometry is not None and not row.geometry.is_empty
    ]
    roads_u = unary_union(road_buffers) if road_buffers else Polygon()
    all_blocks_geom = clip_box.difference(water_u.buffer(12)).difference(roads_u)
    all_blocks = [all_blocks_geom] if all_blocks_geom.geom_type == "Polygon" else (
        [g for g in all_blocks_geom.geoms if g.area >= 480] if all_blocks_geom.geom_type == "MultiPolygon" else []
    )

    solid_blocks, stipple_blocks, ctx_blocks = [], [], []
    for b in all_blocks:
        if real_district.buffer(22).contains(b.representative_point()):
            ir = (b.intersection(green_u).area / b.area) if (not green_u.is_empty and b.area > 0) else 0
            (stipple_blocks if ir > 0.42 else solid_blocks).append(b)
        elif b.area >= 650:
            ctx_blocks.append(b)

    pal = cfg["palette"]
    paper_bg = pal["paper"]
    ink1 = pal["primary"]
    ink1_mid = pal["primary_mid"]
    ink1_tint = pal["primary_tint"]
    ink2 = pal["accent"]

    fig = plt.figure(figsize=(map_w_px / 100.0, map_h_px / 100.0), dpi=300, facecolor=paper_bg)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=paper_bg)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_aspect("equal")
    ax.axis("off")

    if ctx_blocks:
        gpd.GeoSeries(ctx_blocks, crs=utm_epsg).plot(ax=ax, facecolor=ink1_tint, edgecolor="#B8D4EC", linewidth=0.35, zorder=1)
    if "highway" in roads.columns:
        r_sub = roads[roads["highway"].isin(["tertiary", "residential", "unclassified"])]
        r_maj = roads[roads["highway"].isin(["secondary", "primary", "trunk", "motorway"])]
        if len(r_sub) > 0:
            r_sub.plot(ax=ax, color=ink1_mid, linewidth=0.45, alpha=0.55, zorder=1.6)
        if len(r_maj) > 0:
            r_maj.plot(ax=ax, color=paper_bg, linewidth=2.5, alpha=0.88, zorder=1.7)
            r_maj.plot(ax=ax, color="#5C98D1", linewidth=0.85, alpha=0.85, zorder=1.8)
    for rail_kw in cfg["map"].get("highlight_rails", []):
        if len(rails) > 0 and "name" in rails.columns:
            sub_r = rails[rails["name"].fillna("").str.contains(rail_kw)]
            if len(sub_r) > 0:
                sub_r.plot(ax=ax, color=ink1, linewidth=1.8, linestyle=(0, (4.5, 2.5)), alpha=0.90, zorder=3.8)
    if len(w_ponds) > 0:
        w_ponds.plot(ax=ax, facecolor="#A4C8E8", edgecolor="#5C98D1", linewidth=0.4, alpha=0.72, zorder=2.1)
    if not major_water_u.is_empty:
        gpd.GeoSeries([major_water_u], crs=utm_epsg).plot(ax=ax, facecolor=ink1, edgecolor="none", alpha=0.92, zorder=2.2)
        rng = np.random.default_rng(14)
        for _ in range(460):
            px, py = rng.uniform(xmin, xmax), rng.uniform(ymin, ymax)
            if major_water_u.contains(Point(px, py)):
                ang = math.radians(48 + rng.uniform(-5, 5))
                L = rng.uniform(50, 140)
                dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2
                ax.plot([px - dx, px + dx], [py - dy, py + dy], color=paper_bg, linewidth=rng.uniform(0.75, 1.45), alpha=0.70, zorder=2.5)
    if solid_blocks:
        gpd.GeoSeries(solid_blocks, crs=utm_epsg).plot(ax=ax, facecolor=ink1, edgecolor=paper_bg, linewidth=0.42, zorder=3.0)
    if stipple_blocks:
        gpd.GeoSeries(stipple_blocks, crs=utm_epsg).plot(ax=ax, facecolor=paper_bg, edgecolor=ink1, linewidth=0.9, hatch="....", zorder=3.2)

    # Optional ferry line
    if "ferry" in cfg["map"]:
        fc = cfg["map"]["ferry"]
        fg0 = t_to_utm.transform(*fc["from_wgs84"])
        fg1 = t_to_utm.transform(*fc["to_wgs84"])
        ax.plot([fg0[0], fg1[0]], [fg0[1], fg1[1]], color=paper_bg, linewidth=1.6, linestyle=(0, (4.5, 3)), alpha=0.95, zorder=6)
        ax.annotate("", xy=fg1, xytext=(fg0[0] * 0.3 + fg1[0] * 0.7, fg0[1] * 0.3 + fg1[1] * 0.7),
                    arrowprops=dict(arrowstyle="->", color=paper_bg, lw=1.6), zorder=6.5)
        ax.text(fg1[0] + 55, fg1[1] + 55, fc["label"], fontproperties=font_zh, fontsize=8.0, color=paper_bg, ha="left", va="bottom", zorder=8)

    # Street & river labels
    for lbl in cfg["map"].get("surrounding_labels", []):
        ux, uy = t_to_utm.transform(lbl["lon"], lbl["lat"])
        ax.text(ux, uy, lbl["text"], fontproperties=font_zh, fontsize=8.0, color=ink1, rotation=lbl["rot"],
                ha="center", va="center", zorder=7.2, bbox=dict(boxstyle="square,pad=0.12", facecolor=paper_bg, edgecolor="none", alpha=0.90))
    for lbl in cfg["map"].get("focal_labels", []):
        ux, uy = t_to_utm.transform(lbl["lon"], lbl["lat"])
        ax.text(ux, uy, lbl["text"], fontproperties=font_zh, fontsize=8.4, color=ink2, rotation=lbl["rot"],
                ha="center", va="center", zorder=7.5, bbox=dict(boxstyle="square,pad=0.12", facecolor=paper_bg, edgecolor="none", alpha=0.94))
    if "water_title" in cfg["map"]:
        wt = cfg["map"]["water_title"]
        rx_t, ry_t = t_to_utm.transform(wt["lon"], wt["lat"])
        ax.text(rx_t, ry_t, wt["zh"], fontproperties=font_zh, fontsize=15.0, color=paper_bg, rotation=wt["rot"], ha="center", va="center", alpha=0.94, zorder=7)
        ax.text(rx_t + 165, ry_t - 150, wt["en"], fontproperties=font_en, fontsize=8.5, color=paper_bg, rotation=wt["rot"], ha="center", va="center", alpha=0.85, zorder=7)

    # Metro badges
    metro_cfg = {m["amap_query"]: m for m in cfg.get("metros", [])}
    for m in amap_metros:
        mc = metro_cfg[m["input_name"]]
        mx, my = t_to_utm.transform(m["lng_wgs84"], m["lat_wgs84"])
        ax.scatter([mx], [my], s=260, marker="s", facecolor=ink1, edgecolor=paper_bg, linewidth=1.6, zorder=8.5)
        ax.text(mx, my, "M", fontproperties=font_en, fontsize=9.2, color=paper_bg, ha="center", va="center", zorder=9)
        ax.text(mx + mc["dx"], my + mc["dy"], mc["label"], fontproperties=font_zh, fontsize=10.2, color=ink1,
                ha=mc["ha"], va=mc["va"], zorder=9.2, bbox=dict(boxstyle="square,pad=0.22", facecolor=paper_bg, edgecolor=ink1, linewidth=0.95, alpha=0.97))

    # AMap real pedestrian route
    for leg in walk_data.get("legs", []):
        pts_u = [t_to_utm.transform(lo, la) for lo, la in leg["coords_wgs84"]]
        if len(pts_u) >= 2:
            xs, ys = [p[0] for p in pts_u], [p[1] for p in pts_u]
            ax.plot(xs, ys, color=paper_bg, linewidth=3.8, solid_capstyle="round", solid_joinstyle="round", alpha=0.88, zorder=7.8)
            ax.plot(xs, ys, color=ink2, linewidth=2.1, linestyle=(0, (3.2, 2.0)), dash_capstyle="round", alpha=0.96, zorder=8.0)

    # Numbered POI circles
    for idx, p in enumerate(amap_pois, 1):
        ux, uy = t_to_utm.transform(p["lng_wgs84"], p["lat_wgs84"])
        lbl = f"{idx:02d}"
        if idx == 1:
            ax.scatter([ux], [uy], s=275, facecolor=ink2, edgecolor=paper_bg, linewidth=1.85, zorder=10)
            ax.text(ux, uy, lbl, fontproperties=font_en, fontsize=8.3, color=paper_bg, ha="center", va="center", zorder=11)
        else:
            ax.scatter([ux], [uy], s=245, facecolor=paper_bg, edgecolor=ink2, linewidth=1.80, zorder=10)
            ax.text(ux, uy, lbl, fontproperties=font_en, fontsize=8.1, color=ink2, ha="center", va="center", zorder=11)

    # Corner directional pointers
    dp_x, dp_y = (xmax - xmin) * 0.022, (ymax - ymin) * 0.026
    corner_pos = {
        "tl": (xmin + dp_x, ymax - dp_y, "left", "top"),
        "tr": (xmax - dp_x, ymax - dp_y, "right", "top"),
        "bl": (xmin + dp_x, ymin + dp_y, "left", "bottom"),
        "br": (xmax - dp_x, ymin + dp_y, "right", "bottom"),
    }
    for ptr in cfg["map"].get("corner_pointers", []):
        px, py, ha, va = corner_pos[ptr["corner"]]
        ax.text(px, py, ptr["text"], fontproperties=font_zh, fontsize=7.8, color=ink1, ha=ha, va=va, zorder=12,
                bbox=dict(boxstyle="square,pad=0.22", facecolor=paper_bg, edgecolor=ink1, lw=0.75))

    out_dir = work_dir / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    pure_map = out_dir / "_pure_map.png"
    plt.savefig(pure_map, dpi=300, facecolor=paper_bg)
    plt.close(fig)

    meta = {
        "total_walk_km": round(walk_data["total_distance_m"] / 1000.0, 1),
        "true_width_m": round(true_w_m, 2),
        "true_scale": true_scale,
        "scalebar_m": scalebar_m,
        "scalebar_px": scalebar_px,
    }
    (out_dir / "_route_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Rendered pure map: {pure_map} | scale=1:{true_scale} | route={meta['total_walk_km']} km")


if __name__ == "__main__":
    main()
