"""Compile the existing AMap itinerary and local OpenStreetMap layers to A4 page coordinates."""
from pathlib import Path
import json
from math import cos, sin, atan2, degrees, radians
import sys
from pyproj import Geod, Transformer
from shapely.affinity import affine_transform
import shapely as sh
import pyogrio

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parents[2]/'shared'/'geography'))
from coordinates import wgs84_to_gcj02, gcj02_to_wgs84_exact
AMAP=BASE.parent/'hankou-risograph'/'data'
OSM=BASE.parents[3]/'wuhan_travel_maps'/'data'/'osm'
OUTPUT=BASE/'data'/'hankou-a4.json'
W,H=1240,1754
MILLIMETRES=(210,297)
DENOM=12000
ORIGIN=(142,962)
ROTATION=53.5
# Streets are selected and symbolised by name, not traced or moved by hand.
WIDTHS={
    25: '江汉路 江汉路步行街',
    23: '中山大道 沿江大道',
    19: '京汉大道 大智路 黎黄陂路 南京路',
    17: '胜利街 一元路 洞庭街 鄱阳街',
    14: '江汉一路 车站路 解放南路 铭新街 黄石路 前进五路',
    11: '江汉三路 青岛路 天津路 同兴里 友益街 一元小路 球场街 新马路 上海路 黄兴路',
    9: '保华街 吉庆街 兰陵路 球场横街 安静后街 花楼街 蔡锷路'
}
KEEP={name:w for w,names in WIDTHS.items() for name in names.split()}
def read_json(f):
    return json.loads(f.read_text('utf-8'))

class Page:
    """Linear map in *physical* millimetres. Account for the small pixel rounding in 2480 × 3508 PNGs."""
    def __init__(self,origin):
        self.utm=Transformer.from_crs(4326,32650,always_xy=True)
        self.geo=Transformer.from_crs(32650,4326,always_xy=True)
        self.geod=Geod(ellps='WGS84')
        self.ux,self.uy=self.utm.transform(*origin)
        self.c=cos(radians(ROTATION))
        self.s=sin(radians(ROTATION))
        self.kx=W/210*1000/DENOM
        self.ky=H/297*1000/DENOM
        # Correct UTM grid scale to ellipsoidal ground distance at the centre of the mapped district.
        self.factor=1.
        for _ in range(4):
            d=self.metres((W/2-self.kx*250,600),(W/2+self.kx*250,600))
            self.factor*=d/500
        a=self.c*self.kx*self.factor
        b=self.s*self.kx*self.factor
        c=self.s*self.ky*self.factor
        e=-self.c*self.ky*self.factor
        self.matrix=[a,b,c,e,ORIGIN[0]-a*self.ux-b*self.uy,ORIGIN[1]-c*self.ux-e*self.uy]
    def to_page(self,lon,lat):
        x,y=self.utm.transform(lon,lat)
        u,v=x-self.ux,y-self.uy
        return (ORIGIN[0]+self.kx*self.factor*(self.c*u+self.s*v),
                ORIGIN[1]+self.ky*self.factor*(self.s*u-self.c*v))
    def inverse(self,x,y):
        u=(x-ORIGIN[0])/(self.factor*self.kx)
        v=(y-ORIGIN[1])/(self.factor*self.ky)
        return self.geo.transform(self.ux+u*self.c+v*self.s,self.uy+u*self.s-v*self.c)
    def metres(self,p,q):
        return self.geod.inv(*self.inverse(*p),*self.inverse(*q))[2]
    def true_north(self):
        p=(620,600)
        lng,lat=self.inverse(*p)
        x,y=self.to_page(*self.geod.fwd(lng,lat,0,100)[:2])
        return degrees(atan2(x-p[0],p[1]-y))
    def geo_layer(self,osm,stem):
        bbox=sh.MultiPoint([self.inverse(x,y) for x,y in ((-80,0),(1320,0),(1320,1320),(-80,1320))]).bounds
        gdf=pyogrio.read_dataframe(osm/(stem+'.geojson'),bbox=bbox).to_crs(32650)
        for row in gdf.itertuples():
            shape=affine_transform(row.geometry,self.matrix)
            if not shape.is_valid: shape=sh.make_valid(shape)
            yield row,shape

def rounded(pt):
    return [round(float(v),3) for v in pt]
def lines(g):
    if g.is_empty: return
    if g.geom_type=='LineString': yield g
    elif hasattr(g,'geoms'):
        for item in g.geoms: yield from lines(item)
def polyline(g):
    return [rounded(pt) for pt in g.coords]

def old_estimate(lon,lat):
    """The one-step correction used in the archived AMap JSON."""
    u,v=wgs84_to_gcj02(lon,lat)
    return 2*lon-u,2*lat-v

def recovered_route_point(x,y):
    """Invert the legacy one-step conversion. Accept only a lossless round trip at AMap's six decimals."""
    a,b=x,y
    for _ in range(8):
        u,v=old_estimate(a,b)
        a,b=a+(x-u),b+(y-v)
    a,b=round(a,6),round(b,6)
    if old_estimate(a,b)!=(x,y):
        raise ValueError('Input is not the legacy route file: refuse to apply a second conversion.')
    return a,b

def compile_map(osm=OSM,amap=AMAP):
    config=read_json(BASE/'config.json')
    places=read_json(amap/'hankou_amap_pois.json')
    route=read_json(amap/'hankou_amap_walking_route.json')
    poi={p['input_name']:p for p in places['pois']}
    order=[s[0] for s in config['stops']]
    assert order==[l['from'] for l in route['legs']]+[route['legs'][-1]['to']]
    assert all(a['to']==b['from'] for a,b in zip(route['legs'],route['legs'][1:]))
    def ll(p): return gcj02_to_wgs84_exact(p['lng_gcj02'],p['lat_gcj02'])
    page=Page(ll(poi[order[0]]))
    original_points={tuple(pt) for leg in route['legs'] for pt in leg['coords_wgs84']}
    gcj={pt:recovered_route_point(*pt) for pt in original_points}
    corrected={pt:gcj02_to_wgs84_exact(*g) for pt,g in gcj.items()}
    residual=max(page.geod.inv(*gcj[p],*wgs84_to_gcj02(*corrected[p]))[2] for p in corrected)
    shifts=[page.geod.inv(*p,*corrected[p])[2] for p in corrected]
    assert residual<.001
    print('verified route vertices:',len(corrected),'conversion adjustment (m):',min(shifts),max(shifts))
    def location(p):
        assert p['source']=='amap-api'
        assert page.geod.inv(p['lng_gcj02'],p['lat_gcj02'],*wgs84_to_gcj02(*ll(p)))[2]<.001
        return dict(name=p['input_name'],resolved=p['resolved_name'],xy=rounded(page.to_page(*ll(p))),
                    wgs84=ll(p),source=p['source'],review=p.get('needs_review',False))
    stops=[location(poi[name]) for name in order]
    metros=[location(p) for p in places['metros']]
    for i,p in enumerate(stops+metros):
        assert page.geod.inv(*p['wgs84'],*page.inverse(*p['xy']))[2]<.003
    legs=[]
    for i,leg in enumerate(route['legs']):
        # Keep the full route, dropping only consecutive identical vertices.
        g=sh.remove_repeated_points(sh.LineString([page.to_page(*corrected[tuple(p)]) for p in leg['coords_wgs84']]))
        xy=polyline(g)
        assert sh.box(45,160,W-45,1060).covers(g)
        gaps=[round(page.metres(xy[0],stops[i]['xy']),1),round(page.metres(xy[-1],stops[i+1]['xy']),1)]
        legs.append(dict(m=leg['distance_m'],xy=xy,poi_offsets_m=gaps,
                         wgs84=[corrected[tuple(p)] for j,p in enumerate(leg['coords_wgs84'])
                                if j==0 or p!=leg['coords_wgs84'][j-1]]))
    assert sum(l['m'] for l in legs)==route['total_distance_m']==read_json(BASE/'data'/'walk.json')['total']
    net={}
    paths=[]
    for row,g in page.geo_layer(osm,'roads'):
        nm=(row.name or '').strip()
        if row.osm_id=='way/177789478':
            # The unnamed circle shares three OSM nodes with Huangxing Rd and Youyi St.
            paths.append(['友益街环岛',8.5,polyline(g)])
            continue
        if row.osm_id in ('way/1323589615','way/1323589616'):
            paths.append(['京汉街步道',6.5,polyline(g)])
            continue
        if row.osm_id=='way/177789476':
            # Show the section linking both OSM foot crossings to Chezhan Road.
            pts=list(g.coords)
            a=min(range(len(pts)),key=lambda i:sh.Point(pts[i]).distance(sh.Point(962.5,402.3)))
            b=min(range(len(pts)),key=lambda i:sh.Point(pts[i]).distance(sh.Point(920.5,397.8)))
            link=pts[min(a,b):max(a,b)+1]
            assert len(link)>=3
            paths.append(['京汉街',9,[rounded(q) for q in link]])
            continue
        if row.osm_id=='way/177816920':
            # End the illustrated side street at Jiefang South Rd, its last
            # visible junction before the omitted carriageways of Jiefang Avenue.
            g=sh.LineString(list(g.coords)[:-1])
        if not nm and row.highway in ('footway','service') and 0<g.length<70:
            # Retain the service road and footpath leading from Yanjiang Avenue down to the ticket booth.
            q=sh.LineString(legs[-1]['xy'])
            if g.within(sh.box(954,784,1010,902)) and q.buffer(6).covers(g):
                paths.extend([['江滩步道',9,polyline(l)] for l in lines(g)])
        if nm not in KEEP or row.tunnel=='yes':continue
        # Tongxingli is a named service alley. It carries the actual route to
        # stop 8, between Dongting Street and Shengli Street.
        if row.highway in ('steps','footway','service','path') and nm!='同兴里':continue
        net.setdefault(nm,[]).extend(lines(g))
    streets=paths
    for name in KEEP:
        if name not in net: continue
        # Mask off the masthead / margin. Interior road segments remain at their source coordinates.
        x1,x2,y1=92,1149,194
        if name in ('京汉大道','沿江大道'): x1,x2=68,1169
        if name in ('中山大道','胜利街'): x1,x2=78,1158
        if name in ('江汉路','南京路','黄石路'):y1=177
        if name=='沿江大道':x1=60
        clip=sh.box(x1,y1,x2,1037)
        joined=sh.line_merge(sh.MultiLineString(net[name]))
        for l in lines(joined.intersection(clip)):
            if l.length<10: continue
            streets.append([name,KEEP[name],polyline(l.simplify(.35))])
    assert any(nm=='同兴里' for nm,_,_ in streets)
    # Use the actual mapped edge of the river. Only the lower edge of the illustrated
    # panel is a graphic trim. It must not be interpreted as the opposite shore.
    shorebox=sh.box(0,877,W,1130)
    shore=max((l for _,g in page.geo_layer(osm,'water_poly') for l in lines(g.boundary.intersection(shorebox))),key=lambda l:l.length)
    if shore.coords[0][0]>shore.coords[-1][0]: shore=sh.reverse(shore)
    assert shore.coords[0][0]==0 and shore.coords[-1][0]==W
    test=[]
    for x in (120,620,1110):
        for y in (250,620,970):
            for osx,osy in [(page.kx,0),(0,page.ky),(page.kx*.6,page.ky*.8)]:
                test.append(page.metres((x-250*osx,y-250*osy),(x+250*osx,y+250*osy)))
    assert max(abs(t-500) for t in test)<.25
    meta=dict(projection='EPSG:32650',scale=DENOM,viewBox=[0,0,W,H],mm=MILLIMETRES,
              origin=ORIGIN,rotation=ROTATION,scaleCorrection=page.factor,
              north=round(page.true_north(),6),bar500=round(500*page.kx,6),
              barTest_m=[round(min(test),4),round(max(test),4)],total_m=route['total_distance_m'],
              routeVertices=len(corrected),conversionShift_m=[round(min(shifts),3),round(max(shifts),3)])
    print('sheet:',meta)
    print('stops:',[(p['name'],p['xy']) for p in stops+metros])
    print('POI to walking endpoints (m):',[l['poi_offsets_m'] for l in legs])
    print('streets:',len(streets),'shore:',len(shore.coords))
    return dict(meta=meta,stops=stops,metros=metros,legs=legs,streets=streets,bank=polyline(shore))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Reproject the original Hankou inputs for the illustrated plate.')
    parser.add_argument('--osm-dir', type=Path, default=OSM, help='Folder with roads.geojson and water_poly.geojson')
    args=parser.parse_args()
    result=compile_map(osm=args.osm_dir)
    OUTPUT.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
