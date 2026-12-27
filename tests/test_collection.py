"""Offline checks for navigation, independent skill packaging, and the published collection."""

import json
import re
import shutil
import struct
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from shared.export import catalog


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class CollectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read(ROOT / "works/catalog.json")

    def test_catalog_matches_pages_and_directories(self):
        catalog.check(self.data)
        for path, page in catalog.published_pages(self.data):
            self.assertEqual(path.read_text(encoding="utf-8"), page.rstrip() + "\n", str(path))
        actual = {p.parent for p in (ROOT / "works").glob("[0-9][0-9]-*/*/README.md")}
        expected = {ROOT / "works" / catalog.key(w) for w in self.data["works"]}
        self.assertEqual(actual, expected)
        for work in self.data["works"]:
            self.assertTrue((ROOT / catalog.thumbnail(work)).is_file())

    def test_cdn_images_are_local_content_versioned_and_repeatable(self):
        for path, page in catalog.published_pages(self.data):
            with self.subTest(page=path.relative_to(ROOT)):
                self.assertEqual(page, catalog.display_images(path, page))
                for embed in catalog.EMBED.finditer(page):
                    url = embed["url"]
                    if url.startswith(catalog.CDN):
                        self.assertRegex(url, r"\?v=[a-f0-9]{12}$")
                        local = ROOT / unquote(url[len(catalog.CDN) :].split("?")[0])
                        self.assertTrue(local.is_file())
        home = (ROOT / "README.md").read_text(encoding="utf-8")
        images = [m["url"] for m in catalog.EMBED.finditer(home)]
        self.assertEqual(len(images), 1 + len(self.data["featured"]))
        self.assertTrue(all(url.startswith(catalog.CDN) for url in images))

    def test_cdn_refresh_preserves_original_links_and_external_images(self):
        page = ROOT / "assets/README.md"
        original = '[![封面](cover.svg)](cover.svg) <img src="https://example.org/image.png">'
        result = catalog.display_images(page, original)
        self.assertIn(catalog.CDN + "assets/cover.svg?v=", result)
        self.assertIn('](cover.svg) <img src="https://example.org/image.png">', result)
        with self.assertRaises(ValueError):
            catalog.display_images(page, '<img src="../../outside.svg">')

    def test_unknown_group_bad_path_and_duplicate_issues(self):
        for key, bad in (
            ("series", "missing"),
            ("slug", "../outside"),
            ("issue", self.data["works"][1]["issue"]),
        ):
            with self.subTest(key=key):
                data = deepcopy(self.data)
                data["works"][0][key] = bad
                with self.assertRaises(ValueError):
                    catalog.check(data)
        data = deepcopy(self.data)
        data["featured"] = [-1]
        with self.assertRaises(ValueError):
            catalog.check(data)

    def test_another_series_and_a_map_without_a_scale(self):
        example = deepcopy(self.data)
        new = dict(
            example["works"][0],
            issue=9000,
            slug="test-plate",
            files={"png": "poster.png"},
            series=example["series"][1]["id"],
            scale=None,
            skill=None,
            style="Test",
        )
        example["works"].append(new)
        pages = dict(catalog.pages(example))
        prefix = ROOT / "works" / new["series"]
        self.assertIn("示意", pages[prefix / "README.md"])
        self.assertIn("test-plate/outputs/poster.png", pages[ROOT / "works/README.md"])
        self.assertNotIn("test-plate", pages[ROOT / "README.md"])

    def test_relative_links_with_case_sensitive_paths(self):
        files = [ROOT / "README.md", ROOT / "SKILL.md"]
        for folder in ("assets", "skills", "works", "shared", "references"):
            files.extend((ROOT / folder).rglob("*.md"))
        for path in files:
            s = re.sub(r"~~~.*?~~~", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
            s = re.sub(r"```.*?```", "", s, flags=re.DOTALL)
            for dest in re.findall(r'(?:\]\(|(?:src|href)=")([^)"\s]+)', s):
                if dest.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target = (path.parent / unquote(dest.split("#")[0])).resolve()
                with self.subTest(source=str(path.relative_to(ROOT)), target=dest):
                    self.assertTrue(target.is_relative_to(ROOT))
                    self.assertTrue(target.exists(), dest)
                    # Windows may otherwise accept links that fail on GitHub.
                    entry = ROOT
                    for part in target.relative_to(ROOT).parts:
                        self.assertIn(part, {child.name for child in entry.iterdir()})
                        entry /= part

    def test_portable_skills_and_coordinate_source(self):
        master = (ROOT / "shared/geography/coordinates.py").read_text(encoding="utf8")
        for name in ("risograph-walk-map", "illustrated-walk-map"):
            base = ROOT / "skills" / name
            self.assertIn("name: " + name + "\n", (base / "SKILL.md").read_text(encoding="utf8"))
            self.assertEqual(master, (base / "scripts/coordinates.py").read_text(encoding="utf8"))
            self.assertTrue((base / "requirements.txt").is_file())
            self.assertIn("$" + name, (base / "agents/openai.yaml").read_text(encoding="utf8"))
        self.assertEqual(
            read(ROOT / "skills/risograph-walk-map/assets/hankou.json"),
            read(ROOT / "works/01-walking/hankou-risograph/config.json"),
        )

    def test_risograph_skill_runs_standalone_offline(self):
        with TemporaryDirectory() as td:
            dest = Path(td) / "kit"
            shutil.copytree(
                ROOT / "skills/risograph-walk-map",
                dest,
                ignore=shutil.ignore_patterns("__pycache__", "config.local.json"),
            )
            # No API calls. Import both scripts and test the shared local coordinate functions.
            code = """
import sys
sys.path.insert(0,'scripts')
import geo_utils, resolve_amap_route
point = (114.292,30.579)
gps = geo_utils.gcj02_to_wgs84_exact(*geo_utils.wgs84_to_gcj02(*point))
assert max(abs(x-y) for x,y in zip(point,gps)) < 1e-8
"""
            subprocess.run([sys.executable, "-I", "-c", code], cwd=dest, check=True, capture_output=True)

    def test_svg_assets_and_color_references(self):
        for file in [ROOT / "assets/cover.svg", ROOT / "shared/palettes/inks.svg"]:
            root = ET.parse(file).getroot()
            ids = [n.attrib["id"] for n in root.iter() if "id" in n.attrib]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertFalse(root.findall(".//{*}script"))
            self.assertFalse(root.findall(".//{*}image"))
        palettes = read(ROOT / "shared/palettes/maps.json")
        swatches = (ROOT / "shared/palettes/inks.svg").read_text(encoding="utf8")
        for values in palettes.values():
            for color in values.values():
                self.assertIn(color, swatches)
        source = read(ROOT / "works/01-walking/hankou-risograph/config.json")["palette"]
        self.assertEqual({k: v for k, v in source.items() if k != "style_id"}, palettes["risograph"])

    def test_published_a4_files(self):
        import fitz

        for w in self.data["works"]:
            if w.get("paper") != "A4":
                continue
            path = ROOT / "works" / catalog.key(w) / "outputs"
            if "pdf" in w["files"]:
                with fitz.open(path / w["files"]["pdf"]) as doc:
                    self.assertEqual(doc.page_count, 1)
                    dims = sorted(v * 25.4 / 72 for v in doc[0].rect[2:])
                    self.assertAlmostEqual(dims[0], 210, delta=0.2)
                    self.assertAlmostEqual(dims[1], 297, delta=0.2)
            if "png" in w["files"]:
                with (path / w["files"]["png"]).open("rb") as f:
                    self.assertEqual(sorted(struct.unpack(">II", f.read(24)[16:])), [2480, 3508])

    def test_standalone_feature_keeps_the_hankou_pair(self):
        data = deepcopy(self.data)
        data.update(featured=[1, 2, 3], spotlight=3)
        selection = catalog.selection(data)
        self.assertEqual(selection.count('width="48%"'), 2)
        self.assertEqual(selection.count('width="440"'), 1)
        self.assertEqual(selection.count("03-wuchang-tanhualin.png"), 1)
        self.assertIn("tanhualin-route-a4.pdf", selection)
        self.assertIn("昙华林武胜门站 A 口", selection)
        data["spotlight"] = 9000
        with self.assertRaises(ValueError):
            catalog.check(data)

    def test_two_featured_maps_keep_preview_and_pdf_order(self):
        example = deepcopy(self.data)
        pair = [w for w in example["works"] if "pdf" in w["files"]][:2]
        self.assertEqual(len(pair), 2)
        pair.reverse()
        example.pop("spotlight", None)
        example["featured"] = [w["issue"] for w in pair]
        selection = catalog.selection(example)
        self.assertEqual(selection.count('width="48%"'), 2)
        self.assertEqual(
            [m["url"] for m in catalog.EMBED.finditer(selection)], [catalog.thumbnail(w) for w in pair]
        )
        self.assertEqual(
            re.findall(r'href="([^"]+)"', selection),
            [f"works/{catalog.key(w)}/README.md" for w in pair]
            + [f"works/{catalog.key(w)}/outputs/{w['files']['pdf']}" for w in pair],
        )


if __name__ == "__main__":
    unittest.main()
