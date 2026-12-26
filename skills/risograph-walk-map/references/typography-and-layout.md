# Typography & Print Layout Guide

Hard-won print typography rules distilled from Swiss International Style, Japanese indie walking zines, and iterative print-proofing on A4 paper.

---

## 1. Never Let CJK Silently Fall Back to Microsoft YaHei

On Windows, high-taste editorial fonts (`Source Han Serif SC`, `HYXinRenWenSongW`, `FZBoYaSong`) are frequently installed in the **per-user** directory (`%LOCALAPPDATA%\Microsoft\Windows\Fonts`) rather than `C:\Windows\Fonts`.
Always search `%LOCALAPPDATA%\Microsoft\Windows\Fonts` first and declare explicit `@font-face` rules in HTML/CSS:

| Role | Recommended Font | Why |
|---|---|---|
| Chinese Masthead Title | `SourceHanSerifSC-Heavy.otf` | Authoritative editorial presence, prints razor-sharp |
| Chinese Landmark Names & Map Roads | `SourceHanSerifSC-Bold.otf` | High legibility with refined literary contrast |
| Chinese Short Captions | `HYXinRenWenSongW.ttf` (fallback: `SourceHanSerifSC-Regular.otf`) | Airy, humanist Songti — completely removes PPT/Word feel |
| Latin Display, Numerals & Badges | `Artifakt Element Black / Bold` (`tabular-nums`) | Geometric Swiss contrast against warm Songti CJK |

---

## 2. Airy, Borderless Directory Rules (01–10)

What separates an independent bookshop print from a cluttered spreadsheet:
1. **Use hanging zero-padded tabular numerals (`01`–`10`)** in a dedicated fixed-width left column (`56px`). Never write `1 · Title` (causes misalignment at `10`).
2. **Split-baseline top line**: Bold red landmark name on the left; borderless muted-ink address right-aligned on the exact same baseline. **Do not wrap addresses in boxes** — boxes create visual noise.
3. **No horizontal row lines**: Let generous vertical spacing (`padding: 10px 0`) and a single whisper-thin vertical center hairline (`1px`, `22%` opacity) organize the two columns cleanly.
4. **Drop trailing periods (`。`)** on short 1-line captions — they read as concise print labels, not prose paragraphs.
5. **Kill AI jargon & microscopic filler**:
   - Avoid words like `锚点` in display metadata; use `10 站` or `10 处`.
   - Avoid sub-6pt decorative micro-kickers on A4 paper; keep every printed element comfortably legible at handheld distance.

---

## 3. Recommended A4 Scale Sizes (Logical Canvas `1240 × 1754 px`)

At `1240px = 210mm` (A4 width), `1px ≈ 0.48 pt` in real print:

| Element | Logical Size (`1240px` canvas) | Real Printed Size on A4 |
|---|---|---|
| Main Chinese Title (`汉口漫游`) | `62 px` | `~30 pt` |
| Latin Title (`HANKOU WALK`) | `26 px` | `~12.5 pt` |
| Masthead Issue Tag (`NO.01`) / Meta (`5.7 km · 10 站`) | `18 px` / `23 px` | `~8.6 pt` / `~11 pt` |
| Boundary Subtitle (`江汉路 — 京汉大道 — 三阳路 — 长江`) | `19 px` | `~9.1 pt` |
| Index Numerals (`01`–`10`) | `32 px` | `~15.4 pt` |
| Landmark Title | `23.5 px` | `~11.3 pt` |
| Borderless Address | `15.5 px` | `~7.4 pt` |
| 1-Line Caption | `17.2 px` | `~8.3 pt` |
| Map Interior Metro Badges | `10.2 pt` (at `11.24 in` map width) | `~6.9 pt` |
| Map Interior Street Labels | `8.0–8.4 pt` (at `11.24 in` map width) | `~5.5 pt` |

---

## 4. Exact Single-Page A4 PDF Export via Chromium / Edge Headless

Chromium's `--print-to-pdf` maps `@page { size: 210mm 297mm }` to **96 DPI (`793.7 × 1122.5 px`)**, whereas a `1240 × 1754 px` logical canvas is 150 DPI. Without explicit `@media print` scaling, the PDF overflows onto 2 pages.

Always include:
```css
@page {
  size: 210mm 297mm;
  margin: 0;
}
@media print {
  html, body {
    width: 210mm !important;
    height: 297mm !important;
    overflow: hidden !important;
    margin: 0 !important;
    padding: 0 !important;
  }
  .page {
    transform-origin: top left;
    transform: scale(0.6395); /* 1240*0.6395=793px, 1754*0.6395=1121.7px -> guaranteed 1 page */
    page-break-inside: avoid;
    break-inside: avoid;
  }
}
```
And always check `page_count == 1` programmatically and visually after export.

---

## 5. Physical Print Recommendations

- **Paper stock**: `120g–150g` warm uncoated paper (暖白道林纸 / 轻型纸 / 美术纸). Avoid glossy photo paper.
- **Scalebar check**. Compare the geodesic ground width with the physical width of the map inside the rendered PDF. Measure the printed bar independently. Browser scaling and page borders affect the final result. Report approximate scales as such.
