"""Private proofs. Render outside the checkout with ImageMagick and Inkscape."""
from style import *
from html import escape
import subprocess,base64,sys,functools
@functools.lru_cache(None)
def data(k):
    raw=subprocess.check_output(['magick',str(art(k)),'png:-'])
    return 'data:image/png;base64,'+base64.b64encode(raw).decode()
class Sheet:
    def __init__(self,w,h):
        self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}"><rect width="100%" height="100%" fill="#151d25"/>']
    def image(self,k,x,y,w=None,h=None):
        a,b=ASSETS.get(k,(w,h))
        self.parts.append(f'<image x="{x}" y="{y}" width="{w or a}" height="{h or b}" preserveAspectRatio="none" xlink:href="{data(k)}"/>')
    def text(self,x,y,s,color='#f3e8cc',size=17):
        self.parts.append(f'<text x="{x}" y="{y}" font-family="Liberation Serif" text-anchor="middle" font-size="{size}" fill="{color}">{escape(s)}</text>')
    def save(self,out,name):
        out=Path(out).resolve()
        if out.is_relative_to(ROOT):raise ValueError('private output only')
        out.mkdir(exist_ok=True,parents=True)
        p=out/(name+'.svg')
        p.write_text(''.join(self.parts)+'</svg>',encoding='utf8')
        subprocess.run(['inkscape',str(p),'--export-filename='+str(p.with_suffix('.png'))],check=True)
def samples(out):
    s=Sheet(780,328)
    s.text(390,38,'AMERICAN DESTINY    ·    Федеральный регистр', '#eed09a',26)
    for i in range(5):
        for j,m in enumerate(('house','rift')):
            s.image(m+str(i),50+j*250,94+i*27)
        s.text(282,105+i*27,str(i))
    for i,v in enumerate(['Влияние центра','Раскол Союза']):s.text(158+i*250,77,v)
    for i,k in enumerate(['Открыть','Недоступно','Действует','Исполнено']):
        s.image('link',575,75+i*41)
        s.text(647,97+i*41,k,['#ffefca','#a39e93','#f2cf91','#bfdda6'][i])
    s.image('bill',50,246)
    s.text(158,267,'Школа в округе · 35')
    s.text(497,266,'Образцы G11    /    состояния условны    /    макет G15')
    s.save(out,'00-components')
if __name__=='__main__':samples(sys.argv[1])
