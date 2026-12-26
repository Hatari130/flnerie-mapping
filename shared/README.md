# 公共工具与色卡　<sub>Studio</sub>

[漫游制图志](../README.md)　/　[制图技能](../skills/README.md)　/　[图形素材](../assets/README.md)

## 两套地图用色

[![孔版与插画两组色卡](https://cdn.jsdelivr.net/gh/Hatari130/flnerie-mapping@main/shared/palettes/inks.svg?v=efcf869e90a9)](palettes/maps.json)

**01　双色孔版**　暖白纸上，钴蓝由浅到深分出周边、道路与核心街廓。朱红用在路线、站号和标题。最后一格深红用在小字。

**02　街区插画**　依次为纸底、街道、水面、编号、暖色立面和地名牌。通过白路与青底的明度差，把路网留在第一层。

[色值 JSON](palettes/maps.json)　·　[更多孔版配色](../skills/risograph-walk-map/references/palettes-and-styles.md)　·　[建筑与街边图标](../assets/README.md)

## 从地理数据到纸面

| 步骤 | 工具和说明 |
| :-- | :-- |
| 坐标 | [GCJ-02 与 WGS84 转换](geography/coordinates.py) · [街区投影与真北](../skills/illustrated-walk-map/scripts/cartography.py) |
| 路网 | [OSM 输入与路口复核](osm/README.md) · [短连接与图框裁切](../skills/illustrated-walk-map/scripts/network.py) |
| 排版 | [字体和版面层次](typography/README.md) · [孔版单页布局](../skills/risograph-walk-map/references/typography-and-layout.md) |
| 交付 | [插画版 PDF 标尺检查](../skills/illustrated-walk-map/scripts/print_map.py) · [图录生成器](export/catalog.py) · [收录流程](../references/publishing.md) |

两套技能都能单独下载。共用的坐标转换函数以本目录的 `geography/coordinates.py` 为准，两个技能各保留一份可独立运行的副本。修改时同步到两个技能的 `scripts/coordinates.py`，测试会核对三份代码是否一致。
