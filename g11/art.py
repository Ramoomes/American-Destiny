"""Original vector UI geometry. Regenerate textures with Inkscape and ImageMagick."""
from html import escape
from pathlib import Path
import subprocess, tempfile
from panel import ASSETS, HERE, panel
from verify import Fixture, parse, T, E
from zipfile import ZipFile

def rect(x,y,w,h,fill,edge='none',r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{edge}"/>'

from texture import asset,defs
def svg(w,h,body,style=0):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs(style)}</defs>{body}</svg>\n'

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
            color='#e0d4b7'
            if 'reason' in name:color='#a9c695' if name.endswith('_0') else '#ceae87'
            if kind=='button' and not f.match(r.first('trigger')):
                inner+=rect(2,2,w-4,h-4,'#24323c')
                color='#a79f91'
            size=16 if kind=='button' else (19 if 'title' in name else 15)
            inner+=f'<text x="{w/2+1}" y="{h/2+6}" fill="#120f0c" font-size="{size}" font-family="Liberation Serif, Times New Roman, serif" text-anchor="middle">{escape(label)}</text>'
            inner+=f'<text x="{w/2}" y="{h/2+5}" fill="{color}" font-size="{size}" font-family="Liberation Serif, Times New Roman, serif" text-anchor="middle">{escape(label)}</text>'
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
    for n,key in enumerate(['preview','walnut','admiralty']):
        (HERE/(key+'.svg')).write_text(svg(1016,552,body,n),encoding='utf8')

if __name__=='__main__':
    textures()
    preview()
