# OSM 图层与路口核对

[公共工具](../README.md)　/　[街区插画导入](../../skills/illustrated-walk-map/references/data.md)　/　[孔版制图](../../skills/risograph-walk-map/SKILL.md)

不同画法读取不同图层。为方便混用，先统一到 WGS84 经纬度。保留原始来源、采集时间、许可和要素编号。样例采用 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 数据。

| 图层 | 几何和重要字段 | 用途 |
| :-- | :-- | :-- |
| `roads.geojson` | 线，保留 `name`、`highway`、`osm_id`、桥隧和通行属性 | 两类技能的街巷与街廓 |
| `water_poly.geojson` | 面，保留岸线、岛屿和内环 | 两类技能的水面 |
| `railways.geojson` | 线，保留名称和线路属性 | 孔版分区、轨道参照 |
| `green_poly.geojson` | 面，保留公园与绿地的有效轮廓 | 孔版绿地点阵 |

## 路网取舍

1. 先保留选定主路和地标附近的小街，查看[真实节点和短连接段的筛选规则](../../skills/illustrated-walk-map/scripts/network.py)。有同名平行车道时，删减后复查支路和桥头。
2. 对照路口共用节点、步行道与过街段，检查绘图区的四边。裁掉交点时优先移动取景，避免穿过岸线、楼栋或立交强行连接。
3. 以[夫子庙贡院街](../../works/01-walking/nanjing-fuzimiao/outputs/gongyuan-junctions.png)为例，西侧环岛要看人行连接，东侧要看图框与交点的位置。打印稿里还要检查水面的拼接缝。

孔版的道路围合在[边界工具](../../skills/risograph-walk-map/scripts/geo_utils.py)中处理。边界延长线仅用于判定街廓，不表示可通行路径。
