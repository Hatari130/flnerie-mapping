"""Optional Chromium export. Measure the visible bar in the final PDF, not the source SVG."""

import shutil
import struct
import sys
import zlib
from tempfile import TemporaryDirectory
from pathlib import Path

import fitz
from cartography import DX, DY, H, W
from playwright.sync_api import sync_playwright


def launch(p):
    options = {
        "headless": True,
        "args": [
            "--disable-background-networking",
            "--disable-component-update",
            "--no-first-run",
            "--no-default-browser-check",
        ],
    }
    if Path(p.chromium.executable_path).is_file():
        return p.chromium.launch(**options)
    if sys.platform == "win32":
        return p.chromium.launch(channel="msedge", **options)
    system = shutil.which("chromium") or shutil.which("google-chrome")
    return p.chromium.launch(**options, **({"executable_path": system} if system else {}))


def png(data, dpi):
    if b"pHYs" in data[:80]:
        raise ValueError("Unexpected PNG density chunk.")
    m = round(dpi / 0.0254)
    chunk = b"pHYs" + struct.pack(">IIB", m, m, 1)
    return (
        data[:33] + struct.pack(">I", 9) + chunk + struct.pack(">I", zlib.crc32(chunk)) + data[33:]
    )


def pdf(raw, out, qa):
    mm = 72 / 25.4
    with fitz.open(stream=raw, filetype="pdf") as src, fitz.open() as dst:
        if (
            len(src) != 1
            or abs(src[0].rect.height - H * 0.75) > 1.1
            or abs(src[0].rect.width - W * 0.75) > 1.1
        ):
            raise ValueError("Chromium pagination error.")
        sheet = dst.new_page(width=210 * mm, height=297 * mm)
        sheet.show_pdf_page(
            sheet.rect, src, 0, keep_proportion=False, clip=fitz.Rect(0, 0, W * 0.75, H * 0.75)
        )
        dst.save(out, garbage=4, deflate=True)
    with fitz.open(out) as doc:
        page = doc[0]
        if (
            len(doc) != 1
            or abs(page.rect.width / mm - 210) > 0.01
            or abs(page.rect.height / mm - 297) > 0.01
            or page.get_images()
        ):
            raise ValueError("Expected a single, vector-only A4 sheet.")
        bars = [
            p["rect"]
            for p in page.get_drawings()
            if p["type"] == "s"
            and abs(p["rect"].y0 / mm - 91 * DY) < 0.04
            and abs((p["rect"].x0 + p["rect"].x1) / (2 * mm) - qa.get("bar_center_x", 902) * DX)
            < 0.04
        ]
        if len(bars) != 1 or abs(bars[0].width / mm - qa["paper_bar_mm"]) > 0.03:
            raise ValueError(f"Printed scale bar differs from planned width. Found {bars}")
        return {
            "pages": len(doc),
            "mm": [210, 297],
            "bar_mm": round(bars[0].width / mm, 4),
            "pixels": [W * 2, H * 2],
            "dpi": 300,
            "embedded_raster_images": 0,
        }


def export(out, qa):
    art = (out / "walk.svg").read_text(encoding="utf-8")
    font_css = ""
    if qa.get("bar_center_x") and 'id="walk-map"' in art:
        from wuchang.typeprint import print_sheet

        with TemporaryDirectory() as cache:
            font_css = print_sheet(art, Path(cache))
    html = (
        '<!doctype html><meta charset="utf-8">'
        f"<style>@page{{size:{W}px {H}px;margin:0}}*{{margin:0;padding:0}}"
        f"svg{{display:block;width:{W}px;height:{H}px}}{font_css}</style>" + art
    )
    with sync_playwright() as p:
        browser = launch(p)
        try:
            for zoom in (1, 2):
                page = browser.new_page(
                    viewport={"width": W, "height": H}, device_scale_factor=zoom, offline=True
                )
                errors = []
                page.on("pageerror", lambda err, target=errors: target.append(str(err)))
                page.on(
                    "console",
                    lambda msg, target=errors: (
                        target.append(msg.text) if msg.type == "error" else None
                    ),
                )
                page.set_content(html)
                page.evaluate("document.fonts.ready")
                if errors:
                    raise ValueError(errors)
                if zoom == 1:
                    no_cjk = page.evaluate("""() => {
                      if(!/[一-鿿]/.test(document.querySelector('svg').textContent))return false
                      const ctx=document.createElement('canvas').getContext('2d')
                      ctx.canvas.width=70;ctx.canvas.height=70;
                      ctx.font='44px '+getComputedStyle(document.querySelector('svg')).fontFamily
                      const signature=char=>{
                        ctx.clearRect(0,0,70,70);ctx.fillText(char,3,55);return ctx.canvas.toDataURL()
                      }
                      return signature('汉')===signature('口')
                    }""")
                    if no_cjk:
                        raise ValueError(
                            "Chinese glyphs unavailable. Install a local CJK font, e.g. Noto Sans CJK SC."
                        )
                    raw = page.pdf(
                        print_background=True,
                        prefer_css_page_size=True,
                        display_header_footer=False,
                    )
                data = page.screenshot()
                if struct.unpack(">II", data[16:24]) != (W * zoom, H * zoom):
                    raise ValueError("Unexpected PNG dimensions.")
                (out / ("preview.png" if zoom == 1 else "walk.png")).write_bytes(
                    png(data, 150 * zoom)
                )
                page.close()
        finally:
            browser.close()
    return pdf(raw, out / "walk_A4.pdf", qa)
