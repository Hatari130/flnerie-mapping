"""Static Wuhan editions, city context and historic archive checks."""

import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "skills/illustrated-walk-map"
WORK = ROOT / "works/01-walking/wuchang-tanhualin/outputs"
sys.path.insert(0, str(KIT / "scripts"))
from cartography import read
from city_locator import load_context, render
from draw import draw


def context_checks(test, svg):
    tree = ET.fromstring(svg)
    marker = tree.find('.//*[@id="locator-focus"]')
    test.assertIsNotNone(marker)
    test.assertEqual([c.tag.split("}")[-1] for c in marker], ["circle", "circle"])
    test.assertEqual(marker[-1].get("fill"), "#D95330")
    test.assertLess(float(marker[-1].get("r")), float(marker[0].get("r")))
    group = tree.find('.//*[@data-north="0"]')
    test.assertIsNotNone(group)
    test.assertNotIn("昙华林", "".join(group.itertext()))
    test.assertEqual([r.get("fill") for r in group.findall("./{*}rect")], ["none"])
    test.assertIsNone(group.find(".//*[@data-stop]"))
    return [float(marker.get(k)) for k in ("data-lon", "data-lat")]


class WalkTests(unittest.TestCase):
    def test_portable_recipe_and_archive(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            kit = root / "single"
            shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns("__pycache__"))
            out = root / "walk"
            subprocess.run(
                [
                    sys.executable,
                    "-X",
                    "utf8",
                    str(kit / "scripts/draw.py"),
                    "--demo-wuchang",
                    "--out",
                    str(out),
                ],
                cwd=root,
                check=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
                env={
                    k: v
                    for k, v in os.environ.items()
                    if k not in ("AMAP_KEY", "MAP_CONFIG", "PYTHONPATH")
                },
            )
            qa = read(out / "qa.json")
            self.assertEqual((qa["stop_count"], qa["metro_count"]), (10, 2))
            self.assertEqual(qa["scale"], 7000)
            self.assertAlmostEqual(qa["paper_bar_mm"], 300000 / 7000)
            self.assertEqual({f.name for f in out.iterdir()}, {"walk.svg", "qa.json"})
            src = (out / "walk.svg").read_text(encoding="utf8")
            ref = (WORK / "tanhualin.svg").read_text(encoding="utf8")
            self.assertEqual(context_checks(self, src), qa["locator"]["center_wgs84"])
            tree = ET.fromstring(src)
            self.assertEqual(len(tree.findall('.//*[@id="title-zh"]//{*}path')), 7)
            old = ET.fromstring(ref)
            for pin in old.findall('.//*[@class="pin"]'):
                found = tree.find(f'.//*[@id="{pin.get("id")}"]')
                for attr in ("data-x", "data-y", "data-lon", "data-lat"):
                    self.assertEqual(pin.get(attr), found.get(attr))
            self.check_static(src, qa)

    def check_static(self, svg, qa):
        tree = ET.fromstring(svg)
        self.assertFalse(tree.findall(".//{*}image"))
        self.assertEqual(len(tree.findall('.//*[@class="pin"]')), 12)
        self.assertEqual(len(tree.findall('.//*[@class="index"]')), 10)
        self.assertFalse(tree.findall(".//*[@data-leg]"))
        self.assertIsNone(tree.find('.//*[@id="walk"]'))
        self.assertIsNone(tree.find('.//*[@id="key-routed"]'))
        self.assertNotIn("walking_m", qa)
        self.assertNotIn(" km", svg)
        key = "".join(tree.find('.//*[@id="map-key"]').itertext())
        self.assertFalse(
            any(s in key for s in ("咖啡", "主街", "支路", "豆皮", "Start", "Finish", "步行"))
        )
        pins = [p["coordinates"] for p in qa["points"] if p["kind"] == "landmark"]
        self.assertEqual(
            context_checks(self, svg), render(load_context("wuhan"), pins)[1]["center_wgs84"]
        )

    def test_shanhaiguan_and_wuchang_are_independent(self):
        from plate import build_edition

        with TemporaryDirectory() as tmp:
            for k in ("wuchang", "shanhaiguan", "wuchang"):
                dest = Path(tmp) / k
                qa = build_edition(k, dest)
                svg = (dest / "walk.svg").read_text(encoding="utf8")
                self.check_static(svg, qa)
                self.assertIn("毛氏汽水包" if k == "shanhaiguan" else "崇真堂", svg)
                self.assertNotIn("毛氏汽水包" if k == "wuchang" else "崇真堂", svg)
                self.assertNotIn("{{sign}}", svg)
                self.assertEqual(qa["metro_count"], 1 if k == "shanhaiguan" else 2)
                self.assertFalse(qa["warnings"])

    def test_metro_does_not_shift_locator_or_numbering(self):
        data = read(WORK / "walk.geojson")
        cfg = dict(
            north=-28,
            center=[114.3038, 30.55245],
            center_y=604,
            scale=7000,
            title="武昌测试",
            locator="wuhan",
        )
        svg, qa = draw(cfg, data)
        self.assertNotIn("walking_m", qa)
        self.assertEqual(qa["stop_count"], 10)
        self.assertEqual(qa["metro_count"], 2)
        self.assertIn('id="key-metro-0"', svg)
        self.assertIn('id="key-metro-1"', svg)
        data["features"] = [f for f in data["features"] if f["properties"]["kind"] == "landmark"]
        simple, qa = draw(cfg, data)
        self.assertEqual(context_checks(self, svg), context_checks(self, simple))
        self.assertNotIn("key-metro-", simple)

    def test_marker_tracks_walk_and_north_is_independent(self):
        cfg = read(KIT / "assets/hankou.json")
        data = read(KIT / "assets/hankou.geojson")
        svg, qa = draw(cfg, data)
        centre = context_checks(self, svg)
        self.assertGreater(centre[1], 30.58)
        self.assertEqual(qa["locator"]["omitted_labels"], [])
        self.assertEqual(qa["locator"]["north_deg"], 0)
        self.assertNotEqual(qa["north_deg"], 0)
        self.assertIn("汉口", "".join(ET.fromstring(svg).find('.//*[@data-north="0"]').itertext()))
        # An unrelated city must not silently fall back to a red dot at the edge of Wuhan.
        with self.assertRaises(ValueError):
            render(load_context("wuhan"), [(118.79, 32.02)])

    def test_decorations_have_no_legend_entry(self):
        cfg = {
            "title": "小路",
            "legend": [["cup", "街角咖啡", "Coffee"]],
            "decorations": [["cup", 350, 280, 0.8]],
        }
        data = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [114.3, 30.55]},
                    "properties": {"name": "街口", "kind": "landmark", "stop_no": 1},
                }
            ],
        }
        svg, qa = draw(cfg, data)
        self.assertIn('data-icon="cup"', svg)
        self.assertNotIn("街角咖啡", svg)
        self.assertTrue(any("legend" in w for w in qa["warnings"]))
        self.assertNotIn('id="city-locator"', svg)
        self.assertNotIn('id="key-routed"', svg)

    @unittest.skipUnless(
        os.environ.get("PRINT_QA") == "1", "Run with PRINT_QA=1 to check the browser"
    )
    def test_archived_files_offline(self):
        from print_map import launch, sync_playwright

        with sync_playwright() as pw:
            browser = launch(pw)
            try:
                for w, h in [(390, 844), (1440, 960)]:
                    page = browser.new_page(viewport={"width": w, "height": h}, offline=True)
                    errors = []
                    page.on("pageerror", lambda e, target=errors: target.append(str(e)))
                    page.set_default_timeout(3500)
                    page.goto((WORK / "tanhualin.html").as_uri())
                    page.locator("#wordmark").click()
                    self.assertTrue(page.locator("#walk").is_visible())
                    self.assertTrue(page.locator("#key-routed").is_visible())
                    page.locator("#exit-key-0").click()
                    self.assertIn("黄鹤楼", page.locator("#spot").inner_text())
                    page.locator("#locator-focus circle").last.click()
                    self.assertTrue(page.locator("#where").is_visible())
                    page.keyboard.press("Escape")
                    self.assertTrue(page.locator("#where").is_hidden())
                    self.assertTrue(page.locator("#walk").is_visible())
                    page.locator("#toggle").click()
                    self.assertTrue(page.locator("#key-routed").is_hidden())
                    self.assertFalse(errors)
                    page.close()
            finally:
                browser.close()


if __name__ == "__main__":
    unittest.main()
