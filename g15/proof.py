"""Private proofs. Render outside the checkout with ImageMagick and Inkscape."""
from style import *
from html import escape
import subprocess,base64,sys,functools
IMAGES={}
def prepare(folder):
    images={sha(p):p for p in Path(folder).glob('*.png')}
    for row in csv.DictReader((DOC/'ASSET_PROVENANCE.csv').open(encoding='utf8')):
        name=row['name']
        if name==SHIELD:name='mask' if row['texture'].endswith('tga') else 'overlay'
        IMAGES[name]=images[row['preview_sha256']]
@functools.lru_cache(None)
def data(k):
    raw=IMAGES[k].read_bytes()
    if k=='mask':
        raw=subprocess.check_output(['magick',str(IMAGES[k]),'-alpha','extract','-alpha','off','png:-'])
    return 'data:image/png;base64,'+base64.b64encode(raw).decode()
class Sheet:
    def __init__(self,w,h):
        self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}"><rect width="100%" height="100%" fill="#151d25"/>']
    def image(self,k,x,y,w=None,h=None):
        a,b=struct.unpack(">II",IMAGES[k].read_bytes()[16:24])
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
    s=Sheet(780,340)
    s.text(390,42,'AMERICAN DESTINY    ·    Образцы интерфейса', '#f6cd97',26)
    for i in range(5):
        x,y=45,70+i*46
        s.image('GFX_piety_bar_bg',x+33,y+14)
        s.image('GFX_statist_vs_orangist_frame',x,y)
        s.image('GFX_war_overview_indicator',x+33+32*i,y+7)
        s.text(x+123+32*(i-2),y+26,str(i))
        s.text(x+270,y+26,str(i)+'/4')
    for i,k in enumerate(['Принять','Недоступно','Действует','Исполнено']):
        s.image(BTN,394,76+i*48)
        s.text(470,98+i*48,k,['#ffefca','#a39e93','#f2cf91','#bfdda6'][i])
    for i,key in enumerate([STAR,'GFX_text_adm','GFX_text_mil','GFX_text_dip','GFX_icon_gold_font_medium']):
        s.image(key,616,79+40*i)
    s.image(LOCAL,400,270)
    s.text(512,292,'Школа округа · 35')
    s.save(out,'00-components')
