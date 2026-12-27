# 从数据到印刷图

所有脚本相对本技能目录执行。使用 Python 3.10 以上版本。配置里的文件名相对配置文件，命令行路径相对当前工作目录。示例中的 `my-walk` 是独立工作目录。

## 安装和离线示例

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
python -X utf8 scripts/draw.py --demo --out my-walk/proof --print
python -X utf8 scripts/draw.py --demo-wuchang --out my-walk/wuchang --print
```

已安装 Edge 的 Windows 可跳过 Chromium 安装。中文印刷需要本地中文字体，如 Noto Sans CJK SC 或微软雅黑。只要 SVG、HTML、GeoJSON 和校验报告时省略 `--print`，无需浏览器。纯点线只依赖 pyproj，水域和裁切 OSM 数据还使用 Shapely。

## 先选步行范围

A4 整页横向在 1∶3,000 时约 630 米，在 1∶12,000 时约 2.52 公里。先围绕一组相邻的街巷选点。分母大于 15,000 时脚本给出范围提醒与候选分组，按地标间最大直线距离约 1.8 公里初分。街巷连通性需要另查。这个提醒属于图面设计建议，手动指定的比例仍可导出。

## 1. 准备数据

### 有高德搜索结果和路线文件

优先使用用户项目里已有的高德 Web 服务导出。可读取同仓库 `skills/risograph-walk-map/scripts/resolve_amap_route.py` 写出的两份 JSON。准备脚本离线工作，地标和路线分别从文件读取。按步行段的首尾名重排地标，核对同名地点、地铁站与入口。如果路线缺失，省略 `--route`，按点位顺序排列。

```bash
python -X utf8 scripts/prepare.py --title "沿江漫游" --subtitle "RIVERSIDE WALK" --amap pois.json --route legs.json --roads roads.geojson --water water_poly.geojson --out my-walk
```

- 点位 JSON 含 `pois` 和可选的 `metros`。每个点用 `input_name` 标识，支持 `resolved_name`、`needs_review`。高德原始 `lng_gcj02` 与 `lat_gcj02` 做迭代转换。只有 `lng_wgs84` 与 `lat_wgs84` 时直接使用。
- 路线 JSON 的 `legs` 每段需有 `from`、`to`、`coords_wgs84` 或 `coords_gcj02`。折线按经度、纬度排列。有完整 `distance_m` 才显示规划里程。WGS84 路线不会再做偏移转换。
- 可选 `--roads` 和 `--water` 接受本地 WGS84 GeoJSON。路网默认选择主要道路。重复使用 `--street 江汉路 --street 同兴里` 可指定全部保留的路名，包括特定支巷。用 `--water-name` 筛选水体。若无名步道连接街巷，按原始 ID 追加 `--way way/123`，可重复。脚本会保留共节点的短连接段，裁边时优先留出交点。指定白名单后，检查是否漏掉主干道或同名路段。
- 可用 `--north 25 --scale 16000` 覆盖默认方向与比例。脚本先裁切街道与水体，再建议街名字位。若大幅修改角度、比例或中心，用原始图层和新输出目录重新裁切。

### 有自选点位

```bash
python -X utf8 scripts/prepare.py --title "街区散步" --points places.geojson --roads roads.geojson --out my-walk
```

简单点集使用 `properties.name` 或 `name_zh`，按文件顺序编号。只把需要制图的公共字段放进工作文件。地理坐标需为 WGS84 经度在前。高德原始坐标请走上面的转换入口。

### 已有适合制图的 GeoJSON

可以直接写 `my-walk/map.json` 和对应的 `my-walk/map.geojson`。见 [汉口配置](../assets/hankou.json) 和 [汉口数据](../assets/hankou.geojson)。配置示例使用汉口数据里的路名与装饰名，替换为当地对象。

```json
{
  "title": "街区散步",
  "subtitle": "A WALK BY THE RIVER",
  "data": "map.geojson",
  "north": 0,
  "legend": [["subway", "地铁站", "Metro station"]]
}
```

已核实的地铁起终点可配置 `endpoint`。武汉中心城区可用 `"locator": "wuhan"`，其他城市用自己的区位数据。配置和示例见[区位图与出入口](locator.md)。

GeoJSON 根对象为 `FeatureCollection`。每个要素的 `properties.kind` 决定用途。

| kind | geometry | 属性 |
| --- | --- | --- |
| landmark | Point | `name`、连续整数 `stop_no`，可选 `name_en`、`icon`、`sign`、`caption`、`art` |
| metro | Point | `name`、可选 `name_en`，默认显示站名，`caption: false` 可关闭 |
| walking | LineString | 每对相邻地标一段，`from_no`、`to_no`、规划里程 `distance_m` |
| street | LineString 或 MultiLineString | `name` 和线宽 `width`，建议 8–25 个图面单位 |
| water | Polygon 或 MultiPolygon | 闭合水面，可带内环。大多数城市优先用此类型 |
| shore | LineString | 汉口示例用的特殊岸线。投影后需从左边缘到右边缘，水体向下延伸，底边为版面裁边 |

桥梁中心点可设 `"feature_type": "bridge"`，河上的桥点不会按普通地标落水报错。请先核对真实桥梁几何。在 `source` 保留来源。OSM 使用 `© OpenStreetMap contributors`，触发底部署名。用 `attribution` 标注其他来源。`source_note` 保留在 SVG 说明中。如需额外的纸面脚注，可显式设置 `print_note`。坐标转换推算结果与实际测量应分开表述。

## 2. 绘图和校样

```bash
python -X utf8 scripts/draw.py --config my-walk/map.json --out my-walk/proof --print
```

- `walk.svg` 是分层矢量图，文字可编辑。`walk.html` 可离线打开，点标题切换路线、点选编号与索引、按 Esc 复位。纸面显示路线时增加 `--show-route`。
- `walk.geojson` 保留点、地铁和路线，含源名称及复核标志。`qa.json` 报告方位、图示标尺、27 组距离检查、地标和路线端点间距、图面警告与打印结果。
- 印刷模式另有 `walk_A4.pdf`、`walk.png`（2480 × 3508，300 DPI）和 `preview.png`。使用实际大小打印，缩放后按图示标尺量距。
- 本地椭球方位等距投影适合街区尺度。若远离图心造成比例变化超出容差，分成多张。单张图最多 18 个地标，加区位图或独立图例时最多 12 个。
