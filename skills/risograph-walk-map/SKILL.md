---
name: risograph-walk-map
description: 制作以完整街廓、步行路线、双色孔版印刷效果与文字目录为主的城市漫游图。适合按道路闭环或 AOI 划定范围的 A4 散步地图、汉口孔版地图和两色印刷街区导览。Use for risograph-style neighborhood maps and editorial walking sheets.
---

# 双色孔版漫游图

从街廓和步行次序开始排版。先打开用户选定的原图和数据，确认画幅和保留内容。命令相对本技能目录。每个新项目单独存放，保留已确认的原稿。

## 1　确定画面范围

选择能步行串联的一组地点，通常 8 至 10 个。现有汉口示例从江汉关博物馆走到粤汉码头。给每站准备短名称、门牌和一句能在现场观察到的细节。

将[汉口配置样例](assets/hankou.json)复制到新目录并命名为 `config.json`。设定城市、起终点、`stops`、可选 `metros`、印刷标题和输出文件名。替换示例里的投影带、地图中心、取景高度、路名注记与码头信息，不适用的装饰直接删去。按[两色配色参考](references/palettes-and-styles.md)设定底纸、主色、浅色与强调色。

- **道路围合**。设置 `boundary.mode` 为 `real_roads`，填写边界道路、需要参与围合的水面和内部种子点。核实 `seed_poi` 与配置的检索名一致。延伸道路只用于构造闭环，检查延伸后是否选中相邻街区。
- **范围面**。设为 `aoi_file` 并给出相对作品目录的 `aoi_path`。输入要带正确的坐标参考。高德坐标先转换成 WGS84，可用 `scripts/geo_utils.py` 中的 `parse_amap_aoi_shape` 整理边界。

## 2　核对点位与步行规划

已有同一项目的地标和逐段路线 JSON 时，复核其顺序后跳到制图。需要联网规划时，先在本机设置 `AMAP_KEY`，或将[密钥模板](config.example.json)复制为本技能目录的 `config.local.json`。请勿输出密钥。

```bash
python -X utf8 scripts/resolve_amap_route.py --config path/to/work/config.json
```

脚本按地标顺序查询高德，转换坐标并保存路线。检索结果要对照入口、河岸、街道和同名建筑核实。比较步行段与直线距离，检查每段是否连贯。缺少路段时先补数据，不用直线或样例里程代替。

## 3　绘制街廓

安装 [Python 依赖](requirements.txt)，准备同一地区的 `roads.geojson`、`railways.geojson`、`water_poly.geojson` 与 `green_poly.geojson`。路网应含 `name` 和 `highway`，铁路要能按名称识别。检查当地字体，原版使用 Windows 上的思源宋体、汉仪新人文宋、Artifakt Element。

```bash
python -X utf8 scripts/render_risograph_map.py --config path/to/work/config.json --osm-dir path/to/osm
```

脚本先按道路和水面分割图幅内街廓，再用代表点判断整块是否在焦点区内。用实色强调主要街区、网点表示绿地、浅色保留周围街道。查看 `outputs/_pure_map.png`，核对边界、步行路线、编号、地铁、标注和跨河关系。

## 4　排版与印刷

阅读[字体与版面规则](references/typography-and-layout.md)。使用本机 Edge、Chromium 或 Chrome 导出。版面为 1240 × 1754 单位，目录与地图的高度需要配合站点数量调整。

```bash
python -X utf8 scripts/build_editorial_sheet.py --config path/to/work/config.json
```

输出目录包含浏览器排版文件、2480 × 3508 PNG 和单页 A4 PDF。PDF 的地图底图是栅格，标题、目录和标尺由浏览器排印。HTML 中的本地字体路径与中间图用于校样，不随作品发布。

打开 PNG 与 PDF，逐一检查字体、双栏目录、标注遮挡、页数和纸幅。用 `_route_meta.json` 中的图幅实地宽度、PDF 内地图的纸上宽度和成图标尺复核比例。版面比例有近似或手工变化时，明确说明或省略定比分母。标注数据来源，将地理定位、插画与实地导航的适用范围分别说明。
