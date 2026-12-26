# 制图技能　<sub>Mapmaking</sub>

[漫游制图志](../README.md)　/　[作品总目](../works/README.md)　/　[方法选择](../SKILL.md)

## 选择画法

| 技能 | 适合的任务 | 可以先看的地图 |
| :-- | :-- | :-- |
| [双色孔版](risograph-walk-map/SKILL.md) | 用街廓、点阵和两色油墨呈现一片街区，配步行路线和文字目录 | [汉口 · 孔版](../works/01-walking/hankou-risograph/README.md) |
| [街区插画](illustrated-walk-map/SKILL.md) | 画一段河岸、几条小街和辨路用的地标，输出可编辑 SVG 与双语索引 | [汉口 · 插画](../works/01-walking/hankou-illustrated/README.md) · [夫子庙](../works/01-walking/nanjing-fuzimiao/README.md) |

## 只安装需要的技能

每个子目录自带说明、脚本、配置样例和依赖。将下面任意一行发给 Codex，按需安装。

```text
请安装 https://github.com/Hatari130/flnerie-mapping/tree/main/skills/illustrated-walk-map 里的技能
请安装 https://github.com/Hatari130/flnerie-mapping/tree/main/skills/risograph-walk-map 里的技能
```

安装后可直接输入以下提示。

> 用 `$illustrated-walk-map` 为夫子庙做一张浅青底的 A4 插画地图，保留贡院街、秦淮河两岸和三座桥。核对标尺与真北，导出 SVG 和 PDF。

> 用 `$risograph-walk-map` 绘制沿江老街的双色孔版地图，用实色街廓和网点绿地表现沿街空间，把每一站的观察笔记排到图上方。

使用整座仓库时，根目录的 [flnerie-mapping](../SKILL.md) 根据任务选择工作流程。只浏览和打印作品无需安装任何技能。

## 从仓库试跑

以下命令都从仓库根目录运行，使用 Python 3.10 或更新版本。可先用插画版验证环境，汉口示例内置地理数据，无需高德密钥。

```bash
python -m pip install -r skills/illustrated-walk-map/requirements.txt
python -m playwright install chromium
python -X utf8 skills/illustrated-walk-map/scripts/draw.py --demo --out proof/hankou --print
```

已有可用的 Edge 时可跳过浏览器安装。只需要 SVG、HTML 和 GeoJSON 时，省去浏览器安装和 `--print`。换成新地点请读[数据格式](illustrated-walk-map/references/data.md)与[图面校样](illustrated-walk-map/references/design.md)。

孔版地图需要本机字体、浏览器和对应地区的 OSM 图层。第一期已保存高德地标与路线，复现时按[第一期重绘说明](../works/01-walking/hankou-risograph/README.md)操作。新地点的查询方式见[孔版技能](risograph-walk-map/SKILL.md)。

[公共工具与色卡](../shared/README.md)　·　[收录新作品](../references/publishing.md)
