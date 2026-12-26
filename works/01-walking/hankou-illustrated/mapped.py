"""A4 at 1:12,000. Anchor numbered markers and metro symbols to projected AMap coordinates."""
import json
from math import cos, sin, radians, degrees, atan2, hypot
from plate import (BASE,B,I,P,T,R,f,xy_path,line,group,layer,rule,dot,text,path,place,tr,rect)
from minis import (CLOUD,LEAF,MOSS,JADE,SLATE,tree,iced,cup,noodles,soda,doupi,subway)
from pocket import (STOPS,FACADES,number,plaque,road_label,title,paper_grain)
from riverside import (W,H,NEAR,WATER,DEEP,GLINT,FAR,jetty,ripples,sail,river_type,directory)

DATA=json.loads((BASE/'data'/'hankou-a4.json').read_text(encoding='utf-8'))
META=DATA['meta']
assert [r['name'] for r in DATA['stops']]==[r[0] for r in STOPS]
assert META['viewBox']==[0,0,W,H]
RADIUS=20.8
TAG_GAP=5.8
METRO_SCALE=1.12
METRO_RADIUS=15.9*METRO_SCALE
# Locations below are the pavement of each drawing. Actual numbered positions
# and the centres of the metro badges come only from the projected geographic data.
ART=[
    (104,929,.863),(208,487,1.02),(361,496,1.055),(451,665,.91),
    (602,691,.936),(822,851,.947),(733,637,1.02),(867,718,.94),
    (1004,576,1.0),(1043,1142,1.52)]
METROS={'江汉路地铁站':('jianghan','Jianghan Road'),'循礼门地铁站':('xunlimen','Xunlimen'),
        '大智路地铁站':('dazhi','Dazhi Road'),'三阳路地铁站':('sanyang','Sanyang Road')}

def roads():
    return ''.join(line(xy_path(pts),P,w,f'stroke-linecap="butt" aria-label="{nm}"')
                   for nm,w,pts in DATA['streets'])

def visible_metros():
    return [p for p in DATA['metros'] if 60<p['xy'][0]<W-60 and 165<p['xy'][1]<950]

def geojson():
    """Export the mapped points and the original nine route legs for independent checks."""
    features=[]
    def feature(ident,geometry_type,coords,**properties):
        features.append(dict(type='Feature',id=ident,properties=dict(source='高德地图',**properties),
                             geometry=dict(type=geometry_type,coordinates=coords)))
    for i,p in enumerate(DATA['stops']+visible_metros(),1):
        stop=i<=len(DATA['stops'])
        ident=f'stop-{i:02d}' if stop else 'metro-'+METROS[p['name']][0]
        feature(ident,'Point',p['wgs84'],kind='landmark' if stop else 'metro',name=p['name'],
                stop_no=i if stop else None,source_name=p['resolved'],source_review_flag=p['review'])
    for i,leg in enumerate(DATA['legs'],1):
        start,end=DATA['stops'][i-1]['name'],DATA['stops'][i]['name']
        feature(f'leg-{i}','LineString',leg['wgs84'],name=f'{start} → {end}',kind='walking',
                from_no=i,to_no=i+1,distance_m=leg['m'],start_offset_m=leg['poi_offsets_m'][0],
                end_offset_m=leg['poi_offsets_m'][1])
    return json.dumps(dict(type='FeatureCollection',name='汉口漫游 · 高德地标、地铁与步行路线',
                           features=features),ensure_ascii=False,indent=2)+'\n'

def walk():
    # Interrupt the optional dashed line under the station caption only. The
    # street below and the source polyline both stay intact.
    x,y=next(p['xy'] for p in visible_metros() if p['name']=='江汉路地铁站')
    top=y+METRO_RADIUS+TAG_GAP
    cut=f'M0 0H{W}V{H}H0ZM{f(x-53)} {f(top+20)}h106v26h-106Z'
    mask='<defs><clipPath id="caption-space"><path clip-rule="evenodd" d="'+cut+'"/></clipPath></defs>'
    parts=[line(xy_path(leg['xy']),'#D96143',5.25,
            f'stroke-dasharray="3.75 8.5" id="leg-{i+1}" data-metres="{leg["m"]}"')
           for i,leg in enumerate(DATA['legs'])]
    return mask+group(parts,ident='walk',label='高德步行路线 · 九段',
                      extra='inkscape:groupmode="layer" style="display:none" clip-path="url(#caption-space)" pointer-events="none"')

def street_type():
    # A reference point chooses a clear part of the street. The baseline snaps
    # to the nearest real segment and follows its local direction.
    anchors=[
        ('京汉大道',487,302,16,4.5),('中山大道',269,591,16.9,4.5),
        ('沿江大道',527,892,16.7,4.5),('江汉路步行街',228,363,16,4.5),
        ('大智路',664,445,15.6,3.6),('南京路',335,614,15.4,3.6),
        ('一元路',1062,718,14.9,3.8),('鄱阳街',284,755,14.6,3.6),
        ('洞庭街',420,817,14.5,4),('胜利街',925,654,14.6,3.9),
        ('车站路',900,472,13.6,2.6),('解放南路',729,241,13.3,3.4)]
    a=[]
    for name,ax,ay,size,space in anchors:
        def candidates():
            for nm,w,pts in DATA['streets']:
                if nm!=name: continue
                for (x,y),(x2,y2) in zip(pts,pts[1:]):
                    dx,dy=x2-x,y2-y
                    l=dx*dx+dy*dy
                    if not l: continue
                    u=max(0,min(1,((ax-x)*dx+(ay-y)*dy)/l))
                    tx,ty=x+dx*u,y+dy*u
                    yaw=(degrees(atan2(dy,dx))+90)%180-90
                    if yaw<-55: yaw+=180
                    yield (hypot(tx-ax,ty-ay),tx,ty,yaw)
        _,x,y,rot=min(candidates())
        a.append(road_label(x,y,name.replace('步行街',''),rot,size,space))
    return ''.join(a)

def tag(x,y,radius,cn,en,width,ident):
    """The top of a sign is a constant gap below the circle. Never anchor it to the artwork."""
    top=y+radius+TAG_GAP
    return group(plaque(0,20,cn,en,width),tr(x,top),ident=ident,label=cn+' '+en,
                 extra='class="map-caption"')

def info(p):
    return (f'data-lon="{p["wgs84"][0]}" data-lat="{p["wgs84"][1]}" data-poi="{p["resolved"]}" '
            f'data-x="{p["xy"][0]}" data-y="{p["xy"][1]}"')

def metro_stops():
    marks=[]
    for p in visible_metros():
        x,y=p['xy']
        ident,en=METROS[p['name']]
        name=p['name'].replace('地铁站','站')
        marks.append(group([place(subway(),x,y,METRO_SCALE),tag(x,y,METRO_RADIUS,name,en,103,'sign-'+ident)],
                           ident='metro-'+ident,label=name,extra=info(p)))
    return ''.join(marks)

def places():
    drawn=[]
    for i,(p,art,facade,labels) in enumerate(zip(DATA['stops'],ART,FACADES,STOPS),1):
        x,y=p['xy']
        cn,en=labels[:2]
        icon=group(facade[0](),tr(*art),extra='class="building"')
        mark=number(x,y,i,RADIUS,rim=2.4 if i==10 else 0)
        sign=tag(x,y,RADIUS,cn,en,86 if i==4 else 106,f'sign-{i:02d}') if i in (4,5) else ''
        drawn.append(group([icon,mark,sign],ident=f'stop-{i:02d}',label=f'{i} {cn}',
                           extra=f'data-stop="{i}" '+info(p)))
    return ''.join(drawn)

def orientation():
    # The angular measure is clockwise from the *top of the paper*, not grid north.
    ang=META['north']
    ax,ay=1128,98
    needle=group([path('M0 -38L9 3L0 0L-9 3Z','#E06641'),
                  path('M0 -38L0 0L-9 3Z','#BA563E'),
                  path('M-9 3L0 0L9 3L0 32Z',P),
                  path('M0 0L9 3L0 32Z','#DAECEC'),dot(0,0,3.1,I)],tr(ax,ay,1,ang),ident='north-needle')
    a=[dot(ax,ay,30,'none','#528F97',1.6),needle,
       text(ax+49*sin(radians(ang)),ay-49*cos(radians(ang))+5.7,'N',17.5,'black',I,'middle')]
    x,y=784,91
    length=META['bar500']
    label='1 : '+f"{META['scale']:,}".replace(',',' ')
    b=[text(x+length/2,y-15,label,17,'bold',I,'middle',1.45)]
    for i in range(4):
        b.append(rect(x+i*length/4,y,length/4,6.5,I if i%2==0 else P))
    b+=[rect(x,y,length,6.5,'none',I,1,extra='id="scale-500m"')]
    for u,label in ((0,'0'),(.5,'250'),(1,'500 m')):
        b.append(text(x+u*length,y+27,label,14.5,'bold',I,'middle',.3))
    return (group(a,ident='true-north',label='真北')+
            group(b,ident='map-scale',label='A4 原尺寸 1∶12,000 · 五百米'))

def waterfront():
    edge=xy_path(DATA['bank'])
    back=xy_path([[x,y+16] for x,y in reversed(DATA['bank'])])
    bank=[path(edge+'V1215'+FAR,WATER),
          path(edge+'L'+back[1:]+'Z',NEAR),
          path('M0 1269C170 1244 276 1275 432 1263C739 1243 1038 1179 1240 1195V1215'+FAR,DEEP),
          line(edge,'#D9F0ED',3.4,'id="osm-shore"'),
          line('M23 1080L106 1075M201 1071L245 1062M312 1052L402 1042M612 1015L699 1004'
               'M796 993L850 987M1110 977L1214 964',GLINT,2.65)]
    return ''.join([group(bank,ident='water',label='长江 · OSM 汉口岸线'),
        group(ripples(),ident='ripples',label='水纹与江鸥'),
        river_type(.54,.58,25.8),place(sail(),211,1192,1.02),
        place(jetty(),83,-60)])

def promenade():
    t=[tree(x,y,k,col) for x,y,k,col in [
        (83,1037,.73,LEAF),(238,1013,.77,JADE),(259,1011,.59,LEAF),
        (488,973,.85,LEAF),(506,971,.64,JADE),(810,938,.83,JADE),
        (826,937,.65,LEAF),(1082,920,.76,JADE),(1100,918,.92,LEAF),(1120,913,.61,LEAF)]]
    t += [text(654,954,'汉口江滩',16.7,'medium','#3C6F78','middle',4,angle=-7.2)]
    return ''.join(t)

def motifs():
    a=[tree(x,y,k) for x,y,k in [(135,370,.86),(293,402,.81),(484,511,.71),
       (544,359,.73),(753,311,.85),(876,435,.75),(967,351,.63),(1118,494,.81),
       (599,846,.66),(585,848,.83),(280,917,.76),(1136,718,.82)]]
    for item,x,y,k,angle in [
        (iced,161,303,.81,-8),(cup,339,194,.90,6),(soda,394,351,.81,6),
        (noodles,547,211,1.17,-6),(doupi,683,291,1.05,-7),
        (iced,906,293,.96,4),(cup,1101,359,1.02,5),
        (soda,690,508,.85,7),(noodles,825,504,.96,-6),(iced,1122,515,.78,7),
        (doupi,255,714,.80,-4),(cup,305,875,.88,12),
        (iced,491,768,.80,-9),(noodles,922,778,.79,1),(soda,1137,616,.70,5)]:
        a.append(place(item(),x,y,k,angle))
    return ''.join(a)

def credits():
    return ''.join([text(86,1730,'路网与岸线  © OpenStreetMap contributors',13.3,'sans-note','#355E66'),
       text(1155,1730,'点位与路线取自高德地图    ·    以编号圆心定位，插画不按比例绘制',13.3,'sans-note','#355E66','end')])

def mapped_index():
    # The last AMap point identifies the ticket office on shore, not a boarding gate.
    names=list(STOPS)
    if '售票处' in DATA['stops'][-1]['resolved']:
        names[-1]=('粤汉码头售票处','Yuehan Wharf Ticket Office',*STOPS[-1][2:])
    return directory(names)

def draw(texture=True):
    return ''.join(['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" ',
        'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" ',
        'viewBox="0 0 1240 1754" width="210mm" height="297mm" preserveAspectRatio="none" role="img" ',
        'aria-labelledby="title desc" stroke-linejoin="round" stroke-linecap="round">',
        '<title id="title">汉口漫游 · Hankou Walk</title>',
        '<desc id="desc">江汉关博物馆至粤汉码头售票处，十站约 5.7 公里。A4 原尺寸比例尺 1∶12,000。'
        '地标以编号圆心为准，食物与建筑插画不按比例绘制。河面下缘为图幅裁边。'
        '点位及路线取自高德地图。路网和长江汉口岸线 © OpenStreetMap contributors。'
        'https://www.openstreetmap.org/copyright</desc>',
        layer(rect(0,0,W,H,B),'background','水蓝色纸底'),
        layer(roads(),'streets','白色街道 · OSM'),walk(),
        layer(place(title(),5,15,1.15),'heading','汉口漫游'),
        layer(orientation(),'compass-scale','指北针与图示比例尺'),
        layer(street_type(),'names','街道名称'),
        layer(motifs(),'corners','街角小景'),
        layer(promenade(),'embankment','汉口江滩'),
        layer(waterfront(),'yangtze','长江与码头'),
        layer(metro_stops(),'metro','地铁车站'),
        layer(places(),'landmarks','地标与编号'),
        layer(mapped_index(),'directory','图例与地名索引'),
        layer(credits(),'sources','数据来源'),
        layer(paper_grain(W,H),'grain','纸纹') if texture else '','</svg>'])
