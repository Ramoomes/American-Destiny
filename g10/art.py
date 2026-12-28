"""Original vector UI geometry. Regenerate textures with Inkscape and ImageMagick."""
from html import escape
from pathlib import Path
import subprocess, tempfile
from panel import ASSETS, HERE, panel
from verify import Fixture, parse, T, E
from zipfile import ZipFile

def rect(x,y,w,h,fill,edge='none',r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{edge}"/>'

def asset(k):
    if k=='board':
        out=rect(0,0,480,512,'#151b23')+rect(3,3,474,506,'url(#navy)','#cda567',6)
        out+=rect(7,7,466,498,'none','#796547',4)
        for y in (40,184,423):
            out+=f'<path d="M18 {y}H462" stroke="#92764d"/>'
        for i in range(2):
            for j in range(3):
                x=40+24*j+352*i
                out+=f'<path d="M{x} 18l2 5h5l-4 3 2 5-5-3-5 3 2-5-4-3h5z" fill="#dabe86"/>'
        return out+rect(16,111,448,25,'#572f31','#965b42',3)
    if k in ('bill','link'):
        w,h=ASSETS[k]
        return rect(.5,.5,w-1,h-1,'#0a141e','#9e8759',4)+rect(3,3,w-6,h-6,'url(#'+k+')','#6c6455',2)
    return ''.join(rect(44*i+.5,.5,39,11,('#65bdc4' if k.startswith('house') else '#ee9562') if i==int(k[-1]) else '#0b1a29','#917f61',2) for i in range(5))

def svg(w,h,body):
    defs=''
    for key,a,b in [('navy','#233d55','#101c2b'),('bill','#356566','#163b40'),('link','#344e69','#1b3046')]:
        defs+=f'<linearGradient id="{key}" x2="0" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>\n'

def textures():
    with tempfile.TemporaryDirectory() as tmp:
        for k,(w,h) in ASSETS.items():
            path=Path(tmp)/'texture.svg'
            path.write_text(svg(w,h,asset(k)))
            png=path.with_suffix('.png')
            subprocess.run(['inkscape',str(path),'-o',str(png)],check=True)
            subprocess.run(['magick',str(png),'-define','dds:compression=dxt5','-define','dds:mipmaps=0',str(HERE/'art'/('ad_g10_'+k+'.dds'))],check=True)

class Screen(Fixture):
    def match(self,n):
        if n.key=='potential':return all(self.match(c) for c in n.children())
        if n.key=='always':return n.value=='yes'
        return super().match(n)

def view(f,lang):
    _,rules,_,rows,layout=panel()
    rules={c.scalar('name'):c for c in parse(rules).children()}
    assert f.match(rules['ad_g10_panel'].first('potential'))
    art=asset('board')
    for name,kind,x,y,w,h,tex in layout:
        r=rules[name]
        if not f.match(r.first('potential')):continue
        inner=asset(tex) if tex else ''
        if kind!='icon':
            label=rows[name+'_label'][lang]
            color='#faf1db'
            if 'reason' in name:color='#81d8bc' if name.endswith('_0') else '#e7b482'
            if kind=='button' and not f.match(r.first('trigger')):
                inner+=rect(2,2,w-4,h-4,'#24323c')
                color='#aebbc6'
            size=17 if kind=='button' else (19 if 'title' in name else 15)
            inner+=f'<text x="{w/2}" y="{h/2+5}" fill="{color}" font-size="{size}" font-family="DejaVu Serif" text-anchor="middle">{escape(label)}</text>'
        art+=f'<g transform="translate({x} {y})">{inner}</g>\n'
    return art

def preview():
    with ZipFile(next((HERE.parent/'dist').glob('*2.4_EN_Safe.zip'))) as z:
        t,e=(parse(z.read(next(p for p in z.namelist() if p.endswith('/'+k))).decode()) for k in (T,E))
    tree=t,e,{}
    a,b=Screen(tree,1,3),Screen(tree,3,1)
    b.fire('federalist')
    b.fire('federal')
    body=rect(0,0,1016,552,'#09121b')
    for x,f,i in [(20,a,1),(516,b,0)]:body+=f'<g transform="translate({x} 20)">'+view(f,i)+'</g>'
    (HERE/'preview.svg').write_text(svg(1016,552,body),encoding='utf8')

if __name__=='__main__':
    textures()
    preview()
