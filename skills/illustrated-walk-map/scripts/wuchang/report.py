"""Bundle a human-readable source and error report alongside the print and data files."""

from xml.etree import ElementTree as ET

from audit import BASE, POINT_CHECKS, aliases, osm_href, poilink, route_href
from crossings import inspect
from geo import OUT, gll, load, name, osm, rawcoords
from layout import legs, stops


def gpx_export():
    # Separate segments preserve the routing service's exact end coordinates.
    ns = "http://www.topografix.com/GPX/1/1"
    x = ET.Element("gpx", {"xmlns": ns, "version": "1.1", "creator": "Flânerie Mapping"})
    e = ET.SubElement
    meta = e(x, "metadata")
    e(meta, "name").text = "昙华林＋粮道街 · 武昌步行图"
    e(meta, "desc").text = "高德分段步行参考线，坐标已转到 WGS84。未实地踏勘。"
    for i, p in enumerate(stops):
        a, b = gll(p["gcj"])
        q = e(x, "wpt", {"lat": str(b), "lon": str(a)})
        e(q, "name").text = aliases(i) + " " + p["zh"]
        e(q, "desc").text = POINT_CHECKS[i][1]
    t = e(x, "trk")
    e(t, "name").text = "粮道街经云架桥至昙华林"
    for r in legs:
        s = e(t, "trkseg")
        for p in rawcoords(r):
            a, b = gll(p)
            e(s, "trkpt", {"lat": str(b), "lon": str(a)})
    ET.indent(x, space="  ")
    ET.ElementTree(x).write(BASE / "步行参考.gpx", encoding="utf-8", xml_declaration=True)


def report():
    metrics = load(BASE / "检查结果.json")
    j = inspect()
    txt = [
        "# 昙华林＋粮道街",
        "",
        "从司门口黄鹤楼站 B 口出发，走青龙巷进粮道街。过棋盘街后，走云架桥向北，到昙华林左转，终点是昙华林武胜门站 A 口。两端均为武汉地铁 5 号线。",
        "",
        "**高德分段步行共 2,727 米，预计 36 分 21 秒。** 排队、参观、上坡和在院落里散步需要另留时间。找店请按编号圆标和索引定位。咖啡杯、饮品和零散的早点小图只作点缀。黄鹤楼、京广线与蛇山用来辨认方位，未列入步行路线。",
        "",
        "## 怎么看图",
        "",
        "- 无步行线的版本可直接印作海报。出门带图可选“步行线”版，橙色点线沿高德步行折线绘制。两张使用同一套点位和比例尺。图例前两行对应起终点的地铁口，路线图另列橙色点线。",
        "- 左下角小图上北下南。昙华林和粮道街在两江交汇处东南方的武昌老城，靠近长江东岸，在东湖以西。橙红圆点取整条步行路线的东西、南北范围中点。小图采用独立比例，水系轮廓和宽度已简化。",
        "- 用浏览器打开 HTML，点左下角区位图可放大查看。点击图上白色标题或“显示路线”，再点序号、主要建筑小像或索引。分段导航会在线打开高德，实时规划可能有变化。",
        "- PDF 设为 A4 竖向，实际大小 100% 打印。主图的 300 米对应纸面 42.857 毫米，主图真北在纸面正上方偏左 28°。如打印机不支持无边距，保持实际大小，边缘底色会有少量裁切。",
        "- SVG 的步行线位于 walk 图层，默认隐藏。中文正文和地名可改字，标题为手绘路径。编辑时建议使用 Noto Sans SC 和 Artifakt Element，印刷版已嵌入字体。",
        "",
        "## 逐站走法",
        "",
        "| 从 | 到 | 距离 | 高德步行提示 |",
        "|---|---|---:|---|",
    ]
    for i, r in enumerate(legs):
        a, b = stops[i : i + 2]
        ins = "，".join(s["instruction"] for s in r["steps"])
        txt.append(
            f"| {aliases(i)} {a['zh']} | {aliases(i + 1)} {b['zh']} | [{r['metres']} 米]({route_href(i)}) | {ins} |"
        )
    txt += [
        "",
        "## 点位依据",
        "",
        "高德地点中心、导航入口、图上停留点分别记录。圆标优先取临街入口，地铁采用出入口坐标，交叉口采用高德路口点。医院、学校、教堂和场馆只作外观停留，不承诺可以进入。",
        "",
        "| 序 | 高德地点 | OSM 参照 | 取点说明 |",
        "|---|---|---|---|",
    ]
    for i, a in enumerate(stops):
        k = a["osm_id"]
        label = name(k) or ("出口 " + osm[k]["tags"].get("ref", ""))
        txt.append(
            f"| {aliases(i)} | [{a['zh']}]({poilink(a)}) | [{label}]({osm_href(k)}) | {POINT_CHECKS[i][1]} |"
        )
    txt += [
        "",
        "## 两源路口对照",
        "",
        "从高德搜索 8 个路口，与 OSM 两条道路共有的节点比较。两源的路口间距和路线到路口的距离是不同的量。",
        "",
        "| 交叉口 | OSM 节点 | 高德路口到 OSM 节点 | 高德步行线到 OSM 节点 |",
        "|---|---:|---:|---:|",
    ]
    for r in j:
        txt.append(
            f"| [{r['交叉口']}]({r['高德']}) | [{r['OSM节点']}]({r['OSM']}) | {r['两源路口间距m']} 米 | {r['高德步行线距OSM节点m']} 米 |"
        )
    txt += [
        "",
        "## 怎么核对",
        "",
        "资料核于 2026 年 12 月 27 日。高德使用地点检索、地点详情导航入口和步行规划接口。主图 OSM 数据取自 [Overpass](https://overpass-api.de/) 当日快照。区位图另用 2026 年 12 月 23 日的 OSM 武汉水系快照。将高德 GCJ-02 坐标迭代换算至 WGS84，再与 OSM 一起投影，以东经 114.3038°、北纬 30.55245° 为中心，使用 WGS84 椭球方位等距投影。",
        "",
        "主线对照采用青龙巷、粮道街、云架桥、昙华林两段和得胜桥共 6 段 OSM 道路。按相同节点编号验证相接，未跨越断点连接道路。未将黄鹤楼隧道、校园内部捷径或私人通道用于穿行。",
        "",
        f"将每一段高德步行折线按 2 米间隔取样并补记端点，共 {metrics['samples']:,} 个样点。到上述 OSM 道路中心线的距离中位数为 {metrics['p50_m']} 米，第 95 百分位为 {metrics['p95_m']} 米，{metrics['fraction_within_10m_percent']}% 在 10 米内。最大值为 {metrics['max_m']} 米，位于司门口黄鹤楼站 B 口。该处 OSM 未提供对应的出站接驳，保留高德给出的首段 41 米。另参考了武胜门站 A 口至 C 口的步行方案画出北侧接中山路的细白线，它不计入总里程。",
        "",
        f"服务返回的里程总和与折线量算不同。高德步行距离字段合计 2,727 米，转换后的折线总长约 {metrics['cartographic_length_m']:,} 米。各段之间的最大端点间隙 {metrics['largest_gap_m']} 米。图上里程取高德分段结果，路线文件保留分段折线。门口与路边停步点有差别，例如近代教育博物馆门前的步行线离馆址圆心约 9 米。",
        "",
        f"与本次快照的 {metrics['building_polygons_tested']} 个建筑面逐一相交检查，高德主线未穿过这些建筑。OSM 覆盖不完整，距离比较反映两份地图的一致程度，不能代替测量。未实地踏勘，施工、临时管制、营业时间与场馆开放情况以现场为准。",
        "",
        "## 文件和来源",
        "",
        "- 武汉三镇标记方位，水系依据 [长江武汉段](https://www.openstreetmap.org/way/345740610)、[汉江](https://www.openstreetmap.org/way/27328503)、[沙湖](https://www.openstreetmap.org/relation/7160933)和[东湖](https://www.openstreetmap.org/relation/20174744)绘制。",
        "- 步行 GeoJSON 包含 2 个地铁口、10 个停留点和 11 段高德步行折线。GeoJSON 与 GPX 均用 WGS84。用技能重绘后，可在输出目录的 `data` 子目录查看 OSM 对照线，以及点位、路口与步行分段的 CSV 表。",
        "- [高德开放平台](https://lbs.amap.com/)提供地点和步行方案。[步行导航链接格式](https://lbs.amap.com/api/uri-api/guide/travel/route)采用高德坐标。地图底图及地物参照为 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，OSM 原始与衍生地理数据遵循 ODbL。",
        "- 画风和部分早点、树木图标沿用 [Flânerie Mapping 的《汉口漫游》](https://github.com/Hatari130/flnerie-mapping)，项目素材许可见插画技能目录的 LICENSE。建筑、早点和京广线列车另以 SVG 绘制。",
        "- 街景与场馆参考了[武汉市商务局的得胜桥介绍](https://sw.wuhan.gov.cn/xwdt/mtbd/202405/t20240503_2396547.shtml)、[湖北档案信息网的武汉中学校史](https://www.hbda.gov.cn/info/1943.jspx)、[武汉文明网的近代教育博物馆介绍](https://hbwh.wenming.cn/zt2025/wcnrxwhdcs/whys/202509/t20250924_9034712.html)、[人民网的场馆图像](https://hb.people.com.cn/n2/2023/1109/c192237-40634470-4.html)、[荆楚网的昙华林漫步资料](https://m.cnhubei.com/content/2023-08/15/content_16416467.html)、[翟雅阁英文名资料](https://china.usembassy-china.org.cn/u-s-central-china-people-to-people-exchanges/)和[武汉市城管部门的蛇山铁路景观介绍](https://cgw.wuhan.gov.cn/cgdt/cgxx/20260529dssq/202606/t20260605_2774044.shtml)。",
        "",
    ]
    (OUT / "走法与核对说明.md").write_text("\n".join(txt), encoding="utf8")
    gpx_export()


if __name__ == "__main__":
    report()
