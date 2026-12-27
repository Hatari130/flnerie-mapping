# 03　昙华林＋粮道街

[漫游制图志](../../../README.md)　/　[漫游地图](../README.md)　/　武汉 · 武昌　/　A4　/　1∶7,000

从司门口黄鹤楼站 B 口出来，沿青龙巷走到得胜桥。早饭可以选油饼包烧麦、原汤水饺或三鲜豆皮。过棋盘街，左转进云架桥，再往西沿昙华林看红砖立面、拱廊和教堂。

[单页 PDF](outputs/tanhualin-a4.pdf)　·　[步行线 PDF](outputs/tanhualin-route-a4.pdf)　·　[高清 PNG](outputs/tanhualin.png)　·　[带路线 PNG](outputs/tanhualin-route.png)　·　[可编辑 SVG](outputs/tanhualin.svg)　·　[离线交互图](outputs/tanhualin.html)

<p align="center">
  <a href="outputs/tanhualin.png"><img src="https://cdn.jsdelivr.net/gh/Hatari130/flnerie-mapping@main/assets/gallery/03-wuchang-tanhualin.png?v=430c03ffd9bb" width="560" alt="武昌老城的十站步行图。昙华林在上方，粮道街穿过中央，南侧是蛇山与京广铁路。"></a>
</p>

[逐站走法与核对记录](guide.md)　·　[武汉区位图](outputs/locator.svg)　·　[点位和路线 GeoJSON](outputs/walk.geojson)　·　[步行 GPX](outputs/walk.gpx)

也可[打包下载全部作品和制图技能](https://github.com/Hatari130/flnerie-mapping/archive/refs/heads/main.zip)。解压后打开 `works/01-walking/wuchang-tanhualin/outputs/tanhualin.html` 即可离线看图。

## 读这张图

- **位置**　左下角的小图上北下南。两江交汇处往东南，长江东岸的红点就是这次步行的街区。主图为顺着街巷展开，真北在正上方偏左 28°。
- **沿途**　地铁 5 号线司门口黄鹤楼站 B 口出发，昙华林武胜门站 A 口结束。十个编号连起十一段步行。高德规划合计 2,727 米，约 36 分钟，另留排队、停留和参观时间。找店请对照编号，散落的小吃和饮料是装饰。
- **交互**　下载 HTML 后用浏览器打开。点左下角放大区位图，点白色标题开关步行线。序号、建筑和地铁口都能点选。图面可离线查看，外部导航需要联网。
- **印刷**　PDF 按 A4 竖版、实际大小打印。主图 1 厘米约合 70 米，300 米标尺长约 42.86 毫米。插画、街道宽度和区位图另作示意。

## 数据与核对

2026 年 12 月 27 日保存的高德地点、出入口和分段步行结果，换算到 WGS84 后与同日的 OpenStreetMap 街巷和建筑核对。区位图采用 12 月 23 日的武汉水系摘录。地理数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，遵循 ODbL。地点和步行规划来自高德地图。

沿十一段步行线取样 1,393 次，至六段 OSM 主街中心线的距离中位数为 3.3 米，第 95 百分位为 8.5 米。地铁 B 口的接驳段参考高德步行轨迹。两份地图的差异不能用作实地定位精度。部分店铺在 OSM 中缺少同名记录，详见[点位依据](guide.md)和[检查结果](outputs/checks.json)。路线未实地踏勘。

## 用同款技能重绘

安装[街区插画技能](../../../skills/illustrated-walk-map/SKILL.md)及其依赖。以下命令从技能目录运行，使用随附的[街区数据](../../../skills/illustrated-walk-map/assets/wuchang/)和[绘图脚本](../../../skills/illustrated-walk-map/scripts/wuchang/)，无需高德密钥。

```bash
python -X utf8 scripts/draw.py --demo-wuchang --out proof/wuchang --print
python -X utf8 scripts/draw.py --demo-wuchang --show-route --out proof/wuchang-route --print
```

印刷原稿使用 Noto Sans SC 和 Artifakt Element。重绘时字体随本机环境变化。另一个街区可参考[区位图、出入口与图例](../../../skills/illustrated-walk-map/references/locator.md)配置本地数据。

[上一期 · 汉口漫游](../hankou-illustrated/README.md)　·　[作品总目](../../README.md)
