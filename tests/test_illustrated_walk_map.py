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
        feature("Point", [-3.1, 52.0], "landmark", name="A & B", stop_no=1, caption=True, icon="cafe"),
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
            link("", [(320, 500), (330, 534), (320, 550), (320, 500)], highway="pedestrian", area="yes"),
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
        self.assertEqual(
            (qa["stop_count"], qa["metro_count"], qa["leg_count"], qa["street_count"]), (10, 3, 9, 67)
        )
        self.assertEqual((qa["walking_m"], qa["caption_count"]), (5668, 5))
        self.assertAlmostEqual(qa["paper_bar_mm"], 500000 / 12000, places=5)
        self.assertAlmostEqual(qa["north_deg"], 54.874743, places=5)
        cache = read(ROOT / "works" / "01-walking" / "hankou-illustrated" / "data" / "hankou-a4.json")
        for j, p in enumerate(cache["stops"], 1):
            c = art.find(f".//*[@id='stop-{j}']/{{*}}circle")
            self.assertLess(hypot(float(c.get("cx")) - p["xy"][0], float(c.get("cy")) - p["xy"][1]), 0.1)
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
        self.assertIsNone(qa["walking_m"])
        self.assertIn("Street <2>", "".join(ET.fromstring(svg).itertext()))
        a, b = qa["points"]
        x = (b["xy"][0] - a["xy"][0]) * DX
        y = (b["xy"][1] - a["xy"][1]) * DY
        self.assertAlmostEqual(degrees(atan2(x, -y)), 75, places=3)
        self.assertAlmostEqual(
            hypot(x, y) * qa["scale"] / 1000, GEO.inv(*a["coordinates"], *b["coordinates"])[2], places=2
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
        route = {"legs": [{"from": "A", "to": "B", "coords_wgs84": [a, b], "distance_m": 440}]}
        features = amap_features(pois, route)
        self.assertEqual(features[0]["properties"]["name"], "A")
        self.assertLess(GEO.inv(*features[0]["geometry"]["coordinates"], *a)[2], 0.001)
        self.assertEqual(features[-1]["geometry"]["coordinates"], [a, b])
        route["legs"][0].update(to="C")
        with self.assertRaises(ValueError):
            amap_features(pois, route)

    def test_incomplete_mileage(self):
        cfg, data = sample()
        del next(p["properties"] for p in data["features"] if p["properties"]["kind"] == "walking")[
            "distance_m"
        ]
        self.assertIsNone(draw(cfg, data)[1]["walking_m"])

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
                {"walk.svg", "walk.html", "walk.geojson", "qa.json"},
            )
            self.assertEqual(len(read(base / "out" / "walk.geojson")["features"]), 2)

    @unittest.skipUnless(
        os.environ.get("PRINT_QA") == "1", "Set PRINT_QA=1 for Chromium print and interaction checks"
    )
    def test_print_and_offline_viewer(self):
        from PIL import Image
        from print_map import launch, sync_playwright

        with TemporaryDirectory() as tmp, sync_playwright() as pw:
            # Use a new process for the renderer, leaving this Playwright context for the viewer.
            import subprocess

            out = Path(tmp)
            subprocess.run(
                [
                    sys.executable,
                    "-X",
                    "utf8",
                    str(KIT / "scripts" / "draw.py"),
                    "--demo",
                    "--out",
                    str(out),
                    "--print",
                ],
                check=True,
            )
            qa = read(out / "qa.json")
            self.assertAlmostEqual(qa["print"]["bar_mm"], 41.6667, places=2)
            with Image.open(out / "walk.png") as im:
                self.assertEqual(im.size, (2480, 3508))
                self.assertAlmostEqual(im.info["dpi"][0], 300, places=2)
            browser = launch(pw)
            try:
                for name in ("demo", "custom"):
                    if name == "custom":
                        cfg, data = custom()
                        write(out / "test.json", cfg)
                        write(out / "test.geojson", data)
                        build(out / "test.json", out / "custom")
                        out = out / "custom"
                    page = browser.new_page(viewport={"width": 1240, "height": 1754}, offline=True)
                    page.set_default_timeout(4000)
                    errors = []
                    page.on("pageerror", lambda err, target=errors: target.append(str(err)))
                    page.goto((out / "walk.html").as_uri())
                    if name == "demo":
                        page.locator("#wordmark").click()
                        self.assertTrue(page.locator("#walk").is_visible())
                        self.assertTrue(page.locator("#key-routed").is_visible())
                        page.locator("#city-locator").press("Enter")
                        self.assertTrue(page.locator("dialog").is_visible())
                        self.assertGreater(page.locator("dialog use").bounding_box()["width"], 100)
                        page.keyboard.press("Escape")
                        self.assertTrue(page.locator("dialog").is_hidden())
                        self.assertTrue(page.locator("#walk").is_visible())
                    for i in range(1, 11 if name == "demo" else 3):
                        page.locator(f"#index-{i}").click()
                        self.assertEqual(
                            page.locator(f"#stop-{i}").get_attribute("aria-pressed"), "true"
                        )
                        page.locator(f"#stop-{i}").press("Enter")
                        self.assertEqual(page.locator(".on").count(), 0)
                    page.keyboard.press("Escape")
                    self.assertTrue(page.locator("#walk").is_hidden())
                    self.assertFalse(errors)
                    page.close()
            finally:
                browser.close()


if __name__ == "__main__":
    unittest.main()
