# 03　夫子庙漫游 · 街区插画

[漫游制图志](../../../README.md)　/　[漫游地图](../README.md)　/　南京 · 秦淮　/　A4　/　1∶3,000

一张纸横跨 630 米。北岸是大成殿和江南贡院，南岸是大石坝街和乌衣巷。沿着河找一遍来燕桥、文德桥和文源桥，再把两岸的巷子连起来读。

[印刷 PDF](outputs/walk_A4.pdf)　·　[可编辑 SVG](outputs/walk.svg)　·　[300 DPI PNG](outputs/walk.png)　·　[离线 HTML](outputs/walk.html)　·　[点位 GeoJSON](outputs/walk.geojson)

<p align="center">
  <a href="outputs/walk.png"><img src="https://cdn.jsdelivr.net/gh/Hatari130/flnerie-mapping@main/assets/gallery/03-nanjing-fuzimiao.png?v=0b5aa07b2179" width="600" alt="秦淮河两岸的三座桥、夫子庙和乌衣巷"></a>
</p>

[高清预览](outputs/preview.png)　·　[同款插画技能](../../../skills/illustrated-walk-map/SKILL.md)　·　[上一期 · 汉口插画](../hankou-illustrated/README.md)

## 范围和位置

以实际大小打印 PDF，100 米标尺长 33.33 毫米。图上真北向右偏 22°。8 个编号对应下方索引。没有使用高德步行规划，图中不标推荐路线或累计步程。将 HTML 下载到本地后，可点选编号和索引。

道路、水面和地标取自 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，采用 WGS84 经纬度。街道和桥梁的圆心落在所选路段中点，建筑圆心落在轮廓内的代表点，实际入口可能有别。图中保留 34 条路段，路宽和建筑小图按阅读需要绘制。

## 贡院街的两端

[![环岛与平江府路交点](https://cdn.jsdelivr.net/gh/Hatari130/flnerie-mapping@main/works/01-walking/nanjing-fuzimiao/outputs/gongyuan-junctions.png?v=3761940b5707)](outputs/gongyuan-junctions.png)

西端的[环岛](https://www.openstreetmap.org/way/1347744449)旁保留[步道](https://www.openstreetmap.org/way/1523561700)、[支路](https://www.openstreetmap.org/way/1523561701)和[过街段](https://www.openstreetmap.org/way/1523561709)。东端将[贡院街](https://www.openstreetmap.org/way/585539415)与平江府路的交点完整收入图框。水面绘制时合并了相邻的面，保留原始水岸。

## 离线重绘

从仓库根目录运行以下命令。只需[版面配置](map.json)与[街区图层](map.geojson)，无需整城数据。为保留原稿，示例输出到 `proof/fuzimiao`。

```bash
python -m pip install -r skills/illustrated-walk-map/requirements.txt
python -m playwright install chromium
python -X utf8 skills/illustrated-walk-map/scripts/draw.py --config works/01-walking/nanjing-fuzimiao/map.json --out proof/fuzimiao --print
```

[打印和路口检测](outputs/qa.json)　·　[回到总目](../../README.md)
