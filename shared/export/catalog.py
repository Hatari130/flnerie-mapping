"""Build the GitHub gallery and its indexes from works/catalog.json. Run from any folder."""

import argparse
import hashlib
import json
import re
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
WORKS = ROOT / "works"
START = "<!-- selection:start -->"
END = "<!-- selection:end -->"
LABELS = {"pdf": "PDF", "png": "PNG", "svg": "SVG", "html": "HTML", "geojson": "GeoJSON", "route": "步行线 PDF", "gpx": "GPX"}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")


CDN = "https://cdn.jsdelivr.net/gh/Hatari130/flnerie-mapping@main/"
# Only inline image sources. Ordinary links and original-file downloads stay on GitHub.
EMBED = re.compile(r'(?P<prefix><img\b[^>\n]*?\bsrc="|!\[[^\]\n]*\]\()(?P<url>[^"\s)]+)')


def display_images(page, body):
    """Serve repository artwork through GitHub's image proxy with a content-specific URL."""

    def replace(match):
        ref = match["url"]
        if ref.startswith(CDN):
            base, ref = ROOT, ref[len(CDN) :]
        elif urlsplit(ref).scheme or ref.startswith(("//", "#")):
            return match[0]
        else:
            base = page.parent
        image = (base / unquote(urlsplit(ref).path)).resolve()
        relative = image.relative_to(ROOT).as_posix()
        data = image.read_bytes()
        if image.suffix.lower() == ".svg":
            data = data.replace(b"\r\n", b"\n")
        version = hashlib.sha256(data).hexdigest()[:12]
        return f"{match['prefix']}{CDN}{quote(relative)}?v={version}"

    return EMBED.sub(replace, body)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def key(w):
    return f"{w['series']}/{w['slug']}"


def image(w):
    return f"assets/gallery/{w['issue']:02d}-{w['slug']}.png"


def check(data):
    groups = [s["id"] for s in data["series"]]
    require(len(set(groups)) == len(groups), "Duplicate series")
    require(all(re.fullmatch(r"\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*", k) for k in groups), "Invalid series ID")
    require(len({k[:2] for k in groups}) == len(groups), "Duplicate series number")
    issues, paths = set(), set()
    for w in data["works"]:
        require(w["series"] in groups, f"Unknown series: {w['series']}")
        require(SLUG.fullmatch(w["slug"]), f"Invalid slug: {w['slug']}")
        require(
            type(w["issue"]) is int and w["issue"] > 0 and w["issue"] not in issues,
            "Invalid or duplicate issue",
        )
        require(key(w) not in paths, f"Duplicate directory: {key(w)}")
        issues.add(w["issue"])
        paths.add(key(w))
        require(w.get("scale") is None or (type(w["scale"]) is int and w["scale"] > 0), "Invalid scale")
        if w.get("skill"):
            skill = w["skill"]
            require(
                SLUG.fullmatch(skill) and (ROOT / "skills" / skill / "SKILL.md").is_file(),
                f"Unknown skill: {skill}",
            )
        directory = WORKS / key(w)
        require((directory / "README.md").is_file(), f"Work page missing: {key(w)}")
        require("pdf" in w["files"] or w.get("preview"), f"Supply a PDF or a preview for {key(w)}")
        for name in list(w["files"].values()) + ([w["preview"]] if w.get("preview") else []):
            require(re.fullmatch(r"[\w.-]+", name), f"Use a single filename in outputs: {name}")
            require((directory / "outputs" / name).is_file(), f"Missing {key(w)}/outputs/{name}")
    picks = data["featured"]
    if data.get("spotlight") is not None:
        require(
            type(data["spotlight"]) is int and data["spotlight"] in picks,
            "Spotlight must name a featured issue",
        )
    require(
        0 < len(picks) <= 3 and len(set(picks)) == len(picks) and set(picks) <= issues,
        "Choose 1–3 distinct, published issue numbers",
    )


def thumbnail(w):
    if w.get("preview"):
        return f"works/{key(w)}/outputs/{w['preview']}"
    return image(w)


def render_preview(w):
    """Render the published PDF directly. Never overwrite source art or a supplied preview."""
    if w.get("preview"):
        return
    import fitz

    path = ROOT / image(w)
    path.parent.mkdir(parents=True, exist_ok=True)
    with fitz.open(WORKS / key(w) / "outputs" / w["files"]["pdf"]) as doc:
        page = doc[0]
        z = min(600 / page.rect.width, 900 / page.rect.height)
        page.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csRGB, alpha=False).save(str(path))


def scale(w):
    if not w.get("scale"):
        return "示意"
    return ("约 " if w.get("nominal") else "") + f"1∶{w['scale']:,}"


def editions(w, prefix, home=False):
    return " · ".join(
        f"[{w.get('paper', '') + ' ' if home and ext == 'pdf' else ''}{LABELS.get(ext, ext.upper())}]({prefix}outputs/{name})"
        for ext, name in w["files"].items()
        if not home or ext in ("pdf", "svg")
    )


def selection(data):
    table = {w["issue"]: w for w in data["works"]}
    featured = [table[i] for i in data["featured"]]
    # A standalone feature may follow a pair of maps meant to be compared side by side.
    spotlight = next((w for w in featured if w["issue"] == data.get("spotlight")), None)
    if spotlight and len(featured) > 1:
        featured.remove(spotlight)
    else:
        spotlight = None
    covers, links = [], []
    width = min(48, 97 // len(featured))
    for w in featured:
        path = "works/" + key(w) + "/"
        title = f"{w['issue']:02d} {escape(w['city'])} · {escape(w['title'])} · {escape(w['style'])} · {scale(w)}"
        covers.append(
            f'  <a href="{path}README.md"><img width="{width}%" alt="{title}" title="{title}" src="{thumbnail(w)}"></a>'
        )
        if "pdf" in w["files"]:
            short = escape(w.get("caption", w["title"]))
            links.append(f'<a href="{path}outputs/{w["files"]["pdf"]}">{w["issue"]:02d} {short}</a>')
    result = '<p align="center">\n' + "\n".join(covers) + "\n</p>"
    if links:
        result += '\n\n<p align="center"><sub>PDF　' + "　·　".join(links) + "</sub></p>"
    if spotlight:
        w = spotlight
        path = "works/" + key(w) + "/"
        title = f"{w['issue']:02d}　{escape(w['title'])}"
        result += (
            f"\n\n## [{title}]({path}README.md)　<sub>{escape(w['city'])} · {escape(w['area'])}</sub>\n\n"
            + escape(w.get("note", "")) + "\n\n"
            + f'<p align="center">\n  <a href="{path}README.md"><img width="440" '
            + f'alt="{title} · {escape(w["style"])} · {scale(w)}" src="{thumbnail(w)}"></a>\n</p>\n\n'
            + f'<p align="center"><sub>{escape(w.get("paper", ""))}　·　{scale(w)}　·　'
            + "　·　".join(f'<a href="{path}outputs/{w["files"][ext]}">{LABELS[ext]}</a>'
                            for ext in ("pdf", "route", "svg", "html") if ext in w["files"])
            + "</sub></p>"
        )
    return result


def archive(data, groups, cities):
    lines = [
        "# 作品总目　<sub>Map index</sub>",
        f"[漫游制图志](../README.md)　/　{len(data['works'])} 幅地图　·　{len(cities)} 座城市　·　[分类说明](../references/series.md)",
        "## 按系列",
        "| 系列 | 关注内容 | 已收录 |\n| :-- | :-- | --: |",
    ]
    rows = []
    for s in data["series"]:
        sid = s["id"]
        label = f"{sid[:2]}　{s['name']}"
        n = len(groups[sid])
        if n:
            label = f"[{label}]({sid}/README.md)"
        rows.append(f"| {label} | {s['examples']} | {n or '—'} |")
    lines[-1] += "\n" + "\n".join(rows)
    lines.extend(["点选已有作品的系列查看图版。破折号表示该系列尚未收录作品。", "## 按城市"])
    for city, plates in cities.items():
        links = "　·　".join(
            f"[{w['issue']:02d} {w['title']} · {w['style']}]({key(w)}/README.md)" for w in plates
        )
        lines.append(f"**{city}**　{links}")
    lines.extend(
        [
            "## 按期号",
            "| 期号 | 作品 | 画风 | 范围 | 比例尺 | 成图 |\n| :-- | :-- | :-- | :-- | --: | :-- |",
        ]
    )
    for w in sorted(data["works"], key=lambda p: p["issue"], reverse=True):
        prefix = key(w) + "/"
        edition = editions(w, prefix, home=True) or editions(w, prefix)
        lines[-1] += (
            f"\n| {w['issue']:02d} | [{w['title']}]({prefix}README.md) | {w['style']} | "
            f"{w['extent']} | {scale(w)} | {edition} |"
        )
    lines.append(
        "[收录指南](../references/publishing.md)　·　[目录数据](catalog.json)　·　[制图技能](../skills/README.md)"
    )
    return "\n\n".join(lines)


def series_page(series, maps):
    rows = [
        f"# {series['id'][:2]}　{series['name']}　<sub>{series['en']}</sub>",
        "[漫游制图志](../../README.md)　/　[作品总目](../README.md)　/　" + series["name"],
        series["focus"],
    ]
    for w in sorted(maps, key=lambda p: p["issue"]):
        label = f"{w['issue']:02d}　{w['title']} · {w['style']}"
        prefix = w["slug"] + "/"
        rows.extend(
            [
                f"## [{label}]({prefix}README.md)",
                f'<a href="{prefix}README.md"><img src="../../{thumbnail(w)}" width="320" alt="{escape(label)}"></a>',
                f"**{w['city']} · {w['area']}**　{w['extent']}　/　{w.get('paper', '')}　/　{scale(w)}",
                w["note"],
                editions(w, prefix)
                + (f"　·　[使用同款技能](../../skills/{w['skill']}/SKILL.md)" if w.get("skill") else ""),
            ]
        )
    return "\n\n".join(rows)


def guide(data, groups):
    lines = ["| 系列 | 核心问题 | 举例 |", "| :-- | :-- | :-- |"]
    for s in data["series"]:
        sid = s["id"]
        title = f"{sid[:2]}　{s['name']}"
        if groups.get(sid):
            title = f"[{title}](../works/{sid}/README.md)"
        lines.append(f"| {title}<br><sub>{s['en']}</sub> | {s['focus']} | {s['examples']} |")
    return "\n".join(lines)


def insert(p, block):
    text = p.read_text(encoding="utf-8")
    require(
        text.count(START) == text.count(END) == 1 and text.index(START) < text.index(END),
        f"Keep exactly one selection:start / selection:end region in {p.name}",
    )
    return text.split(START)[0] + START + "\n\n" + block + "\n\n" + END + text.split(END)[1]


def pages(data):
    groups, cities = defaultdict(list), defaultdict(list)
    for w in sorted(data["works"], key=lambda p: p["issue"]):
        groups[w["series"]].append(w)
        cities[w["city"]].append(w)
    home = ROOT / "README.md"
    taxonomy = ROOT / "references/series.md"
    yield home, insert(home, selection(data))
    yield taxonomy, insert(taxonomy, guide(data, groups))
    yield WORKS / "README.md", archive(data, groups, cities)
    for s in data["series"]:
        if groups[s["id"]]:
            yield WORKS / s["id"] / "README.md", series_page(s, groups[s["id"]])


def published_pages(data):
    for path, content in pages(data):
        yield path, display_images(path, content)

    # In hand-written pages only image URLs change. Keep captions, links and body text intact.
    sources = [ROOT / "assets/README.md", ROOT / "shared/README.md"]
    sources.extend(WORKS / key(w) / "README.md" for w in data["works"])
    for path in sources:
        yield path, display_images(path, path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check",
        action="store_true",
        help="Read-only validation of the catalog and generated galleries",
    )
    mode.add_argument(
        "--previews",
        action="store_true",
        help="Regenerate all PDF previews on purpose (requires PyMuPDF)",
    )
    args = parser.parse_args()
    data = json.loads((WORKS / "catalog.json").read_text(encoding="utf-8"))
    check(data)
    for w in data["works"]:
        if not args.check and (args.previews or not (ROOT / thumbnail(w)).is_file()):
            render_preview(w)
        require((ROOT / thumbnail(w)).is_file(), f"Missing preview: {thumbnail(w)}")
    for p, body in published_pages(data):
        wanted = body.rstrip() + "\n"
        if args.check:
            require(
                p.is_file() and p.read_text(encoding="utf-8") == wanted,
                f"Stale gallery: {p.relative_to(ROOT)}",
            )
        elif not p.is_file() or p.read_text(encoding="utf-8") != wanted:
            p.write_text(wanted, encoding="utf-8", newline="\n")
    print(f"{len(data['series'])} series, {len(data['works'])} works, {len(data['featured'])} featured")


if __name__ == "__main__":
    main()
