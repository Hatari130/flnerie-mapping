# 街区数据与出图

命令相对技能目录。Python 3.10 以上，运行 `python -m pip install -r requirements.txt`。已有 Edge 或 Chromium 即可出印刷稿，必要时运行 `python -m playwright install chromium`。默认 SVG 阶段不启动浏览器。打印模板在内存中使用离线 Chromium 排印，不写网页文件。

## 选择入口

已经有地图配置时直达最后一步。项目目录独立于技能，数据文件名相对 `map.json`，命令行输入路径相对当前目录。换街区使用新的数据目录，避免将上期商户、手写字、街道或角度带入下一张。

### 跨城市选源

新街区只创建自己的 `map.json`、`map.geojson` 与地方素材。非中国大陆地区用当地权威点位或核准的 OSM Point，以 WGS84 为准，直接进入 `--points`。`--bbox` 可独立获取 OSM 道路，不需要高德配置。使用 [通用建筑与本地 SVG](components.md) 和所在城市的区位底图。用 `--locator` 指定当地文件，缺少可靠底图时省略。地理位置、地标名称和署名随项目变化。

### 采集缺少的数据

[collect.py](../scripts/collect.py) 可单独查高德候选点、指定 ID 的入口或 OSM 地物。高德凭证从 `AMAP_KEY` 或 `MAP_CONFIG` 指向的本地 JSON 的 `amap.api_key` 读取。不要把凭证放进聊天、脚本、输出、Git 或日志。已有本地文件时优先复用。样例中的边界依次为西、南、东、北，采用 WGS84。

```bash
python -X utf8 scripts/collect.py --city 420100 --query "山海关路" --query "郝梦龄路" --bbox 114.2963 30.6001 114.3132 30.6130 --out district/raw
python -X utf8 scripts/collect.py --poi-id B0FFG8NYWU --out district/details
```

可离线处理高德原始 POI 响应、按检索词保存的结果或按 ID 保存的详情，以及 Overpass `out body geom` 的数据。

```bash
python -X utf8 scripts/collect.py --amap-file local/places.json --overpass-file local/area.json --out district/raw
```

- `candidates.geojson` 保留候选地点原名、地址和 ID。地点中心与可选的 `entrance_wgs84` 分开。按名称、分店、地址、真实街角筛选后另存 `reviewed.geojson`。需要标入口时将核准入口坐标写入 Point。确认后再清除 `source_review_flag`，地铁设为 `kind=metro`。不把整批候选自动当成图上商户。
- `roads.geojson` 保留道路原始顶点和 OSM ID。`context.geojson` 含采集到的站口、建筑、轨道、绿地和闭合水面，供比对。大型河湖的多边形关系另取完整水面 GeoJSON。联网请求只在显式给出检索条件或边界时进行。
- 保留地点和街角的核对依据。咖啡杯、花束等纯装饰不能代替商户记录。

### 整理真实点位和路网

```bash
python -X utf8 scripts/prepare.py --points district/reviewed.geojson --roads district/raw/roads.geojson --title "街区漫游" --locator wuhan --street "郝梦龄路" --street "山海关路" --street "长春街" --street "胜利街" --out district/map
```

也可用 `--amap local/places.json` 替代 `--points`。此处高德项目格式为 `pois` 和可选 `metros` 两个数组，元素含 `input_name` 及 `lng_gcj02`、`lat_gcj02` 或 `lng_wgs84`、`lat_wgs84`。输入次序用于索引。高德坐标只转换一次。

[prepare.py](../scripts/prepare.py) 创建 `map.json` 与 `map.geojson`，再次微调直接编辑这两个文件。用 `--north` 控制真北角度，`--scale` 给比例尺分母。`--street` 按原名可重复指定，优先补齐街区小路。`--way way/123` 保留无名连接。`--water` 读取水面，`--water-name` 指定名称。[network.py](../scripts/network.py) 从原始路网选择真实连接段、裁切和简化，避免连接彼此仅靠近的路口。路名自动排布是起稿，密集街区对照原图再调整。

## 直接使用地图配置

```json
{
  "title": "街区漫游",
  "subtitle": "WUHAN",
  "data": "map.geojson",
  "locator": "wuhan",
  "north": -40,
  "scale": 4000
}
```

`center` 可指定 WGS84 经纬度。不指定时按点位范围取景。异地使用自己的[区位图](locator.md)。GeoJSON 根对象为 `FeatureCollection`，`properties.kind` 决定用途。

| kind | geometry | 属性 |
| --- | --- | --- |
| landmark | Point | `name`、连续整数 `stop_no`，可选 `name_en`、`icon`、`sign`、`caption`、`art` |
| metro | Point | `name`、可选 `name_en`，`caption` 可关闭站名 |
| street | LineString 或 MultiLineString | `name`、线宽 `width` |
| water | Polygon 或 MultiPolygon | 闭合水面，可有内环 |
| shore | LineString | 横跨图面、向下延伸的岸线，仅适用于汉口样例那样的取景 |

`feature_type` 设为 `bridge` 之前先核对桥梁。`source` 记录来源，OSM 使用 `© OpenStreetMap contributors` 触发署名。`attribution` 可注明其他来源，`source_note` 用于 SVG 说明。

## 快速校样和印刷

```bash
python -X utf8 scripts/draw.py --config district/map/map.json --out district/proof
python -X utf8 scripts/draw.py --config district/map/map.json --out district/proof --print
```

首条仅写 `walk.svg` 和内部 `qa.json`。定稿加 `--print`，生成 `walk.png`（2480 × 3508，300 DPI）、`preview.png` 和 `walk_A4.pdf`。交付时用地图名命名。只修改地点文字、插画或版面时重复运行 `draw.py` 即可。地图若使用字体替代，务必检查中英文字宽和招牌。
