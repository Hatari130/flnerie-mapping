# Palettes & Visual Styles Reference

A key cartographic pitfall with solid-block maps: **high-saturation complementary fills (bright green + red, bright purple + pink, multi-color blocks)** quickly resemble **urban land-use zoning maps (用地分类图 / 控规图)**.

Choose from two vetted families depending on the intended mood:

---

## Family A — Classic Risograph 2-Ink Print (High Graphic Punch)

Used for **Issue No.01 (`01-walking/hankou-risograph`)**:

| Style ID | Paper Base | Primary Ink (Blocks / Water / Context Tints) | Accent Ink (Route / Titles / Numbers) | Mood |
|---|---|---|---|---|
| `riso-cobalt-vermilion` | `#FAF7F0` | `#1168B8` (100% solid core, `#DCE9F5` 18% context) | `#DF3B36` (body `#8F2F2B`) | Crisp Parisian / Kyoto 2-ink stencil poster |

---

## Family B — Anti-Zoning Ultra-Restrained Monochrome & Architectural Styles

When a map should feel like an **architectural monograph, literary book insert, or quiet field notebook** with zero "zoning map" feeling:

| Style ID | Paper Base | Primary Ink | Accent Ink | Character |
|---|---|---|---|---|
| `nolli-charcoal` (`R1`) | `#F5F2EB` | `#46484A` (context `#E6E3DC`) | `#9E352B` (muted cinnabar) | 95% calm monochrome + whisper of cinnabar |
| `sepia-kraft` (`R2`) | `#EFE8DC` | `#4A3C31` (single-ink screen tints) | `#2B211A` (deep espresso) | 100% monochrome Kyoto letterpress / kraft zine |
| `nordic-slate` (`R3`) | `#F3F5F7` | `#3D556E` (single-ink screen tints) | `#1A2938` (deep navy slate) | Calm Nordic nautical / MUJI editorial tone |
| `figure-ground` (`R4`) | `#F6F4EE` | Real building footprints `#4B4D50` (out `#DDDAD2`), mist water `#DEE4E8` | `#A93429` | Replaces solid block fills entirely with real OSM/CMAB architectural grain |

---

## Design Heuristics
1. **Limit every sheet to 1 paper tone + at most 2 inks** (derive surrounding context strictly as screen-tints of Primary Ink rather than introducing a 3rd hue).
2. **Never let high-chroma green or yellow dominate city blocks** unless explicitly making an ecological/topographic thematic map.
3. **Add subtle tactile paper grain (`sigma ≈ 2.6`)** only to the raster PNG export, keeping the vector PDF razor-sharp for physical uncoated paper (which supplies real physical grain).
