<div align="center">

# Flânerie Mapping · 漫游制图志

**以 Mapping 重回漫游（Flânerie）精神 —— 个人城市制图作品集 & 可复用出版级地图 Skill**

<p>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-1168B8.svg"></a>
  <img alt="Print Ready" src="https://img.shields.io/badge/Print-300%20DPI%20A4%20Vector%20PDF-DF3B36.svg">
  <img alt="Agent Skill" src="https://img.shields.io/badge/Agent-Skill%20Ready-111111.svg">
</p>

</div>

> 不同于算法驱动的“网红打卡攻略”，**Flânerie Mapping** 试图用严谨的地理数据与独立出版物级别的平面排版，把一座城市的街廓肌理、真实边界与步行尺度印在纸上——既是一套可以持续扩充的个人城市地图档案馆，也是一套沉淀下来的可复用 **Agent Skill**（见 [SKILL.md](SKILL.md)）。

---

## 作品档案 · Works Gallery

### Issue No.02 · 汉口漫游 · A4 插画版

同一条散步路线，试着用白色街道、几栋老建筑和一条蓝色的长江来讲。沿着十个圆标，从江汉关博物馆走到粤汉码头售票处。点开离线地图的标题，能看到沿街巷转弯的步行线。

<p align="center">
  <a href="works/02-hankou-illustrated-walk/outputs/hankou_schematic_guide_v5.png">
    <img src="works/02-hankou-illustrated-walk/outputs/hankou_schematic_guide_v5.svg" alt="汉口漫游插画版，浅青街区、白色路网与长江岸线" width="680" />
  </a>
</p>

**A4 竖版 · 1∶12,000 · 步行规划 5.7 公里**　地标和路线使用高德数据，路网和汉口岸线取自 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。圆心标示位置，插画与道路宽度经过设计。打印时选「实际大小」，500 米标尺长约 41.67 毫米。

[印刷 PDF](works/02-hankou-illustrated-walk/outputs/hankou_schematic_guide_v5_A4.pdf) · [可编辑 SVG](works/02-hankou-illustrated-walk/outputs/hankou_schematic_guide_v5_editable.svg) · [高清 PNG](works/02-hankou-illustrated-walk/outputs/hankou_schematic_guide_v5.png) · [离线 HTML](works/02-hankou-illustrated-walk/outputs/hankou_schematic_guide_v5.html) · [作品与坐标说明](works/02-hankou-illustrated-walk/README.md)

#### 使用插画地图技能

[illustrated-walk-map](skills/illustrated-walk-map/SKILL.md) 可独立安装，包含 [20 个街区图标](skills/illustrated-walk-map/assets/icons.svg)、[8 个江南图标](skills/illustrated-walk-map/assets/jiangnan.svg)、[汉口离线样例](skills/illustrated-walk-map/assets/hankou.json)、真北与比例尺计算、标牌避让、印刷检查和交互导出。可对 Codex 说「请安装 https://github.com/Hatari130/flnerie-mapping/tree/main/skills/illustrated-walk-map 里的技能」。

> 用 `$illustrated-walk-map` 做一张老街漫游图。用浅青底和白色街道，把本地建筑画成小插画，序号下面放地名。核对真北和比例尺，导出 A4 PDF、SVG 和离线地图。

在仓库根目录可直接运行下面的示例。使用 Python 3.10 以上版本和本地中文字体。汉口样例无需密钥。只导出 SVG、HTML 和 GeoJSON 时可省略浏览器安装和 `--print`。

```bash
python -m pip install -r skills/illustrated-walk-map/requirements.txt
python -m playwright install chromium
python -X utf8 skills/illustrated-walk-map/scripts/draw.py --demo --out proof --print
```

插画版适合一个步行街区、几条小巷或一段河岸。A4 版可先试 1∶3,000 到 1∶12,000。地点跨区时脚本会建议分图。换城市请看[数据与命令](skills/illustrated-walk-map/references/data.md)和[图面与校样](skills/illustrated-walk-map/references/design.md)。运行 `python -m unittest discover -s tests` 可验证地理和排版逻辑。设置环境变量 `PRINT_QA=1` 并安装 Pillow 后会额外检查浏览器打印和网页交互。

---

### Issue No.01 — 汉口漫游 · Hankou Walk（双色孔版 Risograph A4 版）

- **空间范围**：武汉汉口历史风貌核心区，严格沿 **江汉路 — 京汉大道（轻轨 1 号线）— 三阳路 — 长江** 四条真实物理边界围合（`2.775 km²`，全量完整街廓，零切碎街块）
- **坐标准度**：10 处历史地标 + 4 座地铁换乘站均经高德 Web API 精确检索并迭代反算至 WGS84
- **真实步程**：高德真实步行导航实测 **`5.7 km`**（沿着真实街巷与小巷，无穿墙直线与公园绕行）
- **印刷规格**：`1 : 20,000`（WGS84 椭球大地线校验误差 `0.07%`）· 单页 A4 矢量 PDF（推荐 120g 暖白道林纸打印）
- **图纸直达**：[300 DPI 高清图 PNG](works/01-wuhan-hankou-risograph/outputs/C3_hankou_risograph.png) · [单页矢量打印 PDF](works/01-wuhan-hankou-risograph/outputs/C3_hankou_risograph_A4.pdf) · [作品档案说明](works/01-wuhan-hankou-risograph/README.md)

<p align="center">
  <a href="works/01-wuhan-hankou-risograph/outputs/C3_hankou_risograph.png">
    <img src="works/01-wuhan-hankou-risograph/outputs/C3_hankou_risograph_preview.jpg" alt="Issue No.01 汉口漫游 C3 Risograph" width="760" />
  </a>
</p>

---

## 为什么把这套制图流程沉淀成 Skill？

做一张既**地理严谨**又**像独立书店印刷品一样耐看**的地图，有四个常见死穴——本项目把它们的解法彻底工程化、可复用化：

| 痛点 | 本项目解法 | 对应模块 |
|---|---|---|
| **OSM 中文地标漂移、缺门牌** | 接入高德 POI 检索 + 精确迭代反算 `GCJ-02 → WGS84`，并输出可人工复查的 JSON | [`scripts/resolve_amap_route.py`](scripts/resolve_amap_route.py) |
| **高亮街区边界靠手画、乱切街块** | 先用全城路网抠出所有完整街廓，再按真实大道闭环或高德/百度 AOI 多边形整体归类，**零碎块** | [`scripts/geo_utils.py`](scripts/geo_utils.py) · [`scripts/render_risograph_map.py`](scripts/render_risograph_map.py) |
| **Python 排字有浓重 PPT/GIS 味** | 彻底分离制图与排版：GeoPandas 出纯地图，HTML/CSS 调本地思源宋体 × 汉仪新人文宋 × Artifakt Element 渲染 | [`scripts/build_editorial_sheet.py`](scripts/build_editorial_sheet.py) · [`references/typography-and-layout.md`](references/typography-and-layout.md) |
| **配色容易像“城乡规划用地分类图”** | 整理了双色孔版印与 4 套极克制建筑/单色墨印配方（诺利炭灰、焙茶牛皮纸、北欧雾蓝、建筑图底肌理） | [`references/palettes-and-styles.md`](references/palettes-and-styles.md) |

---

## 双色孔版地图 · Quick Start

### 1. 安装依赖与配置 Key

```bash
pip install -r requirements.txt
cp config.example.json config.local.json
```

在 `config.local.json` 中填入你的高德 Web 服务 API Key（或设置环境变量 `AMAP_KEY`）。`config.local.json` 已被 `.gitignore` 忽略，不会上传。

### 2. 三步生成一张新的城市漫游图

```bash
# ① 解析地点、地铁站与高德真实步行轨迹（WGS84）
python scripts/resolve_amap_route.py --config works/01-wuhan-hankou-risograph/config.json

# ② 渲染真实大道/AOI 完整街廓纯地图层
python scripts/render_risograph_map.py --config works/01-wuhan-hankou-risograph/config.json --osm-dir <path-to-osm-geojson-dir>

# ③ 合成 300 DPI PNG 与校验单页 A4 矢量 PDF
python scripts/build_editorial_sheet.py --config works/01-wuhan-hankou-risograph/config.json
```

### 3. 作为 Agent Skill 使用

直接将本仓库目录（包含 `SKILL.md`、`scripts/`、`references/`）放入你的本地 Skills 目录即可触发；完整工作流规范见 [SKILL.md](SKILL.md)。

---

## 仓库结构

```text
flnerie-mapping/
├── README.md                          # 作品画廊与项目总览
├── SKILL.md                           # Agent Skill 定义与标准制图工作流
├── config.example.json                # 高德 API Key 配置模板
├── requirements.txt                   # Python 依赖
├── skills/illustrated-walk-map/       # 独立插画技能、图标、数据样例与导出工具
├── tests/                             # 坐标、交互与印刷测试
├── references/
│   ├── typography-and-layout.md       # 瑞士×东亚出版级字体、无边框目录与 A4 单页打印规则
│   └── palettes-and-styles.md         # 双色 Risograph 与去“用地分类图”感的极克制色卡库
├── scripts/
│   ├── geo_utils.py                   # GCJ-02/BD09 → 精确 WGS84、AOI 解析、真实大道闭环
│   ├── resolve_amap_route.py          # 高德 POI + 地铁站 + 真实步行导航轨迹抓取
│   ├── render_risograph_map.py        # 完整街廓分层渲染 + 大地线比例尺校验
│   └── build_editorial_sheet.py       # HTML/CSS → Edge/Chromium 300 DPI PNG + 单页 A4 PDF
└── works/
    ├── 01-wuhan-hankou-risograph/     # Issue No.01 汉口漫游 · 双色孔版
    └── 02-hankou-illustrated-walk/    # Issue No.02 汉口漫游 · SVG 插画版
```

## License

MIT © 2026 [Hatari130](https://github.com/Hatari130)

代码与原创图形按 MIT 许可提供。地图数据保留各自的来源和条款。OSM 路网和水域来自 [OpenStreetMap contributors，ODbL](https://www.openstreetmap.org/copyright)。汉口地标与步行规划来自高德地图。仓库不包含字体文件或高德密钥。
