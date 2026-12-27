# 街区在城市的什么位置

主图回答「沿哪条街走」，小图回答「这几条街在城里哪里」。小图只占左下栏上部。保留足够的江河、湖泊或片区名称帮助辨向，主图仍然聚焦能步行串起来的街巷。

## 武昌样例

在[技能目录](../SKILL.md)安装依赖后执行。默认离线读取[武昌数据](../assets/wuchang/)和[武汉水系](../assets/wuhan-locator.geojson)。每个版本使用自己的输出目录。

```bash
python -X utf8 scripts/draw.py --demo-wuchang --out proof/wuchang --print
python -X utf8 scripts/draw.py --demo-wuchang --show-route --out proof/wuchang-route --print
```

- 不加 `--print` 也会写出 `walk.svg`、`walk.html`、`locator.svg`、`walk.geojson`、`qa.json`，以及逐站说明、GPX 和核对表。加上后可查看 `walk_A4.pdf`、`walk.png` 和 `preview.png`。浏览器需本地中文字体。原稿用 Noto Sans SC 与 Artifakt Element。
- 调整这一期，先复制技能目录到工作区。在 [compose.py](../scripts/wuchang/compose.py) 调整插画、街名和索引，在 [miniatures.py](../scripts/wuchang/miniatures.py) 修改沿街立面。图名与指北针在 [base.py](../scripts/wuchang/base.py)，蛇山与京广线在 [hills.py](../scripts/wuchang/hills.py)。白色标题和左下角的小图在网页中可点。
- 本期主图 1∶7,000，真北向左 28°。高德步行共 2,727 米，从司门口黄鹤楼站 B 口到昙华林武胜门站 A 口。只给十个沿街停留点编号。高德分段里程、路线折线量算结果和纸上直线距离分别记录。

## 换一个街区

走[通用数据流程](data.md)，用 `--config` 指向独立项目。用武汉中心城区水系时，在配置里加入 `"locator": "wuhan"`。下面是最小配置，`data` 指向自己的 WGS84 GeoJSON。

```json
{
  "title": "街区名称",
  "data": "map.geojson",
  "locator": "wuhan",
  "north": 0
}
```

```bash
python -X utf8 scripts/draw.py --config my-walk/map.json --out my-walk/proof --print
```

- **实际出入口**　核准的起终点地铁口设 `kind: metro`，`endpoint` 分别为 `start`、`finish`。把出口写进站名。只知道车站位置时就写车站，省略 `endpoint`，不要补猜出口。若起点为地铁口，第一段 `from_no` 为 0、`to_no` 为 1。末站为地铁口时，从第 N 站走到 N+1。其他地标仍用 1 到 N 编号。相邻分段或里程缺失时不显示总步程。
- **区位和朝向**　主图可以沿街旋转。小图独立上北下南，以整条步行折线在当地米制坐标中的外接矩形中心定位。分段不全时一并纳入已核对的停留点和出入口。只标一个白边实心朱红圆点。省去地名引线、重复街区名、底框和编号。水系两端渐淡，地名避开红点。查看 `qa.json` 中的 `locator.center_wgs84` 和 `omitted_labels`，复核是否在正确的江岸、桥侧或街区。点位落在画幅外时调整区位图取景。
- **左下栏**　上方放区位图，下方紧凑排列交通信息。只列主图中确实存在的符号，步行线和它的图例同时开关。普通点缀不进入图例。武昌样例另有依据 OSM 绘制的京广铁路。右侧双语索引按列排，城市名与简短署名靠右下角。来源、核对过程和长说明放在网页或说明页。
- **换城市**　先找到当地真实地理参照。参考 [武汉 GeoJSON](../assets/wuhan-locator.geojson) 制作自己的城市小图，配置改为 `"locator": "city.geojson"`，相对配置文件定位。没有可信的城市参照时省略小图。沿用版式时需更换地域专属的立面、水系、地铁口、交通线和装饰。

## 自定义城市底图

[区位图模块](../scripts/city_locator.py) 读取 WGS84 的 FeatureCollection。河流用 LineString 或 MultiLineString，湖面用 Polygon 或 MultiPolygon。图形会简化，河流的 `properties.width` 是图面单位。贯穿南北的河流可设 `fade: vertical`，从西边入画的支流可设 `fade: west`。保留数据来源与署名。

| 顶层 layout 字段 | 含义 |
| --- | --- |
| city、latin | 城市名与可选拉丁字母短名 |
| center、origin | 投影中心经纬度及其在 326 × 149 小图中的纸面位置，origin 默认居中 |
| width_m | 小图覆盖的东西向宽度，单位为米 |
| labels | 每项为名称、x、y、类型、可选角度。类型为 town、river、tributary 或 lake |
| alternates | 以地名为键，值为备选的 x、y、可选角度组成的列表。避让红点时按顺序选用 |

## 复核

先分清高德兴趣点中心、导航入口与路边停留点，再将高德 GCJ-02 坐标换到 WGS84，与 OSM 道路、出入口、建筑和共享节点核对。沿分段折线取样，检查相邻段间隙、桥隧层级、校园通道和穿楼。数据不一致时记录采用哪个位置和原因。武昌的[核对代码](../scripts/wuchang/audit.py)和[八个路口](../scripts/wuchang/crossings.py)是本期的复现依据，其中的路段编号和误差基准仅适用于这条路线。

分别查看两版 PDF 的页面尺寸、实际标尺、标题留白、图例、索引末行和署名。用手机宽度打开 HTML，试点区位图、标题和索引，确认放大后能返回原站。
