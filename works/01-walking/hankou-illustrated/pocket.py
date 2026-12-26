"""Square neighbourhood guide. Locations are design coordinates, not a metric projection."""
from plate import *
from minis import (clock,emporium,baoyuan,xianan,brick_corner,villa,street,cafe,gate,ferry,
                   noodles,doupi,iced,cup,soda,subway,tree,bird,wave,JADE,CLOUD)

SIZE=CFG['size']
STOPS=CFG['stops']
assert sum(DATA['metres'])==DATA['total']

# Select and straighten the principal connections. Open line ends are intentional.
STREETS = [
 (17,'M232 103L531 111L762 131L1062 163'),
 (13,'M126 176L356 184L553 211L608 222'),
 (11,'M361 224L546 253'),
 (18,'M112 233L239 238L367 248'),
 (25,'M105 320L242 317L363 318L493 316L715 326L852 333L980 427'),
 (16,'M218 409L368 408L507 411L702 417L813 421L1101 432'),
 (20,'M211 505L582 496L680 565'),
 (17,'M184 623L362 605L544 579L683 566L818 570L1002 568'),
 (26,'M111 719L199 713L353 709L543 691L700 678L1095 628'),
 (16,'M131 153L124 402L120 466'),
 (30,'M263 84L234 236L191 709L186 758'),
 (13,'M112 393L220 393'),
 (11,'M295 410L280 614'),
 (23,'M370 82L362 317L373 508L340 740'),
 (13,'M477 104L462 309'),
 (22,'M482 320L559 253L708 125L748 82'),
 (14,'M501 318L479 500M462 590L448 700'),
 (15,'M599 76L595 222'),
 (16,'M598 322L581 498L543 691'),
 (25,'M712 315L704 416L681 565L695 676'),
 (12,'M828 139L828 250L852 333'),
 (15,'M851 331L931 146'),
 (14,'M817 420L813 570'),
 (14,'M884 351L878 650'),
 (24,'M989 118L980 349L984 638L981 680'),
 (14,'M1052 431L1054 633'),
 (12,'M878 540L1055 540L1124 504'),
 (13,'M994 429L1053 465L1116 483'),
 (17,'M899 648L889 730'),
 (11,'M828 250L1001 258'),
 (10,'M718 235L711 329'),
 (10,'M130 277L229 281'),
 (12,'M524 497L520 582L496 695')
]

def title():
    # A small monoline wordmark drawn for this sheet.
    strokes=[
      'M3 4L7 8M1 16L5 19M1 35L8 25M14 6Q25 5 33 5Q31 20 12 35M16 12Q22 26 36 34',
      'M4 6L5 34M5 7Q18 5 32 6L31 33M6 31L31 30',
      'M2 4L6 8M1 16L5 19M1 35L7 26M14 12L14 3L32 2V12ZM15 7L31 7M11 22L11 16L35 15V22L11 22M19 17V21M27 17V21M13 26L32 25Q26 33 10 36M16 27Q25 34 36 35',
      'M1 5L5 8M0 16L4 19M0 35L5 26M14 3L16 8M9 11L22 10M14 12Q14 25 8 34M14 18H20Q20 33 17 35L14 34M28 3L23 13M27 9H36M25 16H35L30 22V32Q30 36 26 34M24 25L37 24'
    ]
    return group([place(line(d,'#FFFFFF',3.55),i*45,.9*(i%2),1,-2) for i,d in enumerate(strokes)]+[
        text(0,59,'HANKOU WALK',14.6,'black','#FFFFFF',space=.83),
        text(174,59,f"{DATA['total']/1000:.1f} km",14.6,'bold','#FFFFFF','end',.25)],tr(43,43,.94),ident='wordmark',label=CFG['title'])

def street_grid():
    return ''.join(line(d,P,w,'stroke-linecap="butt"') for w,d in STREETS)

def road_label(x,y,s,angle=0,size=15.6,gap=3.6):
    # Give the type a small cutout in the optional dotted path.
    span=size*len(s)+gap*(len(s)-1)+7
    if abs(angle)>55:
        bg=rect(-5,-span/2,10,span,P)
        chars=[text(0,(i-(len(s)-1)*.5)*(size+gap)+size*.36,ch,size,'medium',I,'middle') for i,ch in enumerate(s)]
        return place([bg,*chars],x,y,1,angle-90)
    return place([rect(-span/2,-5,span,10,P),text(0,size*.36,s,size,'medium',I,'middle',gap)],x,y,1,angle)

def plaque(x,y,zh,en,w):
    return place([rect(-w/2,-20,w,23,I),text(0,-3,zh,16.1,'medium',P,'middle',2.1),
                 text(0,21,en,14,'bold',I,'middle',.15,limit=w+24)],x,y)

def labels():
    return ''.join([
         road_label(482,110,'京汉大道',1.7,14.6),
         road_label(222,318,'中山大道',-1.6,16.8),
         road_label(365,363,'南京路',86,15.4,3),
         road_label(210,510,'江汉路',95,16.5,5),
         road_label(296,710,'沿江大道',-1.5,16.3),
         road_label(936,425.5,'胜利街',2.3,13.7),
         road_label(301,503,'鄱阳街',-1.4,13.8),
         road_label(753,568,'洞庭街',1.3,13.6),
         road_label(982,507,'一元路',90,15.4,5),
         road_label(613,205,'大智路',-41,15),
         plaque(145,387,'江汉路站','Jianghan Road',112),
         plaque(746,199,'大智路站','Dazhi Road',112),
         plaque(468,534,'咸安坊','Xian’anfang',95),
         plaque(608,638,'巴公房子','Bagong House',111),
         text(458,780,'长 江',21,'medium',CLOUD,'middle',3),
         text(494,779,'Yangtze River',17,'bold',CLOUD,space=1.1),
    ])

def number(x,y,v,r=21,rim=0):
    val=str(v)
    size=r*(1.24 if len(val)==1 else 1.03)
    disc=dot(x,y,r+rim/2,T,P,rim) if rim else dot(x,y,r,T)
    return disc+text(x,y+size*.345,val,size,'bold',P,'middle',-.25)

TREES = [(281,216,.82),(208,365,.82),(273,561,.73),(287,561,.94),(505,291,.72),
        (667,264,.73),(811,301,.81),(782,546,.71),(853,546,.63),(1009,591,.79),(1023,592,.58),
        (412,671,.84),(791,713,.71)]
MOTIFS = [
        (iced,183,278,.72,-8),(noodles,304,279,.72,4),
        (subway,142,346,.91,0),(subway,704,134,.99,0),
        (soda,323,458,.73,8),(doupi,337,543,.76,-13),
        (noodles,827,94,1.22,-7),(iced,872,211,.94,6),
        (doupi,1034,226,1.11,8),(cup,920,304,1,6),
        (iced,645,371,.89,-8),(soda,760,279,.87,-7),
        (noodles,1087,385,.89,6),
        (cup,944,510,.72,7),(iced,916,528,.68,-7),
        (soda,851,609,.8,6),(cup,396,572,.84,12)
    ]

def extras():
    a=[]
    for x,y,k in TREES:
        a.append(tree(x,y,k))
    for func,x,y,k,turn in MOTIFS:
        a.append(place(func(),x,y,k,turn))
    a += [bird(1043,702,.92,8),bird(1070,688,.60,-7),
           wave(262,769,.95),wave(321,786,.73),wave(689,765,.76),wave(779,779,.94),wave(1051,771,.78)]
    return ''.join(a)

FACADES=[
    (clock,149,691,1.02),
   (emporium,218,220,.91),
   (baoyuan,415,241,.94),
   (xianan,472,485,1.00),
    (brick_corner,615,560,.96),
    (villa,745,649,.88),
   (street,738,394,1.00),
    (cafe,866,479,.94),
   (gate,998,333,1.04),
    (ferry,978,751,1.02)
]

def landmarks():
    b=[]
    for i,(func,x,y,k) in enumerate(FACADES,1):
        cn,en,px,py=STOPS[i-1]
        b.append(group([place(func(),x,y,k),number(px,py,i)],ident=f'stop-{i:02d}',label=f'{i} {cn}',extra=f'data-stop="{i}"'))
    return ''.join(b)

KEY=[(noodles,'热干面','Hot dry noodles'),(doupi,'三鲜豆皮','Doupi'),
     (iced,'街角咖啡','Coffee'),(soda,'橘子汽水','Orange soda'),(subway,'地铁站','Metro station')]

def key():
    b=[]
    for i,(func,cn,en) in enumerate(KEY):
        y=854+66*i
        b+=[place(func(),93,y,.91 if i!=4 else 1.09),
            text(131,y,cn,21,'medium',I,space=.2),
            text(131,y+20,en,16.7,'latin',I)]
    for i,(cn,en,_,__) in enumerate(STOPS):
        x=416 if i<5 else 809
        y=854+(i%5)*66
        b.append(group([number(x,y+1,i+1,18.8),
               text(x+35,y,cn,21,'medium',I,space=.2),
               text(x+35,y+20,en,16.7,'latin',I)],ident=f'index-{i+1:02d}',label=cn,extra=f'data-stop="{i+1}"'))
    return ''.join(b)

def paper_grain(width=1200,height=1200):
    return '''<defs><filter id="tooth" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency=".74" numOctaves="3" seed="17" stitchTiles="stitch"/>
    <feColorMatrix type="matrix" values=".62 .62 .62 0 -.43  .62 .62 .62 0 -.43  .62 .62 .62 0 -.43  0 0 0 0 1"/>
    </filter></defs>
    <rect width="WIDTH" height="HEIGHT" opacity=".066" filter="url(#tooth)" pointer-events="none"/>'''.replace('WIDTH',str(width)).replace('HEIGHT',str(height))

def optional_walk():
    # This is a trace of the schematic grid, not a geographic track for turn-by-turn navigation.
    p=[row[2:] for row in STOPS]
    # Fold back at 6, 7 and 9 without overprinting a second set of dots.
    paths=[
        [p[0],(191,713),p[1],p[2],(362,318),(373,501),(408,500),(524,497),(520,582),(610,573),
         p[4],(664,567),(681,566),(813,570),p[7],(817,421),(982,427),(984,642),(899,652),p[9]],
        [p[3],(408,500)], [p[5],(681,566),p[6]], [p[8],(982,427)]]
    lines=[line(xy_path(pts),'#D96546',5.15,'stroke-dasharray="3.6 9"') for pts in paths]
    return group(lines,ident='walk',label='步行顺序示意（默认隐藏）',
                 extra='inkscape:groupmode="layer" style="display:none" pointer-events="none"')

def draw(texture=True):
    return ''.join(['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
             'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
             'viewBox="0 0 1200 1200" width="1200" height="1200" role="img" '
             'aria-labelledby="title desc" stroke-linejoin="round" stroke-linecap="round">',
             '<title id="title">汉口漫游 · Hankou Walk</title>',
             '<desc id="desc">江汉关博物馆至粤汉码头，十站约 5.7 公里。'
             '街道为示意，餐饮图标为街区意象。路线顺序参考高德地图，路网参考 © OpenStreetMap contributors。'
             'https://www.openstreetmap.org/copyright</desc>',
             layer(rect(0,0,SIZE,SIZE,B),'background','水蓝色纸底'),
             layer(street_grid(),'streets','白色街道'),optional_walk(),layer(title(),'heading','汉口漫游'),
             layer(labels(),'names','路名与街牌'),layer(extras(),'corners','街角小景'),
             layer(landmarks(),'landmarks','十处地标'),layer(key(),'directory','图例与地名索引'),
             layer(paper_grain(),'grain','纸纹') if texture else '','</svg>'])
