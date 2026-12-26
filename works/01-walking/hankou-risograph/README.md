# 01　汉口漫游 · 双色孔版

[漫游制图志](../../../README.md)　/　[漫游地图](../README.md)　/　武汉 · 汉口　/　A4　/　约 1∶20,000

从江汉关的钟楼出发，走进保元里和咸安坊，再沿江走到粤汉码头。钴蓝色块是街廓，朱红虚线串联十个停留点。对照[同一路线的插画版](../hankou-illustrated/README.md)，可以看到同一座建筑在两种比例下的位置。

[印刷 PDF](outputs/C3_hankou_risograph_A4.pdf)　·　[300 DPI PNG](outputs/C3_hankou_risograph.png)　·　[预览图](outputs/C3_hankou_risograph_preview.jpg)　·　[双色孔版技能](../../../skills/risograph-walk-map/SKILL.md)

<p align="center">
  <a href="outputs/C3_hankou_risograph.png"><img src="https://cdn.jsdelivr.net/gh/Hatari130/flnerie-mapping@main/assets/gallery/01-hankou-risograph.png?v=47eeda13e705" alt="汉口历史街区的钴蓝街廓与朱红步行路线" width="600"></a>
</p>

## 怎么读这张图

江汉路、京汉大道、三阳路与长江围出约 2.775 平方公里的焦点区。由道路和水面先分出街廓，再按内部代表点判断归属。焦点区内有 139 块实色街廓与 17 块网点绿地，外围以 231 块浅蓝街廓衬托。

[© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 提供路网、水域、铁路与绿地数据。[高德点位](data/hankou_amap_pois.json)包括 10 处地标和 4 座地铁站。[高德步行规划](data/hankou_amap_walking_route.json)共 9 段，合计 5,668 米。地标检索结果与实际入口可能有差异，保留了源数据的复核提示。

## 印刷

原作标称比例为 1∶20,000。单页 PDF 包含栅格底图与排印文字。按实际大小打印时，500 米标尺在 PDF 内约长 24.70 毫米，标称值为 25 毫米。图幅横向实地宽约 3,859 米，PDF 内地图宽约 189.51 毫米。请按图示标尺估距。推荐 120–150 克暖白纸。

## 重绘

以仓库根目录为起点，准备[所需图层](../../../shared/osm/README.md)和[字体](../../../shared/typography/README.md)。保留原稿时先把作品目录复制到工作区，以下示例将副本放在 `proof/risograph`。

```bash
python -m pip install -r skills/risograph-walk-map/requirements.txt
python -c "from shutil import copytree; copytree('works/01-walking/hankou-risograph','proof/risograph',ignore=lambda p,n: ['outputs'])"
python -X utf8 skills/risograph-walk-map/scripts/render_risograph_map.py --config proof/risograph/config.json --osm-dir path/to/osm
python -X utf8 skills/risograph-walk-map/scripts/build_editorial_sheet.py --config proof/risograph/config.json
```

将 `path/to/osm` 换成实际图层目录。原作[配置](config.json)与点位、路线已经收录，复用这些文件时无需重新调用高德。重绘版的字体与街廓取决于本机环境和数据版本。

[回到总目](../../README.md)　·　[下一期 · 汉口插画](../hankou-illustrated/README.md)
