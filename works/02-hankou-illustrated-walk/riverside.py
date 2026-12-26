"""A4 reflow. The ten-stop itinerary shares its streets and illustrations with the square edition."""
from math import atan, tan, degrees, radians
import re
from plate import (CFG, P, I, R, B, T, dot, ellipse, line, path, rect, rule, group, layer,
                   place, text, tr)
from minis import (tree, bird, wave, ferry, CLOUD, MILK, INDIGO, JADE, LEAF, SAND, WOOD, CLAY)
from pocket import (STOPS, STREETS, FACADES, KEY, MOTIFS, TREES, road_label, plaque,
                    title, optional_walk, number, paper_grain)

W,H=1240,1754
# Re-space junctions vertically, preserving proportions of buildings, text, and round numbers.
DX,DY,SY=20,28,1.34
def Y(y):
    return DY+SY*y

def roads():
    def project(m):
        op,x,y=m.groups()
        return f'{op}{DX+int(x)} {Y(int(y)):.2f}'
    return ''.join(line(re.sub(r'([ML])(\d+) (\d+)',project,d),P,sw*1.10,'stroke-linecap="butt"')
                   for sw,d in STREETS)

def street_labels():
    a=[]
    for x,y,name,angle,size,tracking in [
        (482,110,'京汉大道',1.7,15.3,4.6),(222,318,'中山大道',-1.6,17.7,4.5),
        (365,363,'南京路',86,16.5,5),(210,510,'江汉路',95,18,7),
        (296,710,'沿江大道',-1.5,17.5,4),(936,425.5,'胜利街',2.3,14.5,3.6),
        (301,503,'鄱阳街',-1.4,14.6,4),(753,568,'洞庭街',1.3,14.3,3.4),
        (982,507,'一元路',90,16.4,6),(613,205,'大智路',-41,16.3,4.1)]:
        direction=degrees(atan(SY*tan(radians(angle))))
        if angle>90: direction+=180
        a.append(road_label(x+DX,Y(y),name,direction,size,tracking))
    for x,y,cn,en,width in [(145,386,'江汉路站','Jianghan Road',110),
                             (746,199,'大智路站','Dazhi Road',110),
                             (466,534,'咸安坊','Xian’anfang',92),
                             (607,638,'巴公房子','Bagong House',108)]:
        a.append(place(plaque(0,0,cn,en,width),x+DX,Y(y),1.065))
    return ''.join(a)

def tiny_scenes():
    a=[tree(x+DX,Y(y),k*1.12) for x,y,k in TREES[:-1]]
    for func,x,y,k,turn in MOTIFS:
        if (x,y)==(827,94): y=87
        if (x,y)==(920,304): x=911
        if (x,y)==(396,572): y=574
        if (x,y)==(337,543): x=330
        a.append(place(func(),x+DX,Y(y),k*1.13,turn))
    return ''.join(a)

def landmarks():
    a=[]
    for i,(func,x,y,k) in enumerate(FACADES,1):
        cn,en,px,py=STOPS[i-1]
        x,y,px,py=x+DX,Y(y),px+DX,Y(py)
        k*=1.085
        if i==1: x-=6
        if i==4: x-=6
        if i==5: x+=2
        if i==6: x+=3
        if i==7: x-=6
        if i==8: x-=3
        if i==9: x+=6
        if i==10: x,y,k,py=1038,1142,1.52,983
        badge=number(px,py,i,22.3,rim=2.5 if i==10 else 0)
        a.append(group([place(func(),x,y,k),badge],ident=f'stop-{i:02d}',label=f'{i} {cn}',extra=f'data-stop="{i}"'))
    return ''.join(a)

# A continuous waterfront, with the promenade and the end of the walk on its landward side.
BANK='M0 1060C112 1065 211 1041 340 1045S578 1016 726 1009S1016 938 1240 931'
FAR='C1050 1211 905 1246 733 1255S438 1294 267 1280S107 1281 0 1291Z'
WATER='#378FB4'
NEAR='#68B8CD'
DEEP='#2E85AC'
GLINT='#8CCDDD'

def shore():
    return ''.join([
        path(BANK+'V1215'+FAR,WATER),
        path(BANK+'L1240 950C1013 954 871 1024 724 1027S449 1065 333 1061S91 1085 0 1076Z',NEAR),
        path('M0 1269C170 1244 276 1275 432 1263C739 1243 1038 1179 1240 1195V1215'+FAR,DEEP),
        line(BANK,'#D9F0ED',4.0),
        line('M12 1087Q87 1093 175 1076M196 1073Q236 1067 270 1069M453 1061Q507 1055 534 1051'
             'M646 1040L753 1032M773 1029L820 1022M1070 976Q1140 961 1227 961',GLINT,2.75)])

def jetty():
    # A short timber landing at Yuehan Wharf.
    a=[rect(-9,-8,18,61,SAND),rect(-40,43,80,14,'#D4A06A'),rect(-40,54,80,5,WOOD),
       rect(-11,-5,3,51,WOOD),rect(8,-5,3,51,WOOD)]
    for y in [13,20,27,34,41]:
        a.append(rule(-8,y,8,y,'#BE8C5A',1.6))
    for x in [-36,-13,13,36]:
        a+= [rect(x-2.5,44,5,18,WOOD,r=1),ellipse(x,44,2.8,1.85,MILK)]
    return place(a,913,999,1.02,-4)

def sail():
    return ''.join([
        path('M-50 -15L54 -17Q46 -3 33 0H-32Q-47 -6 -50 -15Z',INDIGO),
        path('M-43 -11L48 -13L44 -8H-38Z',CLAY),
        rule(-4,-85,-4,-15,'#465D64',3.4),
        path('M-9 -73Q-18 -42 -45 -20L-9 -22Z',MILK),
        path('M0 -75Q30 -52 41 -23L0 -22Z',CLOUD),
        path('M0 -75Q11 -65 18 -56L0 -53ZM0 -42L29 -44L34 -35L0 -33Z','#F3A357'),
        path('M-4 -85L-31 -80L-4 -75Z',R),
        line('M-66 3q11 5 22 0t22 0t22 0t22 0t22 0t22 0M-31 12q9 4 18 0t18 0t18 0',CLOUD,2.7)])

def river_type(scale=1,opacity=1,english_size=20.8):
    # Hand-lettered as a pair with the masthead.
    carving=['M49 3Q39 12 28 17M2 29Q27 26 61 25M15 3Q15 29 14 59L34 49M29 28Q40 45 61 56',
             'M4 5L14 13M1 24L10 31M3 56Q10 48 16 37M25 10L58 8M42 10L41 53M19 55L64 53']
    a=[place(line(carving[0],'#FFFEF6',6.1),-84,-48,1.06,-1),
       place(line(carving[1],'#FFFEF6',6.1),16,-48,1.06,1),
       text(0,54,'YANGTZE RIVER',english_size,'bold',CLOUD,'middle',3.9)]
    return group(a,tr(620,1147,scale,-4.8),ident='river-lettering',label='长江 · Yangtze River',
                 extra=f'opacity="{opacity}"' if opacity!=1 else '')

def ripples():
    b=[]
    for x,y,k in [(65,1177,.96),(345,1136,.82),(369,1207,.9),
        (471,1128,.68),(800,1169,1.03),(848,1083,.75),(1161,1101,.92),
        (191,1245,.72),(726,1226,.58),(1150,1178,.53)]:
        b.append(wave(x,y,k))
    b.append(line('M19 1129Q48 1124 78 1126M87 1126H107M50 1237L144 1230M288 1228L331 1225'
                  'M375 1094Q408 1089 438 1090M341 1167L415 1160M459 1235L536 1227M746 1090L784 1084'
                  'M811 1207L857 1200M872 1200L892 1197M1090 1193L1132 1187M1127 1058L1214 1047',GLINT,2.6))
    b.append(line('M940 1141Q897 1140 866 1147M959 1151Q931 1151 912 1156M992 1176L1088 1172',GLINT,3))
    b+= [bird(305,1095,.82,8),bird(274,1116,1.06,-7),bird(1148,1021,1.31,9),bird(1182,1000,.87,-9)]
    return ''.join(b)

def river():
    return group(shore(),ident='water',label='江面与岸线') + group(ripples(),ident='ripples',label='水纹与江鸥')+river_type()+place(sail(),211,1192,1.02)+jetty()

def embankment():
    a=[tree(x,y,k,col) for x,y,k,col in [(88,1039,.94,JADE),(107,1037,.66,LEAF),(423,1018,.89,LEAF),
               (450,1017,.7,JADE),(784,975,.84,JADE),(800,975,.66,LEAF),(1064,931,.79,LEAF),
               (1082,925,.92,JADE),(1101,924,.65,LEAF)]]
    a.append(text(613,1006,'汉口江滩',17,'medium','#3C6F78','middle',4.4,angle=-6.3))
    return ''.join(a)

def directory(stops=STOPS):
    a=[]
    for i,(func,cn,en) in enumerate(KEY):
        y=1360+75*i
        a += [place(func(),109,y,1.01 if i!=4 else 1.25),
              text(151,y,cn,22.5,'medium',I,space=.35),
              text(151,y+22,en,17.75,'latin',I)]
    for i,(cn,en,_,__) in enumerate(stops):
        x=432 if i<5 else 840
        y=1360+(i%5)*75
        a.append(group([number(x,y+1,i+1,20.2),
                    text(x+38,y,cn,22.5,'medium',I,space=.35),
                    text(x+38,y+22,en,17.75,'latin',I)],
                 ident=f'index-{i+1:02d}',label=cn,extra=f'data-stop="{i+1}"'))
    return ''.join(a)

def draw(texture=True):
    return ''.join(['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" ',
        'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" ',
        'viewBox="0 0 1240 1754" width="210mm" height="297mm" preserveAspectRatio="none" role="img" ',
        'aria-labelledby="title desc" stroke-linejoin="round" stroke-linecap="round">',
        '<title id="title">汉口漫游 · 长江 · Hankou Walk</title>',
        '<desc id="desc">从江汉关博物馆到粤汉码头，沿长江汉口岸的十站漫游示意图。'
        '步行约 5.7 公里，插画不代表商户位置。路线顺序参考高德地图，街网参考 © OpenStreetMap contributors。'
        'https://www.openstreetmap.org/copyright</desc>',
        layer(rect(0,0,W,H,B),'background','水蓝色纸底'),
        layer(roads(),'streets','白色街道'),group(optional_walk(),tr(DX,DY,1,0,SY)),
        layer(place(title(),5,15,1.15),'heading','汉口漫游'),
        layer(street_labels(),'names','路名与街牌'),
        layer(tiny_scenes(),'corners','街角小景'),
        layer(embankment(),'embankment','汉口江滩'),
        layer(river(),'yangtze','长江 · 江面与码头'),
        layer(landmarks(),'landmarks','十处地标'),
        layer(directory(),'directory','图例与地名索引'),
        layer(paper_grain(W,H),'grain','纸纹') if texture else '','</svg>'])
