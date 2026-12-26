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

## 快速复用 · Quick Start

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
├── references/
│   ├── typography-and-layout.md       # 瑞士×东亚出版级字体、无边框目录与 A4 单页打印规则
│   └── palettes-and-styles.md         # 双色 Risograph 与去“用地分类图”感的极克制色卡库
├── scripts/
│   ├── geo_utils.py                   # GCJ-02/BD09 → 精确 WGS84、AOI 解析、真实大道闭环
│   ├── resolve_amap_route.py          # 高德 POI + 地铁站 + 真实步行导航轨迹抓取
│   ├── render_risograph_map.py        # 完整街廓分层渲染 + 大地线比例尺校验
│   └── build_editorial_sheet.py       # HTML/CSS → Edge/Chromium 300 DPI PNG + 单页 A4 PDF
└── works/
    └── 01-wuhan-hankou-risograph/     # Issue No.01 汉口漫游（配置、数据、300 DPI 图、A4 PDF）
```

## License

MIT © 2026 [Hatari130](https://github.com/Hatari130)
