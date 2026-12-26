"""Compose the Swiss × East Asian editorial print sheet (300 DPI PNG + verified 1-page A4 vector PDF)."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image


def find_browser() -> str:
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        shutil.which("msedge") or "",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    raise RuntimeError("Headless Chromium / Edge not found. Install Microsoft Edge or Google Chrome.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 300 DPI PNG and single-page A4 vector PDF from work config.json.")
    parser.add_argument("--config", required=True, help="Path to work config.json")
    args = parser.parse_args()

    cfg_path = Path(args.config).resolve()
    work_dir = cfg_path.parent
    out_dir = work_dir / "outputs"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))

    meta_path = out_dir / "_route_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    route_km = meta.get("total_walk_km", cfg["meta"].get("default_km", 5.0))
    scalebar_m = meta.get("scalebar_m", cfg["map"].get("scalebar_m", 500))
    scalebar_px = meta.get("scalebar_px", 146)
    scale_label = cfg["meta"].get("scale_label", f"{scalebar_m} M · 1:20,000")

    usr_fonts = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts").replace("\\", "/")
    sys_fonts = "C:/Windows/Fonts"
    map_img = (out_dir / "_pure_map.png").as_posix()
    pal = cfg["palette"]
    map_w, map_h = cfg["layout"]["map_px"]

    stops = cfg["stops"]
    half = (len(stops) + 1) // 2

    def render_col(items: list[dict], start_idx: int) -> str:
        chunks = []
        for i, item in enumerate(items, start_idx):
            chunks.append(f"""
        <div class="idx-row">
          <div class="idx-num">{i:02d}</div>
          <div class="idx-body">
            <div class="idx-head">
              <span class="idx-name">{item['name']}</span>
              <span class="idx-addr">{item['address']}</span>
            </div>
            <div class="idx-desc">{item['note']}</div>
          </div>
        </div>""")
        return "\n".join(chunks)

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<style>
@font-face {{ font-family: 'SHS-Heavy'; src: url('file:///{usr_fonts}/SourceHanSerifSC-Heavy.otf') format('opentype'); }}
@font-face {{ font-family: 'SHS-Bold'; src: url('file:///{usr_fonts}/SourceHanSerifSC-Bold.otf') format('opentype'); }}
@font-face {{ font-family: 'HY-RenWen'; src: url('file:///{usr_fonts}/HYXinRenWenSongW.ttf') format('truetype'); }}
@font-face {{ font-family: 'Arti-Black'; src: url('file:///{sys_fonts}/Artifakt Element Black.ttf') format('truetype'); }}
@font-face {{ font-family: 'Arti-Bold'; src: url('file:///{sys_fonts}/Artifakt Element Bold.ttf') format('truetype'); }}

:root {{
  --paper: {pal['paper']};
  --blue:  {pal['primary']};
  --blue-mid: rgba(17, 104, 184, 0.78);
  --red:   {pal['accent']};
  --red-body: {pal.get('accent_body', '#8F2F2B')};
}}

@page {{ size: 210mm 297mm; margin: 0; }}
@media print {{
  html, body {{
    width: 210mm !important;
    height: 297mm !important;
    overflow: hidden !important;
    margin: 0 !important;
    padding: 0 !important;
  }}
  .page {{
    transform-origin: top left;
    transform: scale(0.6395);
    page-break-inside: avoid;
    break-inside: avoid;
  }}
}}

* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1240px; height: 1754px; background: var(--paper); overflow: hidden; -webkit-font-smoothing: antialiased; }}
.page {{ width: 1240px; height: 1754px; padding: 46px 58px 40px 58px; display: flex; flex-direction: column; background: var(--paper); color: var(--blue); }}

.masthead {{ display: flex; justify-content: space-between; align-items: flex-end; border-top: 3.5px solid var(--blue); border-bottom: 2px solid var(--blue); padding: 18px 0 16px 0; }}
.title-left {{ display: flex; align-items: baseline; gap: 20px; }}
.title-zh {{ font-family: 'SHS-Heavy', serif; font-size: 62px; line-height: 1.0; letter-spacing: 0.08em; color: var(--blue); }}
.title-en {{ font-family: 'Arti-Black', sans-serif; font-size: 26px; letter-spacing: 0.14em; color: var(--red); }}
.meta-right {{ display: flex; flex-direction: column; align-items: flex-end; gap: 8px; }}
.issue-row {{ display: flex; align-items: center; gap: 12px; }}
.issue-tag {{ font-family: 'Arti-Black', sans-serif; font-size: 18px; letter-spacing: 0.14em; background: var(--red); color: var(--paper); padding: 4px 13px 3px 14px; }}
.issue-meta {{ font-family: 'Arti-Bold', 'SHS-Bold', sans-serif; font-size: 23px; letter-spacing: 0.05em; color: var(--blue); font-variant-numeric: tabular-nums; }}
.issue-sub {{ font-family: 'SHS-Bold', serif; font-size: 19px; letter-spacing: 0.06em; color: var(--blue); }}

.directory {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0 42px; position: relative; margin-top: 10px; }}
.directory::after {{ content: ""; position: absolute; left: 50%; top: 8px; bottom: 8px; width: 1px; background: rgba(17, 104, 184, 0.22); }}
.dir-col {{ display: flex; flex-direction: column; }}
.idx-row {{ display: grid; grid-template-columns: 56px 1fr; gap: 10px; padding: 10px 0; align-items: start; }}
.idx-num {{ font-family: 'Arti-Black', sans-serif; font-size: 32px; line-height: 1.0; color: var(--red); font-variant-numeric: tabular-nums; letter-spacing: -0.02em; padding-top: 2px; }}
.idx-body {{ display: flex; flex-direction: column; gap: 5px; }}
.idx-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 10px; }}
.idx-name {{ font-family: 'SHS-Bold', serif; font-size: 23.5px; line-height: 1.15; letter-spacing: 0.04em; color: var(--red); }}
.idx-addr {{ font-family: 'Arti-Bold', 'HY-RenWen', serif; font-size: 15.5px; letter-spacing: 0.03em; color: var(--blue-mid); white-space: nowrap; }}
.idx-desc {{ font-family: 'HY-RenWen', serif; font-size: 17.2px; line-height: 1.38; letter-spacing: 0.02em; color: var(--red-body); }}

.map-wrap {{ margin-top: 34px; border: 2px solid var(--blue); width: {map_w}px; height: {map_h}px; overflow: hidden; background: var(--paper); }}
.map-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}

.footer {{ margin-top: auto; padding-top: 16px; border-top: 2px solid var(--blue); display: grid; grid-template-columns: auto 1fr auto auto; align-items: center; gap: 24px; }}
.riso-badge {{ display: flex; align-items: center; width: 48px; height: 30px; position: relative; }}
.dot-b, .dot-r {{ width: 28px; height: 28px; border-radius: 50%; position: absolute; top: 1px; mix-blend-mode: multiply; }}
.dot-b {{ left: 0; background: var(--blue); opacity: 0.85; }}
.dot-r {{ left: 17px; background: var(--red); opacity: 0.85; }}
.colophon-leg {{ font-family: 'SHS-Bold', serif; font-size: 14.5px; letter-spacing: 0.05em; color: var(--blue); display: flex; align-items: center; gap: 20px; }}
.sw {{ display: inline-block; width: 13px; height: 13px; margin-right: 6px; vertical-align: -2px; }}
.sw-solid {{ background: var(--blue); }}
.sw-tint {{ background: {pal['primary_tint']}; border: 1.2px solid var(--blue); }}
.sw-m {{ background: var(--blue); color: var(--paper); font-family: 'Arti-Bold'; font-size: 10px; text-align: center; line-height: 13px; }}
.scale-bar-row {{ display: flex; align-items: center; gap: 10px; }}
.scale-bar {{ width: {scalebar_px}px; height: 9px; border-left: 2px solid var(--blue); border-right: 2px solid var(--blue); border-bottom: 2.2px solid var(--blue); }}
.scale-txt {{ font-family: 'Arti-Black', sans-serif; font-size: 14px; letter-spacing: 0.08em; color: var(--blue); }}
.compass {{ width: 44px; height: 46px; display: flex; align-items: center; justify-content: center; }}
</style>
</head>
<body>
<div class="page">
  <header class="masthead">
    <div class="title-left">
      <div class="title-zh">{cfg['meta']['title_zh']}</div>
      <div class="title-en">{cfg['meta']['title_en']}</div>
    </div>
    <div class="meta-right">
      <div class="issue-row">
        <span class="issue-tag">{cfg['meta']['issue']}</span>
        <span class="issue-meta">{route_km:.1f} km · {len(stops)} 站</span>
      </div>
      <div class="issue-sub">{cfg['meta']['boundary_subtitle']}</div>
    </div>
  </header>

  <section class="directory">
    <div class="dir-col">{render_col(stops[:half], 1)}</div>
    <div class="dir-col">{render_col(stops[half:], half + 1)}</div>
  </section>

  <main class="map-wrap">
    <img src="file:///{map_img}" alt="{cfg['meta']['title_en']}" />
  </main>

  <footer class="footer">
    <div class="riso-badge"><div class="dot-b"></div><div class="dot-r"></div></div>
    <div class="colophon-leg">
      <span><i class="sw sw-solid"></i>{cfg['meta']['legend_core']}</span>
      <span><i class="sw sw-tint"></i>周边路网</span>
      <span><i class="sw sw-m">M</i>地铁站</span>
    </div>
    <div class="scale-bar-row">
      <div class="scale-bar"></div>
      <span class="scale-txt">{scale_label}</span>
    </div>
    <div class="compass">
      <svg width="40" height="46" viewBox="0 0 36 42" fill="none">
        <text x="18" y="10" text-anchor="middle" font-family="Arti-Black, sans-serif" font-size="11" fill="{pal['primary']}">N</text>
        <circle cx="18" cy="26" r="10.5" stroke="{pal['primary']}" stroke-width="1.4"/>
        <line x1="18" y1="13" x2="18" y2="39" stroke="{pal['primary']}" stroke-width="1.5"/>
        <line x1="5" y1="26" x2="31" y2="26" stroke="{pal['primary']}" stroke-width="1.4"/>
        <polygon points="18,13 15.2,21 18,19.2 20.8,21" fill="{pal['accent']}"/>
      </svg>
    </div>
  </footer>
</div>
</body>
</html>
"""

    html_path = out_dir / cfg["files"]["editorial_html"]
    html_path.write_text(html, encoding="utf-8")

    browser = find_browser()
    raw_png = out_dir / "_edge_raw.png"
    out_png = out_dir / cfg["files"]["output_png"]
    out_pdf = out_dir / cfg["files"]["output_pdf"]
    file_url = "file:///" + html_path.as_posix()

    subprocess.run([
        browser, "--headless=new", "--disable-gpu",
        "--window-size=1240,1754", "--force-device-scale-factor=2",
        "--hide-scrollbars", "--virtual-time-budget=3000",
        f"--screenshot={raw_png}", file_url,
    ], check=True)

    subprocess.run([
        browser, "--headless=new", "--disable-gpu",
        "--no-pdf-header-footer", "--virtual-time-budget=3000",
        f"--print-to-pdf={out_pdf}", file_url,
    ], check=True)

    im = Image.open(raw_png).convert("RGB")
    arr = np.array(im, dtype=np.float32)
    rng = np.random.default_rng(2027)
    arr = np.clip(arr + rng.normal(0, 2.6, (arr.shape[0], arr.shape[1], 1)), 0, 255).astype(np.uint8)
    Image.fromarray(arr).save(out_png, quality=96)
    raw_png.unlink(missing_ok=True)

    pdf_pages = len(re.findall(rb"/Type\s*/Page\b", out_pdf.read_bytes()))
    print(f"Exported 300 DPI PNG: {out_png} {im.size}")
    print(f"Exported A4 Vector PDF: {out_pdf} (pages={pdf_pages})")
    if pdf_pages != 1:
        raise RuntimeError(f"Expected strictly 1-page A4 PDF, got {pdf_pages} pages!")


if __name__ == "__main__":
    main()
