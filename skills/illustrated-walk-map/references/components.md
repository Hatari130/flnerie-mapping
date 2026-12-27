# 跨城市建筑与地方图形

先看[通用建筑图册](../assets/facades.svg)。日常街屋选最接近的外形，调整一两个辨识度最高的特征。街区地图上的普通店铺和气氛点缀可以简化，著名建筑与独有地方风貌另画。图形相似不能作为实际地点的证据。

## 直接使用

把以下字段放进已核实的地点 `properties`。店招短字优先。`name` 和 `name_en` 写完整名称，`sign` 适合二至六个汉字或一个短词。

```json
{"name":"书店","name_en":"Bookshop","kind":"landmark","stop_no":1,"icon":"stripe-shop","sign":"书店","caption":true}
```

## 为当前地图组合部件

在项目的 `map.json` 增加 `facades`，将地点的 `icon` 设为自己定义的名称。此配置只在本张图内生效。

```json
{
  "facades": {
    "old-shop": {"base":"stripe-shop","roof":"mansard","front":"arcade","floors":3,"bays":4,"palette":"plum"},
    "river-market": {"base":"mill","roof":"sawtooth","front":"glass","bays":6,"palette":"sage"}
  },
  "icon_files": {"old-station":"art/station.svg"}
}
```

| 参数 | 可选内容 |
| --- | --- |
| `base` | `small-shop`、`stripe-shop`、`arcade`、`tile-gate`、`timber-hall`、`gable-house`、`step-house`、`attic-house`、`civic-hall`、`mill`、`flat-block`、`clock-house` |
| `roof` 屋顶 | `flat` 平顶、`hip` 坡顶、`parapet` 女儿墙、`tile` 瓦顶、`gable` 山墙、`steps` 阶梯山墙、`mansard` 折顶、`pediment` 山花、`sawtooth` 锯齿顶、`clock` 钟楼 |
| `front` 首层 | `shop` 店面、`awning` 遮阳篷、`arcade` 拱廊、`gate` 门楼、`gallery` 格栅、`porch` 柱廊、`factory` 厂房、`glass` 玻璃橱窗 |
| `floors` 与 `bays` | 地上 1–4 层，横向 2–6 个开间。超出图标可读范围时改画代表性的轮廓 |
| `palette` | `brick`、`cream`、`chalk`、`sage`、`ochre`、`blue`、`plum`、`timber`，或六个 `#RRGGBB` 色值的数组，依次为墙面、阴影、屋顶、窗、饰边、招牌 |

## 使用本地 SVG

`icon_files` 以项目配置目录为基准。把建筑放在独立 SVG 里，使用紧贴内容的 `viewBox`，底边中点作为落地位置。保留路径、基本几何和文字，着色用 `fill`、`stroke` 等属性。将 CSS、外部引用、蒙版和滤镜预先转换成独立形状。可换字的 `text` 设 `data-sign="true"`。脚本会按 `viewBox` 计算避让范围，未用到的图形不写进地图。地名、招牌和图形 ID 互相独立。

## 先看单体

```bash
python -X utf8 scripts/facades.py --base stripe-shop --sign "书店" --out district/art/shop.svg
python -X utf8 scripts/facades.py --base arcade --options district/options.json --out district/art/arcade.svg
```

`options.json` 只写需覆盖的字段，例如 `{"floors":2,"roof":"tile","palette":"chalk"}`。也可仅给 `--out` 生成完整建筑选型图。图标位置与名称确认后，再用 `draw.py` 更新本张地图。常用构件放在通用库，特定门牌、当地标志物和城市水系只存到对应项目。


## 批量出图

多处店铺同时改版时，用一个 JSON 字典管理变化。键是图标文件名，不带后缀。写入全新目录，保护手工调整过的文件。

```json
{
  "station": {"base":"clock-house","palette":"chalk","sign":"车站"},
  "market": {"base":"arcade","bays":5,"palette":"sage","sign":"市集"},
  "library": {"base":"civic-hall","roof":"gable","sign":"图书馆"}
}
```

```bash
python -X utf8 scripts/facades.py --batch district/buildings.json --out district/art
python -X utf8 scripts/facades.py --all --out district/presets
```

第一条一次生成自定义建筑。第二条一次生成全部 12 个无字底稿，均为透明 SVG。直接在地图中用预设名时无需另存单体。
