"""Check the final V5 artwork and exported coordinates independently of the drawing transforms."""
from itertools import combinations
from math import atan2, degrees, hypot
from pathlib import Path
import json
import re
import sys
from xml.etree import ElementTree as ET
from pyproj import Geod

WORK = Path(__file__).resolve().parent
STEM = 'hankou_schematic_guide_v5'
OUT = WORK / 'outputs'
GEOD = Geod(ellps='WGS84')
sys.path.insert(0,str(WORK.parents[2]/'shared'/'geography'))
from coordinates import wgs84_to_gcj02

def numbers(s):
    return list(map(float, re.findall(r'-?\d+(?:\.\d+)?',s)))

def read(f):
    return json.loads(f.read_text('utf8'))

def verify(directory=OUT):
    src=WORK.parent/'hankou-risograph'/'data'
    places=read(src/'hankou_amap_pois.json')
    original={p['input_name']:p for p in places['pois']+places['metros']}
    route=read(src/'hankou_amap_walking_route.json')
    data=read(directory/(STEM+'.geojson'))
    pins=[p for p in data['features'] if p['geometry']['type']=='Point']
    legs=[p for p in data['features'] if p['geometry']['type']=='LineString']
    assert (len(pins),len(legs))==(13,9)
    assert sum(p['properties']['distance_m'] for p in legs)==route['total_distance_m']
    for pin in pins:
        p=original[pin['properties']['name']]
        raw=p['lng_gcj02'],p['lat_gcj02']
        assert GEOD.inv(*raw,*wgs84_to_gcj02(*pin['geometry']['coordinates']))[2]<.001
    for suffix in ('.svg','_editable.svg'):
        svg=ET.parse(directory/(STEM+suffix)).getroot()
        byid={e.get('id'):e for e in svg.iter() if e.get('id')}
        assert (svg.get('width'),svg.get('height'))==('210mm','297mm')
        _,_,width,height=numbers(svg.get('viewBox'))
        kx,ky=210/width,297/height
        bar_mm=float(byid['scale-500m'].get('width'))*kx
        assert abs(bar_mm*12-500)<.01
        north=numbers(byid['north-needle'].get('transform'))[-1]
        positions=[]
        gaps=[]
        for p in pins:
            node=byid[p['id']]
            ll=p['geometry']['coordinates']
            assert [float(node.get(key)) for key in ('data-lon','data-lat')]==ll
            if p['properties']['kind']=='landmark':
                c=node.find('{*}circle')
                x,y,r=[float(c.get(k)) for k in ('cx','cy','r')]
            else:
                x,y,scale=numbers(node[0].get('transform'))
                r=float(node[0].find('{*}circle').get('r'))*scale
            positions.append((x,y,ll))
            sign=node.find('./{*}g[@class="map-caption"]')
            if sign is not None:
                tx,ty=numbers(sign.get('transform'))
                left,top=numbers(sign[0].get('transform'))
                bg=sign[0].find('{*}rect')
                assert abs(tx+left+float(bg.get('x'))+float(bg.get('width'))/2-x)<.01
                gaps.append((ty+top+float(bg.get('y'))-y-r)*ky)
        assert len(gaps)==5 and all(.97<g<1.0 for g in gaps)
        distances,angles=[],[]
        def compare(a,b):
            x,y,ll=a
            u,v,gg=b
            dx,dy=(u-x)*kx*12,(v-y)*ky*12
            az,_,d=GEOD.inv(*ll,*gg)
            distances.append(abs(hypot(dx,dy)-d))
            if d>100:
                angles.append(abs((degrees(atan2(dx,-dy))-az-north+180)%360-180))
        for a,b in combinations(positions,2):
            compare(a,b)
        for leg,source in zip(legs,route['legs'],strict=True):
            path=byid[leg['id']]
            assert int(path.get('data-metres'))==source['distance_m']==leg['properties']['distance_m']
            values=iter(numbers(path.get('d')))
            for (x,y),ll in zip(zip(values,values,strict=True),leg['geometry']['coordinates'],strict=True):
                compare(positions[0],(x,y,ll))
        assert max(distances)<.1 and max(angles)<.04
        print(suffix, '13 markers, 9 legs, 5 captions, gap %.3f–%.3f mm' % (min(gaps),max(gaps)))
        print('  Bar %.4f mm, north %.2f°, max diagram vs coordinates %.3f m / %.4f°' %
              (bar_mm,north,max(distances),max(angles)))

if __name__=='__main__':
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else OUT)
