"""Render the pocket sheet without web fonts, API calls, or a browser server."""
import argparse, os, shutil, struct, zlib
from pathlib import Path
from xml.etree import ElementTree as ET
import fitz
from playwright.sync_api import sync_playwright
import plate, pocket
from plate import BASE, CFG

NAME='hankou_schematic_guide_v3'
OUT=BASE/'outputs'
W=H=CFG['size']
draw=pocket.draw

def choose_layout(a4=False,mapped_page=False):
    global NAME, W, H, draw
    if mapped_page:
        import mapped
        NAME='hankou_schematic_guide_v5'
        W,H,draw=mapped.W,mapped.H,mapped.draw
    elif a4:
        import riverside
        NAME='hankou_schematic_guide_v4'
        W,H,draw=riverside.W,riverside.H,riverside.draw
    else:
        NAME='hankou_schematic_guide_v3'
        W=H=CFG['size']
        draw=pocket.draw

def svg(outline=True,texture=True):
    plate.OUTLINE=outline
    s=draw(texture=texture)
    root=ET.fromstring(s)
    ids=[e.get('id') for e in root.iter() if e.get('id')]
    assert len(ids)==len(set(ids))
    assert sum(k.startswith('stop-') for k in ids)==10
    assert sum(k.startswith('index-') for k in ids)==10
    if W!=H:
        assert root.get('width')=='210mm' and root.get('height')=='297mm'
        assert 'yangtze' in ids and 'river-lettering' in ids
    if NAME.endswith('_v5'):
        assert 'true-north' in ids and 'scale-500m' in ids
        assert sum(k.startswith('sign-') for k in ids)==5
        assert sum(k.startswith('leg-') for k in ids)==9
    assert '<image' not in s and '<script' not in s and 'file:///' not in s
    assert ('<text' in s) != outline
    return s

def launch(p):
    opt=dict(headless=True,args=['--disable-background-networking','--disable-component-update','--no-first-run','--no-default-browser-check','--disable-gpu'])
    if os.name=='nt':
        return p.chromium.launch(channel='msedge',**opt)
    return p.chromium.launch(**opt)

def png_density(data,dpi=300):
    """Write the physical resolution chunk. Leave Chromium's image data untouched."""
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    pxm=round(dpi/0.0254)
    chunk=b'pHYs'+struct.pack('>IIB',pxm,pxm,1)
    assert b'pHYs' not in data[:80]
    return data[:33]+struct.pack('>I',9)+chunk+struct.pack('>I',zlib.crc32(chunk))+data[33:]

def page_for(browser,art,zoom=1):
    page=browser.new_page(viewport={'width':W,'height':H},device_scale_factor=zoom)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    page.set_content(f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>@page{{size:{W}px {H}px;margin:0}}*{{margin:0;padding:0}}svg{{display:block;width:{W}px;height:{H}px}}</style><body>{art}</body></html>')
    defects=page.evaluate("""()=>[...document.querySelectorAll('path')].filter(p=>!p.getAttribute('d') || !p.getTotalLength()).length""")
    assert not errors,errors
    assert not defects,defects
    assert page.evaluate('document.body.scrollHeight')==H
    assert page.evaluate('document.body.scrollWidth')==W
    return page

def check_viewer(browser,file,qa):
    errors=[]
    page=browser.new_page(viewport={'width':W,'height':H},device_scale_factor=1)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(file.as_uri(),wait_until='load')
    assert not errors,errors
    assert page.locator('#walk').is_hidden()
    if NAME.endswith('_v5'):
        assert '1∶12,000' in page.locator('#wordmark > title').text_content()
        assert '售票处' in page.locator('#stop-10 > title').text_content()
        assert page.locator('[data-lon][data-lat]').count()==13
    for i in range(1,11):
        pin=page.locator(f'#stop-{i:02d}')
        item=page.locator(f'#index-{i:02d}')
        item.click(timeout=2500)
        assert pin.get_attribute('aria-pressed')=='true'
        assert page.locator('[data-stop].on').count()==2
        pin.locator(':scope > circle').click(timeout=2500)
        assert page.locator('[data-stop].on').count()==0
    page.locator('#wordmark').click(timeout=2500)
    assert page.locator('#walk').is_visible()
    if NAME.endswith('_v5'):
        assert page.locator('#walk path').count()==9
        assert page.locator('#stop-01 .building').bounding_box()['width']<120
    if qa: page.screenshot(path=qa/'route.png')
    page.keyboard.press('Escape')
    assert page.locator('#walk').is_hidden()
    page.set_viewport_size({'width':390,'height':794})
    assert page.evaluate('document.documentElement.scrollWidth')==390
    assert abs(page.locator('svg').bounding_box()['height']-390*H/W)<.6
    if qa: page.locator('svg').screenshot(path=qa/'small.png')
    page.locator('#index-08').press('Enter')
    assert page.locator('#stop-08').get_attribute('aria-pressed')=='true'
    assert not errors,errors
    page.close()

def print_pdf(browser,out,qa):
    # The press version has no rasterised grain.
    pr=page_for(browser,svg(texture=False))
    raw=pr.pdf(print_background=True,prefer_css_page_size=True,display_header_footer=False,scale=1)
    pr.close()
    src=fitz.open(stream=raw,filetype='pdf')
    assert src.page_count==1
    assert abs(src[0].rect.width-W*.75)<1.1 and abs(src[0].rect.height-H*.75)<1.1
    mm=72/25.4
    doc=fitz.open()
    dst=doc.new_page(width=210*mm,height=297*mm)
    if W==H:
        x,y,w=10,53.5,190
        dst.show_pdf_page(fitz.Rect(x*mm,y*mm,(x+w)*mm,(y+w)*mm),src,0)
        # Light, short trim marks outside the square on A4.
        for x0,dx in [(x,-1),(x+w,1)]:
            for y0,dy in [(y,-1),(y+w,1)]:
                for h,v in [(dx,0),(0,dy)]:
                    dst.draw_line(((x0+1.5*h)*mm,(y0+1.5*v)*mm),((x0+4*h)*mm,(y0+4*v)*mm),
                                  width=.3,color=(.48,.56,.55))
        subject='十站 · 5.7 km · 190 mm square · A4'
    else:
        # Remove the sub-point surplus added by Chromium at the paper edge.
        source=fitz.Rect(0,0,W*.75,H*.75)
        dst.show_pdf_page(dst.rect,src,0,clip=source,keep_proportion=False)
        subject='长江 · 十站 · 5.7 km · 210 × 297 mm'
    doc.set_metadata({'title':'汉口漫游 · Hankou Walk','subject':subject,'keywords':'武汉, 汉口, 步行示意图, © OpenStreetMap contributors, 高德地图'})
    doc.save(out,garbage=4,deflate=True,clean=True)
    doc.close()
    src.close()
    with fitz.open(out) as check:
        p=check[0]
        print('print:',check.page_count,'page /',round(p.rect.width/mm,2),'x',round(p.rect.height/mm,2),'mm /',len(p.get_images()),'images /',len(p.get_drawings()),'paths',flush=True)
        assert check.page_count==1 and abs(p.rect.width-210*mm)<.02 and abs(p.rect.height-297*mm)<.02
        assert not p.get_images() and len(p.get_drawings())>250
        if NAME.endswith('_v5'):
            bars=[d['rect'] for d in p.get_drawings() if d['type']=='s'
                  and d['rect'].y0<60 and d['rect'].x0>360 and d['rect'].width>100]
            assert len(bars)==1 and abs(bars[0].width/mm-500000/12000)<.02,bars
            print('500 m on the finished PDF:',round(bars[0].width/mm,4),'mm',flush=True)
        proof=p.get_pixmap(matrix=fitz.Matrix(1.55,1.55),alpha=False)
        if W!=H:
            # Catch unintended letterboxing on any side of the full A4 page.
            for x,y in [(1,1),(proof.width-2,1),(1,proof.height-2),(proof.width-2,proof.height-2)]:
                assert proof.pixel(x,y)[0]<200
        if qa: proof.save(qa/'pdf.png')

def main(qa=None, mirror=None):
    OUT.mkdir(exist_ok=True)
    if qa: qa.mkdir(parents=True,exist_ok=True)
    art=svg()
    src=svg(outline=False,texture=False)
    assets={
        NAME+'.svg':art,
        NAME+'_editable.svg':src,
        NAME+'.html':(BASE/'viewer.html').read_text(encoding='utf-8').replace('<!--SHEET-->',art).replace('<main>', '<main class="a4">' if W!=H else '<main>')
    }
    if NAME.endswith('_v5'):
        from mapped import geojson
        assets[NAME+'.geojson']=geojson()
    for name,v in assets.items(): (OUT/name).write_text(v,encoding='utf-8')
    with sync_playwright() as p:
        browser=launch(p)
        for zoom in [1,2]:
            page=page_for(browser,art,zoom)
            data=page.screenshot()
            assert struct.unpack('>II',data[16:24])==(W*zoom,H*zoom)
            dest=(NAME+'_preview.png') if zoom==1 else (NAME+'.png')
            (OUT/dest).write_bytes(png_density(data,150*zoom))
            page.close()
        print('PNG proof and full-resolution render complete',flush=True)
        print_pdf(browser,OUT/(NAME+'_A4.pdf'),qa)
        if qa:
            source_page=page_for(browser,src)
            source_page.screenshot(path=qa/'editable.png')
            source_page.close()
        check_viewer(browser,OUT/(NAME+'.html'),qa)
        browser.close()
    if mirror:
        mirror.mkdir(exist_ok=True,parents=True)
        for file in OUT.glob(NAME+'*'):
            if file.resolve() != (mirror/file.name).resolve(): shutil.copyfile(file,mirror/file.name)
    print(f'Verified SVG, live type, offline HTML, print PDF, {W} × {H} and {2*W} × {2*H} PNGs.',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--a4',action='store_true',help='Draw the full-page A4 river edition (V4).')
    mode.add_argument('--mapped',action='store_true',help='Draw the georeferenced A4 edition (V5).')
    parser.add_argument('--proofs',type=Path,help='Optional folder for printed and browser proofs.')
    parser.add_argument('--mirror',type=Path,help='Optional export directory alongside earlier maps.')
    args=parser.parse_args()
    choose_layout(args.a4,args.mapped)
    main(args.proofs,args.mirror)
