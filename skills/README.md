# 制图技能　<sub>Mapmaking</sub>

[漫游制图志](../README.md)　/　[作品总目](../works/README.md)　/　[方法选择](../SKILL.md)

## 选择画法

| 技能 | 适合的任务 | 可以先看的地图 |
| :-- | :-- | :-- |
| [双色孔版](risograph-walk-map/SKILL.md) | 用街廓、点阵和两色油墨呈现一片街区，配步行路线和文字目录 | [汉口 · 孔版](../works/01-walking/hankou-risograph/README.md) |
| [街区插画](illustrated-walk-map/SKILL.md) | 画一段河岸、几条小街和辨路用的地标，输出可编辑 SVG 与双语索引 | [汉口 · 插画](../works/01-walking/hankou-illustrated/README.md) · [武昌 · 昙华林＋粮道街](../works/01-walking/wuchang-tanhualin/README.md) · [汉口 · 山海关路＋郝梦龄路](../works/01-walking/hankou-shanhaiguan/README.md) |

## 下载街区插画工具

- [街区插画技能 ZIP](../assets/downloads/illustrated-walk-map.zip)　包含通用制图程序、图册和三个离线样例。解压后保留完整的 `illustrated-walk-map` 目录。
- [通用建筑素材 ZIP](../assets/downloads/street-fronts.zip)　包含 12 个透明 SVG 底稿、8 套配色和批量出图脚本。可独立使用。

## 只安装需要的技能

每个子目录自带说明、脚本、配置样例和依赖。将下面任意一行发给 Codex，按需安装。

```text
请安装 https://github.com/Hatari130/flnerie-mapping/tree/main/skills/illustrated-walk-map 里的技能
请安装 https://github.com/Hatari130/flnerie-mapping/tree/main/skills/risograph-walk-map 里的技能
```

安装后可直接输入以下提示。新城市可从[通用建筑图册](illustrated-walk-map/assets/facades.svg)选择立面，按[组合方法](illustrated-walk-map/references/components.md)换屋顶、层数和配色。

> 用 `$illustrated-walk-map` 给我的街区画一张 A4 插画地图。用当地街网和地标，普通店面复用通用建筑部件，标志建筑按实物单画。只要静态 SVG、PNG 和 PDF。

> 用 `$illustrated-walk-map` 画一张浅青底的 A4 汉口漫游图，覆盖江汉关至粤汉码头一带。保留长江岸线，把地名放在序号下方。核对标尺与真北，导出 SVG 和 PDF。

> 用 `$illustrated-walk-map` 按昙华林＋粮道街的画法画一张武昌老城地图。左下角用武汉三镇和一枚红点标位置，出入口按实际站口写，导出一张静态 A4 地图。

> 用 `$risograph-walk-map` 绘制沿江老街的双色孔版地图，用实色街廓和网点绿地表现沿街空间，把每一站的观察笔记排到图上方。

也可以[下载仓库 ZIP](https://github.com/Hatari130/flnerie-mapping/archive/refs/heads/main.zip)，解压后从 `skills/` 取出所需的完整技能目录。内置的三个插画样例均可离线重绘。

使用整座仓库时，根目录的 [flnerie-mapping](../SKILL.md) 根据任务选择工作流程。只浏览和打印作品无需安装任何技能。

## 从仓库试跑

以下命令都从仓库根目录运行，使用 Python 3.10 或更新版本。可先用插画版验证环境，汉口和武昌样例均内置地理数据，无需高德密钥。

```bash
python -m pip install -r skills/illustrated-walk-map/requirements.txt
python -m playwright install chromium
python -X utf8 skills/illustrated-walk-map/scripts/draw.py --demo --out proof/hankou --print
python -X utf8 skills/illustrated-walk-map/scripts/draw.py --demo-wuchang --out proof/wuchang --print
python -X utf8 skills/illustrated-walk-map/scripts/draw.py --demo-shanhaiguan --out proof/shanhaiguan --print
```

已有可用的 Edge 时可跳过浏览器安装。只要可编辑 SVG 和校样记录时，省去浏览器安装和 `--print`。换成新地点请读[区位图与出入口](illustrated-walk-map/references/locator.md)、[数据格式](illustrated-walk-map/references/data.md)与[图面校样](illustrated-walk-map/references/design.md)。

孔版地图需要本机字体、浏览器和对应地区的 OSM 图层。第一期已保存高德地标与路线，复现时按[第一期重绘说明](../works/01-walking/hankou-risograph/README.md)操作。新地点的查询方式见[孔版技能](risograph-walk-map/SKILL.md)。

[公共工具与色卡](../shared/README.md)　·　[收录新作品](../references/publishing.md)
