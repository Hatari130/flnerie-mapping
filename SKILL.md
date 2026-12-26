---
name: flnerie-mapping
description: Create print-ready, editorial-grade urban wandering maps (Flânerie / 漫游地图) combining accurate AMap GCJ-02→WGS84 geocoding & pedestrian routing, real road-bounded or AOI whole-block GIS rendering, and Swiss × East Asian HTML/CSS typography exported to 300 DPI PNG and verified single-page A4 vector PDF. Use whenever the user asks to make an aesthetic city map, Risograph walking map, editorial neighborhood map, Flânerie map, printable A4/A3 city guide, Nolli figure-ground map, or wants to turn a list of places or an urban district into a collectible printed map — even if they only say "做张好看的漫游地图", "做张某街区的双色孔版地图", or "按 flnerie-mapping 风格出一张图".
---

# Flânerie Mapping (`flnerie-mapping`)

For illustrated guides with flat façades, white streets, numbered circles and a compact bilingual index, use the companion [illustrated-walk-map](skills/illustrated-walk-map/SKILL.md) when available. The original risograph and figure-ground workflow is below.

Turn real urban geography into **editorial-grade, print-ready city wandering maps** — bridging the gap between raw GIS accuracy and independent print publishing (Risograph 2-ink, Swiss/Japanese typography, Nolli figure-ground).

Instead of treating a city as a generic POI checklist, this skill separates concerns cleanly:
1. **Accurate Ground Truth (AMap → WGS84)** — eliminates OSM Chinese POI drift and estimates real pedestrian walking distances along alleys.
2. **Real Spatial Boundaries (Zero Sliced Blocks)** — computes highlighted focal zones from real arterial road loops or real AOI polygons (`.shp`/`.geojson`), classifying **whole uncut urban blocks** rather than arbitrarily cropping streets.
3. **Publication-Grade Typography (HTML/CSS + Headless Browser)** — renders the GIS base map cleanly in Python/GeoPandas, then delegates all mastheads, numbered indices, legends, and print scaling to Chromium HTML/CSS with real local serif/grotesk fonts (`Source Han Serif SC`, `HYXinRenWenSong`, `Artifakt Element`).

---

## Core Workflow

### Step 1 — Define the District & Curate Anchors
Collect or agree with the user on:
- **City & District**: e.g., `武汉 · 汉口历史风貌区`
- **8–12 Landmarks / Observation Anchors**: concise names, addresses, and 1 short literary/observational phrase each (**no trailing periods `。`**, **no generic AI jargon like "锚点" in display copy** — use `站` / `处`).
- **Real Boundary Definition**:
  - **Mode A (Real Road Enclosure)**: 3–4 real bounding avenues/waterways (e.g., `江汉路 — 京汉大道 — 三阳路 — 长江`).
  - **Mode B (Real AOI Polygon)**: a WGS84 `.shp` / `.geojson` boundary converted from AMap `shape` or Baidu `profile_geo` via `scripts/geo_utils.py`.
- **Style & Palette**: Read `references/palettes-and-styles.md` to choose between classic 2-ink Risograph (`Cobalt × Vermilion`) or restrained anti-zoning palettes (`Nolli Charcoal`, `Sepia Kraft`, `Nordic Slate`, `Figure-Ground Buildings`).

### Step 2 — Resolve Coordinates & Real Pedestrian Route (AMap → WGS84)
Run `scripts/resolve_amap_route.py` using the user's local AMap Web API key (`AMAP_KEY` env var or `config.local.json`, never committed):
```bash
python scripts/resolve_amap_route.py --config works/<work-slug>/config.json
```
What this does:
- Resolves every landmark and nearby metro station via AMap Text Search with rate-limiting (`0.45s` pacing to avoid `CUQPS_HAS_EXCEEDED_THE_LIMIT`).
- Converts `GCJ-02` → `WGS84` using exact iterative inversion (`tol=1e-10`).
- Queries AMap `/v3/direction/walking` for each consecutive leg to obtain **real pedestrian street polylines** (including alleys) and the **exact walking mileage** (replacing noisy crow-flies or broken OSM footway detours).
- Saves reviewable JSON files (`*_amap_pois.json`, `*_amap_walking_route.json`) inside `works/<work-slug>/data/`.

### Step 3 — Render the Pure GIS Map Layer
Run `scripts/render_risograph_map.py` (with QGIS Python or any GeoPandas environment):
```bash
python scripts/render_risograph_map.py --config works/<work-slug>/config.json
```
Key cartographic rules enforced by the script:
- **Whole-block carving**: Carves *all* city blocks inside the viewport first (`clip_box - water - road_corridors`), then classifies each **intact whole block** by whether its `representative_point()` falls inside the real road-bounded / AOI polygon. Zero blocks are ever sliced in half.
- **Two-tier Risograph hierarchy**: Focal whole blocks in 100% primary ink (parks in dot stipple), surrounding urban context in 18% screen tint + subtle road network so the reader always knows where surrounding avenues lead.
- **Geodesic scale verification**: Computes true WGS84 ellipsoid width (`pyproj.Geod`) and outputs exact pixel length for the scalebar (`500 M · 1:20,000`, etc.) into `_route_meta.json`.
- **Font discipline**: Explicitly loads CJK serif fonts from both `%LOCALAPPDATA%\Microsoft\Windows\Fonts` and `C:\Windows\Fonts` so Matplotlib never silently falls back to `Microsoft YaHei`.

### Step 4 — Compose Editorial Print Sheet (300 DPI PNG + Single-Page A4 PDF)
Before customizing layout or fonts, read `references/typography-and-layout.md`.
Then run:
```bash
python scripts/build_editorial_sheet.py --config works/<work-slug>/config.json
```
What this outputs:
- **300 DPI PNG (`2480 × 3508 px`)** with delicate Risograph cotton-paper grain.
- **Single-page vector A4 PDF (`210 × 297 mm`, `page_count = 1`)** via headless Edge/Chromium with `@media print` exact scaling (`scale(0.6395)` on a `1240 × 1754` logical canvas).

### Step 5 — Mandatory Visual & Print QA
Never deliver without inspecting BOTH outputs:
1. Verify PDF has **strictly `page_count = 1`** (no accidental 2nd overflow page).
2. Inspect the rendered PDF/PNG visually:
   - Zero overlapping road names, metro badges, or numbered circles.
   - All POIs land on their true side of the street; route has no accidental park-gate detours.
   - Upper directory typography is airy, borderless (no heavy boxes or horizontal row rules), legible at A4 handheld distance, and balanced vertically above the map box.

---

## Bundled References

| File | When to read |
|---|---|
| `references/typography-and-layout.md` | Before adjusting fonts, directory layout, print margins, or A4 PDF scaling |
| `references/palettes-and-styles.md` | When selecting or inventing color palettes (especially avoiding "land-use zoning map" look) |

## Repository Conventions for New Works

Every finished map lives under `works/<NN>-<city>-<slug>/`:
- `config.json` — reproducible parameters (city, boundary roads or AOI path, POI list, palette, scale)
- `data/` — verified AMap WGS84 POI & walking route JSONs
- `outputs/` — final 300 DPI PNG, verified 1-page A4 PDF, and editorial HTML
- `README.md` — concise work card with print paper recommendation and cartographic notes

Never commit `config.local.json`, API keys, or bulky raw city-wide OSM/CMAB shapefiles.
