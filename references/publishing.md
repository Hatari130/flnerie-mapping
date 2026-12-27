# 收录一张新地图

[漫游制图志](../README.md)　/　[分类原则](series.md)　/　[作品目录数据](../works/catalog.json)

## 1　放好原稿与成图

从[八个系列](series.md)中选一个主系列。使用 `works/<系列编号与名称>/<地点与画法>/`。汉口插画的目录是 [01-walking/hankou-illustrated](../works/01-walking/hankou-illustrated/README.md)。

作品页使用 `README.md`，说明看点、出处、方向与比例、印刷限制和重绘方式。成图统一放在 `outputs/`。配置、脚本和经筛选的必要数据放在作品目录里。原始全城数据、本机字体、密钥、临时文件和私有地址留在本地。地图来源与授权说明跟随每张作品。

## 2　登记到总目

在 [catalog.json](../works/catalog.json) 的 `works` 数组复制一条相近记录，填入新作品信息。

- `issue` 是全库唯一的正整数，独立于系列编号。`series` 取既有系列 ID。`slug` 是作品文件夹名，使用小写英文、数字和连字符。
- `city`、`area`、`title`、`extent`、`style` 和 `note` 用于浏览。区域图可在 `city` 填行政区或对应地区。`caption` 是首页 PDF 短标题。
- `scale` 填原尺寸打印比例尺的分母。近似值加 `"nominal": true`，示意图填 `null`。`paper` 记录画幅。
- `files` 的键表示格式，值为 `outputs/` 下的文件名。默认用 PDF 第一页生成缩略图。无 PDF 或想使用指定缩略图时，增加 `preview` 指向同目录的图片文件名。
- `skill` 对应 `skills/` 下的独立技能。手工绘图可以省略此字段。

首页选图优先展示不同画法。同一画法换城市试绘时，可把校样留在本地。更换首页选图时再更新 `featured`，按展示顺序列出 1 至 3 个期号，并修改根目录 README 的导语。常规收录只更新总目和所属系列。若需要在并排的两幅作品下方单独展示一张新图，可用顶层字段 `spotlight` 指定 `featured` 中的一个期号。新系列先在 `series` 中登记唯一的两位编号、英文短名、中英文名称、关注点和例子。

## 3　重建和检查

以下命令在仓库根目录执行。只更新目录需要 Python 3.10 以上，生成 PDF 预览还需 PyMuPDF。完整测试使用根目录的依赖。

```bash
python -m pip install -r requirements.txt
python -X utf8 shared/export/catalog.py
python -X utf8 shared/export/catalog.py --check
python -X utf8 -m unittest discover -s tests
```

默认只生成缺少的缩略图。替换过已有 PDF 时，用 `--previews` 重新生成。脚本维护作品总目、已收录系列的索引，以及首页和分类页两处注释标记间的内容。编辑说明时保留标记。检查成图和 Git 暂存清单后再发布。

## 预览图片

原图随仓库存放。首页、系列、作品、色卡和素材页的内嵌预览由 jsDelivr 读取本仓库的公开文件，再由 GitHub 图片代理显示。点击后的作品、原件和 PDF 链接仍指向仓库。项目离线使用时可直接打开本地文件。

用普通相对路径插入预览图，运行上述目录命令即可生成带文件版本的地址。替换过图片时，重新生成并提交图片和对应的 Markdown。发布后打开公开首页确认图像实际显示，再进入作品页检查大图。

如需运行带浏览器的打印与交互测试，先安装本机 Edge 或运行 `python -m playwright install chromium`，设置环境变量 `PRINT_QA=1` 并重新运行测试。

## 以前的地址

[汉口孔版旧目录](../works/01-wuhan-hankou-risograph/README.md)与[汉口插画旧目录](../works/02-hankou-illustrated-walk/README.md)保留导览页和历史快照。旧版的单个文件直链请切换到新目录。原根目录的孔版命令已迁入 [skills/risograph-walk-map/scripts](../skills/risograph-walk-map/scripts/)，示例配置见[第一期](../works/01-walking/hankou-risograph/README.md)。
