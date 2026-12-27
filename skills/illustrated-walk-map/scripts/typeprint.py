"""Use local static subsets for Chinese glyphs while printing. Avoid tiny Type3 resources."""

import base64
import hashlib
import logging
import os
import xml.etree.ElementTree as ET
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONTS = Path(
    os.getenv("MAP_FONTS")
    or os.getenv("WUCHANG_FONTS")
    or os.getenv("HANKOU_FONTS")
    or "C:/Windows/Fonts"
)


def for_pdf(glyphs, tmp):
    original = FONTS / "NotoSansSC-VF.ttf"
    if not original.exists():
        return ""
    css = []
    code = hashlib.sha256((glyphs + "1").encode()).hexdigest()[:8]
    logging.getLogger("fontTools").setLevel(logging.ERROR)
    for target in (490, 650, 790):
        fn = tmp / f"cn-{code}-{target}.ttf"
        if not fn.exists():
            font = TTFont(original)
            opts = subset.Options()
            opts.recalc_timestamp = False
            sub = subset.Subsetter(options=opts)
            sub.populate(text=glyphs)
            sub.subset(font)
            instantiateVariableFont(font, {"wght": target}, inplace=True)
            fam = "Map Sheet " + str(target)
            for tag, value in [
                (1, fam),
                (2, "Regular"),
                (3, fam),
                (4, fam),
                (6, "MapSheet-" + str(target)),
                (16, fam),
                (17, "Regular"),
            ]:
                font["name"].setName(value, tag, 3, 1, 0x409)
            font.save(str(fn))
        data = base64.b64encode(fn.read_bytes()).decode()
        css.append(
            "@font-face{font-family:MapSheet;src:url(data:font/ttf;base64,"
            + data
            + ') format("truetype");font-style:normal;font-weight:'
            + str(target)
            + ";}"
        )
    css.append('svg text[font-family*="Noto"]{font-family:MapSheet,"Noto Sans SC",sans-serif}')
    return "".join(css)


def print_sheet(svg, tmp):
    doc = ET.fromstring(svg)
    glyphs = "".join(
        sorted(
            set(
                " ".join(
                    [
                        e.text or ""
                        for e in doc.iter()
                        if e.tag.endswith("}text") and "Noto" in e.get("font-family", "")
                    ]
                )
            )
        )
    )
    return for_pdf(glyphs, tmp)
