"""Exercise the standalone skill with no API requests or city-wide OSM files."""

import os
import sys
import unittest
from math import atan2, degrees, hypot
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "skills" / "illustrated-walk-map"
sys.path.insert(0, str(KIT / "scripts"))
from cartography import DX, DY, GEO, Projection, project, read, write
from coordinates import wgs84_to_gcj02
from draw import build, draw, water_surfaces
from network import inspect_ends, junction_patches, streets
from prepare import amap_features, feature


def sample():
    cfg = read(KIT / "assets" / "hankou.json")
    return cfg, read(KIT / "assets" / cfg["data"])


def custom():
    f = [
        feature(
            "Point", [-3.1, 52.0], "landmark", name="A & B", stop_no=1, caption=True, icon="cafe"
        ),
        feature("Point", [-3.1, 52.01], "landmark", name="Street <2>", stop_no=2, icon="villa"),
        feature("LineString", [[-3.1, 51.999], [-3.1, 52.011]], "street", name="Park Road"),
    ]
    return {"title": "Other Town", "data": "test.geojson", "north": 75}, {
        "type": "FeatureCollection",
        "features": f,
    }


class MapTests(unittest.TestCase):
    def test_shared_water_edges_disappear_but_islands_survive(self):
        from shapely.geometry import Polygon

        def box_at(x, y, side):
            return [(x, y), (x + side, y), (x + side, y + side), (x, y + side), (x, y)]

        water = [
            {"xy": [box_at(0, 0, 10), box_at(2, 2, 3)]},
            {"xy": [box_at(10, 0, 10)]},
            {"xy": [box_at(21, 0, 10)]},
        ]
        result = [Polygon(rings[0], rings[1:]) for rings in water_surfaces(water)]
        self.assertEqual(sorted(poly.area for poly in result), [100, 191])
        self.assertEqual(sum(len(poly.interiors) for poly in result), 1)

    def test_junction_outside_nominal_crop_and_shared_sidewalk(self):
        pg = Projection({"center": [118.78, 32.02], "scale": 3000}, [(118.78, 32.02)])

        def link(name, pts, **props):
            return feature("LineString", [pg.inverse(*p) for p in pts], "street", name=name, **props)

        src = [
            link("East", [(320, 500), (1185, 390)], highway="pedestrian"),
            link("North", [(1120, 220), (1185, 390), (1230, 600)], highway="tertiary"),
            link("West", [(300, 650), (320, 550)], highway="residential"),
            link("", [(320, 500), (323, 523), (320, 550)], highway="footway"),
            link("", [(320, 500), (335, 509), (320, 550)], highway="service", access="private"),
            link(
                "", [(320, 500), (330, 534), (320, 550), (320, 500)], highway="pedestrian", area="yes"
            ),
        ]
        result = list(streets(src, pg, ["East", "North", "West"]))
        self.assertEqual(len(result), 4)
        a, b, _, connector = [f["geometry"]["coordinates"] for f in result]
        self.assertIn(a[-1], b)
        self.assertAlmostEqual(pg.xy(a[-1])[0], 1185, places=2)
        self.assertEqual(a[0], connector[0])
        self.assertEqual(len(connector), 3)

    def test_gap_is_reported_without_guessing_a_connector(self):
        roads = [
            {"kind": "street", "name": "A", "width": 10, "xy": [(0, 200), (300, 200)]},
            {"kind": "street", "name": "B", "width": 10, "xy": [(321, 200), (500, 200)]},
        ]
        issues = inspect_ends(roads)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["visual_gap_units"], 11)
        self.assertEqual(roads[0]["xy"][-1], (300, 200))

    def test_citywide_points_suggest_districts_without_moving_them(self):
        cfg, data = custom()
        data["features"][1]["geometry"]["coordinates"] = [-3.1, 52.06]
        _, qa = draw(cfg, data)
        self.assertGreater(qa["scale"], 15000)
        self.assertEqual(qa["suggested_districts"], [[1], [2]])
        self.assertEqual(qa["points"][1]["coordinates"], (-3.1, 52.06))
        cfg, data = sample()
        self.assertNotIn("scope_note", draw(cfg, data)[1])

    def test_tiny_closed_junction_versus_traffic_island(self):
        square = [(0, 0), (13, 0), (13, 13), (0, 13), (0, 0)]
        ring = {"kind": "street", "width": 10, "xy": square}
        self.assertEqual(junction_patches([ring]), [])
        parts = [dict(ring, xy=square[i : i + 2]) for i in range(4)]
        self.assertEqual(len(junction_patches(parts)), 1)
        self.assertEqual(junction_patches(parts[:3]), [])

    def test_neighbourhood_art_and_scale(self):
        cfg, data = custom()
        data["features"][1]["geometry"]["coordinates"] = [-3.1, 52.003]
        data["features"][0]["properties"].update(icon="hall", sign="江南")
        cfg.update(scale=3000, legend=[["huafang", "画舫", "Painted boat"]])
        svg, report = draw(cfg, data)
        self.assertIn("江南", svg)
        self.assertNotIn("{{sign}}", svg)
        self.assertEqual(report["sheet_width_m"], 630)
        self.assertEqual(report["bar_m"], 100)
        self.assertAlmostEqual(report["paper_bar_mm"], 100 / 3, places=5)

    def test_published_hankou_geometry(self):
        cfg, data = sample()
        svg, qa = draw(cfg, data)
        art = ET.fromstring(svg)
        self.assertEqual((qa["stop_count"], qa["metro_count"], qa["street_count"]), (10, 3, 67))
        self.assertEqual(qa["caption_count"], 5)
        self.assertNotIn("walking_m", qa)
        self.assertNotIn(" km", svg)
        self.assertAlmostEqual(qa["paper_bar_mm"], 500000 / 12000, places=5)
        self.assertAlmostEqual(qa["north_deg"], 54.874743, places=5)
        cache = read(ROOT / "works" / "01-walking" / "hankou-illustrated" / "data" / "hankou-a4.json")
        for j, p in enumerate(cache["stops"], 1):
            c = art.find(f".//*[@id='stop-{j}']/{{*}}circle")
            self.assertLess(
                hypot(float(c.get("cx")) - p["xy"][0], float(c.get("cy")) - p["xy"][1]), 0.1
            )
        for sign in art.findall('.//*[@class="caption"]'):
            i = int(sign.get("data-point"))
            x, y = qa["points"][i]["xy"]
            a, b = map(float, sign.get("transform").split(")")[0].split("(")[1].split())
            self.assertAlmostEqual(a, x, places=2)
            self.assertAlmostEqual((b - y - (20.8 if i < 10 else 15.9 * 1.12)) * DY, 1, places=3)
        self.assertNotIn("<image", svg)

    def test_new_town_uses_true_north_and_no_phantom_route(self):
        cfg, data = custom()
        svg, qa = draw(cfg, data)
        self.assertNotIn("汉口", svg)
        self.assertNotIn('id="walk"', svg)
        self.assertNotIn("walking_m", qa)
        self.assertIn("Street <2>", "".join(ET.fromstring(svg).itertext()))
        a, b = qa["points"]
        x = (b["xy"][0] - a["xy"][0]) * DX
        y = (b["xy"][1] - a["xy"][1]) * DY
        self.assertAlmostEqual(degrees(atan2(x, -y)), 75, places=3)
        self.assertAlmostEqual(
            hypot(x, y) * qa["scale"] / 1000,
            GEO.inv(*a["coordinates"], *b["coordinates"])[2],
            places=2,
        )

    def test_amap_order_and_coordinate_system(self):
        a, b = (114.29, 30.58), (114.291, 30.583)
        u, v = wgs84_to_gcj02(*a)
        pois = {
            "pois": [
                {"input_name": "B", "lng_wgs84": b[0], "lat_wgs84": b[1]},
                {"input_name": "A", "lng_gcj02": u, "lat_gcj02": v},
            ]
        }
        features = amap_features(pois)
        self.assertEqual([p["properties"]["name"] for p in features], ["B", "A"])
        self.assertLess(GEO.inv(*features[1]["geometry"]["coordinates"], *a)[2], 0.001)
        self.assertTrue(all(p["geometry"]["type"] == "Point" for p in features))
        with self.assertRaises(ValueError):
            amap_features({"pois": pois["pois"] * 2})

    def test_legacy_linework_does_not_change_static_map(self):
        cfg, data = sample()
        before = draw(cfg, data)
        data["features"].append(feature("LineString", [[1, 2], [3, 4]], "walking", distance_m=999))
        self.assertEqual(before, draw(cfg, data))

    def test_wuhan_assets_with_and_without_a_verified_sign(self):
        from art import ICONS, icon

        names = [k for k in ICONS if k.startswith("wh-")]
        self.assertGreaterEqual(len(names), 17)
        for key in names:
            self.assertEqual(len(ICONS[key].get("data-box").split()), 3)
            xml = icon(key, 10, 20)
            ET.fromstring(xml)
            self.assertNotIn("{{sign}}", xml)
            self.assertNotIn("Thanks Nature", xml)
        self.assertIn("A &amp; B", icon("wh-florist", 0, 0, sign="A & B"))
        cfg, data = custom()
        data["features"][1]["properties"].update(icon="wh-florist", sign="花店")
        self.assertIn("花店", draw(cfg, data)[0])

    def test_shared_art_has_no_duplicate_geometry_or_sign_leaks(self):
        cfg, data = custom()
        cfg["decorations"] = [["tree", 220, 300], ["tree", 360, 850, 1.3, 18]]
        for f, name in zip(data["features"], ["第一家", "第二家"]):
            f["properties"].update(icon="wh-florist", sign=name)
        svg = draw(cfg, data)[0]
        tree = ET.fromstring(svg)
        refs = [n.get("{http://www.w3.org/1999/xlink}href") for n in tree.findall(".//{*}use")]
        trees = [r for r in refs if r.startswith("#symbol-tree-")]
        self.assertEqual(len(trees), 2)
        self.assertEqual(len(set(trees)), 1)
        self.assertEqual(len(set(r for r in refs if r.startswith("#symbol-wh-florist-"))), 2)
        self.assertTrue(all(tree.find(f'.//*[@id="{r[1:]}"]') is not None for r in refs))
        self.assertIn("第一家", svg)
        self.assertIn("第二家", svg)

    def test_replaceable_city_facades_and_local_svg(self):
        from art import Symbols
        from facades import STYLES, make

        cfg, data = custom()
        cfg.update(
            facades={
                "facade-north": {
                    "base": "stripe-shop",
                    "palette": "plum",
                    "roof": "steps",
                    "floors": 3,
                    "bays": 4,
                }
            },
            icon_files={"local-arch": "door.svg"},
        )
        data["features"][0]["properties"].update(icon="facade-north", sign="A & B")
        data["features"][1]["properties"].update(icon="local-arch")
        for key in STYLES:
            el = ET.fromstring(make(key))
            self.assertEqual(el.get("id"), key)
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            file = base / "door.svg"
            file.write_text(
                '<svg viewBox="0 0 80 60"><path fill="#ab3500" d="M0 60V20L40 0L80 20V60Z"/></svg>',
                encoding="utf8",
            )
            svg, qa = draw(cfg, data, base=base)
            self.assertIn("A &amp; B", svg)
            self.assertIn("#ab3500", svg)
            self.assertNotIn("武汉", svg)
            self.assertNotIn("{{sign}}", svg)
            self.assertNotIn("facade-north", Symbols().library)
            file.write_text(
                '<svg viewBox="0 0 10 10"><script>throw 1</script></svg>', encoding="utf8"
            )
            with self.assertRaises(ValueError):
                draw(cfg, data, base=base)
        with self.assertRaises(ValueError):
            make("sample", dict(base="arcade", bays=0))

    def test_batch_never_overwrites_local_art(self):
        from facades import batch, STYLES

        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertEqual(batch({k: {} for k in STYLES}, folder), 12)
            self.assertEqual(len(list(folder.glob("*.svg"))), 12)
            with self.assertRaises(FileExistsError):
                batch({"new-house": {"base": "mill"}, "arcade": {}}, folder)
            self.assertFalse((folder / "new-house.svg").exists())
            with self.assertRaises(ValueError):
                batch({"../other": {"base": "mill"}}, folder)
            self.assertEqual(
                batch({"river-library": {"base": "arcade", "sign": "Library"}}, folder), 1
            )
            self.assertIn("Library", (folder / "river-library.svg").read_text(encoding="utf8"))

    def test_standalone_building_custom_options(self):
        import subprocess

        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            write(
                base / "parts.json",
                dict(roof="mansard", front="arcade", floors=2, bays=5, palette="blue"),
            )
            art = base / "shop.svg"
            subprocess.run(
                [
                    sys.executable,
                    "-X",
                    "utf8",
                    str(KIT / "scripts/facades.py"),
                    "--base",
                    "small-shop",
                    "--options",
                    str(base / "parts.json"),
                    "--sign",
                    "A & B",
                    "--out",
                    str(art),
                ],
                cwd=base,
                check=True,
            )
            svg = ET.parse(art).getroot()
            self.assertEqual(svg.find(".//{*}text").text, "A & B")
            self.assertIn("#7FABB5", art.read_text(encoding="utf8"))
            self.assertIsNone(svg.find(".//{*}image"))

    def test_collect_offline_keeps_place_and_door_separate(self):
        from collect import candidates, convert_osm

        row = dict(
            id="shop",
            name="小店",
            location="114.31,30.61",
            navi={"entr_location": "114.3104,30.6102"},
        )
        items = candidates([row, row])
        self.assertEqual(len(items), 1)
        p = items[0]
        self.assertTrue(p["properties"]["source_review_flag"])
        self.assertNotEqual(p["geometry"]["coordinates"], p["properties"]["entrance_wgs84"])
        self.assertLess(
            GEO.inv(*wgs84_to_gcj02(*p["geometry"]["coordinates"]), 114.31, 30.61)[2], 0.02
        )
        road = dict(
            type="way",
            id=32,
            tags={"name": "街", "highway": "secondary"},
            geometry=[dict(lon=114, lat=30), dict(lon=114.001, lat=30)],
        )
        streets, other = convert_osm(dict(elements=[road]))
        self.assertEqual(streets[0]["properties"]["osm_id"], "way/32")
        self.assertEqual(other, [])

    def test_out_of_frame_or_repeat_number(self):
        cfg, data = custom()
        with self.assertRaises(ValueError):
            project(dict(cfg, scale=100), data)
        data["features"][1]["properties"]["stop_no"] = 1
        with self.assertRaises(ValueError):
            project(cfg, data)

    def test_warnings_are_never_fixed_by_relocating_a_pin(self):
        cfg, data = custom()
        data["features"].append(
            feature(
                "Polygon",
                [[[-3.11, 51.99], [-3.09, 51.99], [-3.09, 52.002], [-3.11, 52.002], [-3.11, 51.99]]],
                "water",
            )
        )
        _, qa = draw(cfg, data)
        self.assertTrue(any("water" in x for x in qa["warnings"]))
        self.assertEqual(qa["points"][0]["coordinates"], (-3.1, 52.0))

    def test_standalone_output_contract(self):
        cfg, data = custom()
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            write(base / "test.json", cfg)
            write(base / "test.geojson", data)
            build(base / "test.json", base / "out")
            self.assertEqual(
                {p.name for p in (base / "out").iterdir()},
                {"walk.svg", "qa.json"},
            )
            self.assertEqual(len(read(base / "out" / "qa.json")["points"]), 2)

    @unittest.skipUnless(os.environ.get("PRINT_QA") == "1", "Set PRINT_QA=1 for static print checks")
    def test_static_print(self):
        from PIL import Image
        from plate import build_edition

        with TemporaryDirectory() as tmp:
            for k, length in (
                ("hankou", 500000 / 12000),
                ("wuchang", 300000 / 7000),
                ("shanhaiguan", 37.5),
            ):
                out = Path(tmp) / k
                qa = (
                    build(KIT / "assets/hankou.json", out, True)
                    if k == "hankou"
                    else build_edition(k, out, True)
                )
                self.assertEqual(
                    {p.name for p in out.iterdir()},
                    {"qa.json", "walk.svg", "walk.png", "preview.png", "walk_A4.pdf"},
                )
                self.assertAlmostEqual(qa["print"]["bar_mm"], length, places=2)
                self.assertEqual(qa["print"]["embedded_raster_images"], 0)
                self.assertEqual(qa["print"]["mm"], [210, 297])
                self.assertEqual(qa["print"]["pages"], 1)
                with Image.open(out / "walk.png") as im:
                    self.assertEqual(im.size, (2480, 3508))
                    self.assertAlmostEqual(im.info["dpi"][0], 300, places=2)


if __name__ == "__main__":
    unittest.main()
