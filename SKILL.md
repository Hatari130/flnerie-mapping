---
name: flnerie-mapping
description: 漫游制图志的总入口。用户希望选择制图方法、比较汉口与武昌街区地图、根据街区或地点制作城市漫游图，或整理 Flânerie Mapping 的地图档案时使用。Choose between risograph and illustrated walking maps and maintain the cartographic collection.
---

# 漫游制图志

先看任务中的对象、范围和输出要求。有上一版时先打开原图和项目说明，沿用已确认的地理范围、编号和输出格式。

## 选择制图方法

| 用户想看什么 | 接下来读取 |
| --- | --- |
| 城市街廓、真实边界、两色油墨、整段步行路线和文字目录 | [双色孔版地图](skills/risograph-walk-map/SKILL.md) |
| 白色街巷、地标插画、双语索引，或「昙华林＋粮道街」式的区位小图 | [街区插画地图](skills/illustrated-walk-map/SKILL.md) |
| 比较作品或查看成图 | [作品总目](works/README.md) 和目标作品的说明 |
| 新增归档、跨系列整理、维护首页 | [分类原则](references/series.md) 和 [收录流程](references/publishing.md) |

只按所选技能的说明操作，命令相对该技能目录。独立安装其中一个技能也可直接使用。已有地图的重绘和局部修订优先遵循作品页列出的脚本与源数据。

街区插画只输出静态地图，编号用于索引，不规划路线或制作交互页面。用 `python -X utf8 scripts/draw.py --demo-shanhaiguan --out proof/shanhaiguan --print` 可以离线重绘山海关路＋郝梦龄路。

复现[昙华林＋粮道街](works/01-walking/wuchang-tanhualin/README.md)时，在街区插画技能目录用 `python -X utf8 scripts/draw.py --demo-wuchang --out proof`。换街区时先读[区位图与出入口](skills/illustrated-walk-map/references/locator.md)，沿用版式，重新核对位置、朝向和比例。

## 范围和精度

先看实际地理跨度，再选画幅与比例。插画优先一个可步行的街区。用户要全城或区域时，依据现有资料选择合适的表达，明确区分已发布的技能和仍待收录的系列。保留用户指定的地点。

核对坐标源与投影。里程只适用于明确需要路线的其他图种。图形经拉伸时去掉数值比例。核对成品的真北、标尺与版面，提供实际生成的预览和文件，说明数据限制。

[作品目录](works/catalog.json) 记录系列、城市、范围、画风、比例尺和成品文件。不要把私有点位、整城原始数据、字体文件或访问密钥加入公开仓库。
