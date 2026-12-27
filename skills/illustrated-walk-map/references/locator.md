# 街区区位与出入口

左下角小图回答街区在城市的哪个方位。独立朝北，与主图共用浅青纸底。河道淡出，湖面保留轮廓，区域名小而清晰。只画一枚白边实心红点，无红字、引线和卡片底。

- 武汉中心城区在配置中写 `"locator": "wuhan"`。底图来自[武汉水系](../assets/wuhan-locator.geojson)。其他城市用本地 GeoJSON 相对路径或内嵌对象。
- 从核准的编号地点计算局部米制坐标下的包围盒中心。独立地铁口、辅助地标、装饰与远处车站不影响红点。标签压点时优先调整文字。若位置超出小图，修改小图的范围和中心，不挪红点。
- 主图将真实出入口标为 `metro`，不占编号。下方紧凑列出实际出现的站点和轨道。聚集超过三个站口时用统一的地铁符号说明。图中保留地理参照，图例不解释无位置依据的点缀。页脚右下角放城市名和 OSM 署名。
- [两个武汉手绘示例的公共模块](../scripts/plate.py) 复用点位投影、索引、区位、印刷及标尺检查。选择 `--demo-wuchang` 可读出昙华林＋粮道街，主图 1∶7,000，真北向左 28°。选择 `--demo-shanhaiguan` 可读出山海关路＋郝梦龄路，主图 1∶4,000，真北向左 40°。普通新图用 `--config`。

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

检查 `qa.json` 中 `locator.center_wgs84`、`dot_xy`、`omitted_labels` 和 `north_deg`。核准地点在正确江岸、湖岸和行政片区。查看站口与道路的相对位置，不凭建筑中心推断入口。图面精度与实地定位分开说明。
