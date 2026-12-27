# 02　汉口漫游 · 街区插画

[漫游制图志](../../../README.md)　/　[漫游地图](../README.md)　/　武汉 · 汉口　/　A4　/　1∶12,000

从江汉关走到粤汉码头，途中经过保元里、咸安坊、巴公房子和黎黄陂路。编号与 [第一期](../hankou-risograph/README.md) 的步行顺序一致。

[同款插画技能](../../../skills/illustrated-walk-map/SKILL.md) · [SVG 图标图册](../../../skills/illustrated-walk-map/assets/icons.svg) · [换城制图指南](../../../skills/illustrated-walk-map/references/data.md)

[单页矢量 PDF](outputs/hankou_schematic_guide_v5_A4.pdf) · [可编辑 SVG](outputs/hankou_schematic_guide_v5_editable.svg) · [转曲 SVG](outputs/hankou_schematic_guide_v5.svg) · [300 DPI 高清 PNG](outputs/hankou_schematic_guide_v5.png) · [离线交互图](outputs/hankou_schematic_guide_v5.html) · [点位和路线 GeoJSON](outputs/hankou_schematic_guide_v5.geojson)

<p align="center">
  <a href="outputs/hankou_schematic_guide_v5.png"><img src="https://cdn.jsdelivr.net/gh/Hatari130/flnerie-mapping@main/assets/gallery/02-hankou-illustrated.png?v=37923cc3f00c" width="600" alt="汉口漫游 V5，沿江街区、十处地标和长江"></a>
</p>

[高清预览](outputs/hankou_schematic_guide_v5_preview.png)　·　[上一期 · 汉口孔版](../hankou-risograph/README.md)　·　[下一期 · 昙华林＋粮道街](../wuchang-tanhualin/README.md)　·　[作品总目](../../README.md)

## 印刷与交互

建议用 A4 竖版、120–160 克哑光纸，以「实际大小」或 100% 打印 PDF。图上 1 厘米约合实地 120 米。右上角 500 米标尺在成品中长约 41.67 毫米。真北从纸面正上方顺时针偏转约 54.9°。缩放后可用图示标尺估距。

将 HTML 文件下载到本地，用浏览器打开。点击网页左上角的「汉口漫游」显示或隐藏九段步行路线，点击编号或下方索引可以互相对照。鼠标停在圆标上可查看经纬度，按 Esc 复位。SVG 中的路线为独立隐藏图层。咸安坊、巴公房子和三处地铁站的标牌距圆标下缘约 1 毫米。图上其余地名可按编号查页下索引。

## 位置与距离

编号圆心和地铁标记圆心采用项目本地保存的[高德点位](../hankou-risograph/data/hankou_amap_pois.json)。[高德步行规划](../hankou-risograph/data/hankou_amap_walking_route.json)九段返回里程合计 5,668 米。地标和步行段端点可能有差别，最大的间距约 33 米，位于 9 号坤厚里。10 号点对应粤汉码头售票处。地铁标记代表车站，具体出入口另查。原始搜索结果有 8 处地标带复核标记，GeoJSON 中的 `source_review_flag` 保留了这一信息。坐标未经现场测量。

白色道路及长江汉口岸线来自本地 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 数据。为保持阅读清晰，只选取了部分道路，并简化了线形。道路宽度、建筑、船只与小吃插画不按比例，江面下缘是版面裁边。用编号圆心之间的距离估计直线距离，实际行走请参考步行路线。

本地 OSM 图层可用于交叉核对部分地点。1 号的高德点位落在江汉关大楼轮廓内。5 号落在小巴公轮廓内，离大巴公轮廓约 3.6 米。2 号江汉路步行街、7 号黎黄陂路和 8 号同兴里的点位距 OSM 同名道路中心线分别约 2.5、1.3 和 0.4 米。4 号咸安坊和 9 号坤厚里附近缺少同名建筑轮廓，巷道数据也不完整。这些点按高德记录绘制，未移到附近的主干道上。

高德 GCJ-02 数据用项目迭代算法转换为 WGS84。对旧路线文件先还原原始六位小数坐标，逐点确认旧算法能无损复现存档，再统一转换。路网、岸线、点位和路线均使用 WGS84 / UTM 50N（EPSG:32650）投影，按图面中心的椭球距离校正比例。GeoJSON 采用 WGS84 经纬度，包含图上的 10 个地标、3 个地铁站和 9 段路线。坐标转换复核只验证图面与数据之间的一致性。

## 两种复用方式

**通用技能**可以单独下载。在技能目录运行 `python -X utf8 scripts/draw.py --demo --out proof --print` 可用本机中文字体重绘。新版技能沿用汉口的点位、街巷和比例，左下角改用武汉区位图。旧版图例保存在本页的 V5 原稿中。新城市从自备的点位和 OSM 数据开始。

**原版 V5** 的 SVG 生成器保留手绘标题、精确字形和纸纹。需要 Python 3.10 以上版本、fontTools、Playwright、PyMuPDF 与 Edge 或 Chromium，使用本机 Noto Sans SC 和 Artifakt Element。字体文件没有随仓库分发。需要检查字体时见 `plate.py` 的查找路径，或设置 `HANKOU_FONTS`。直接查看转曲版和 PDF 无需安装字体。

### 重新生成 V5

直接运行 `python -X utf8 render.py --mapped` 即可读取 `data/hankou-a4.json`，生成文件在 `outputs`。将当前成果复制到原项目图库，可运行 `python -X utf8 render.py --mapped --mirror ../../../../wuhan_svg_schematic`。用 `python -X utf8 verify_mapped.py` 对照导出的两套 SVG 与 GeoJSON，检查指北针、比例、点位和标牌。PDF 的页数、画幅和标尺长度在导出时自动检查。

如需从本地数据重建坐标缓存，先运行 `python -X utf8 project_map.py`。读取上面的两个高德文件以及 `../../../../wuhan_travel_maps/data/osm/` 下的 `roads.geojson` 和 `water_poly.geojson`，需安装 pyproj、pyogrio、geopandas 和 shapely 2。普通导出可跳过重建。图层另存时可用 `--osm-dir` 指定路径。

<details>
<summary>早期版本、图形来源与脚本说明</summary>

### 较早的 V3 方形版与 V4 竖版

[本地高德步行路线](../hankou-risograph/data/hankou_amap_walking_route.json) 九段长度之和为 5,668 米，图面取约 5.7 公里。街网参考 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 和项目内的原图。街道经过拉直、删减，江岸与站位也做了简化。示意图不按比例绘制，不适合直接导航。热干面、豆皮、咖啡和汽水是街区生活的小插图，不标示具体商户。

图标由 SVG 几何图形绘制。建筑造型参考了[江汉关与汉口老建筑](https://sw.wuhan.gov.cn/xwdt/gzdt/202509/t20250904_2643497.shtml)、[巴公房子](https://www.wuhan.gov.cn/zjwh/whly/202510/t20251029_2668680.shtml)与[咸安坊](https://m.cnhubei.com/content/2023-08/17/content_16432538.html)的公开图片，成图不包含任何外部图片。

### 修改和导出

`config.json` 存放配色、站名和早期示意图的编号位置，`data/walk.json` 保存路线顺序与里程。`mapped.py` 排列 V5 的地理图层与插画，`pocket.py` 排列方形版街道和索引，`minis.py` 绘制各站插画，`plate.py` 处理 SVG 元素与字形，`viewer.html` 是离线页面模板。

长江图层与 A4 排版见 `riverside.py`。运行 `python render.py --a4` 可导出 V4，运行 `python render.py` 可导出 V3。GitHub 画廊收录最新 V5，旧版输出保留在本地。修改原始插画后，`python -X utf8 export_kit.py` 可从 V5 生成独立技能的图标图册和汉口示例。该步骤会更新技能中的同名资源。

</details>
