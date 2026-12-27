"""Draw the emitted USA/CN DAG, not a substitute for EU4's own renderer. Pure stdlib."""
import argparse, json, re, textwrap, zipfile
from pathlib import Path
from xml.sax.saxutils import escape
COLORS=['#84652e','#32776b','#36577b','#88534a','#735681']
def titles(repo,ver):
    arc=repo/'dist'/f'American_Destiny_{ver}_RU_GEKS_Safe.zip'
    tr={int(v):k for k,v in json.loads((repo/'data/geks-lt-20261226-map.json').read_text()).items()}
    d={}
    with zipfile.ZipFile(arc) as z:
        for n in sorted(z.namelist()):
            if '/localisation/' not in n or not n.endswith('_l_english.yml'):continue
            # GEKS uses control bytes for Cyrillic: split ONLY on actual LF, not splitlines().
            for line in z.read(n).decode('utf-8-sig').split('\n'):
                m=re.match(r'^\s*([a-z_0-9]+)_title:\d* "(.*)"\s*$',line)
                if m:d[m[1]]=m[2].translate(tr)
    return d
def draw(data,names,branch):
    us=branch=='USA';items={k:v for k,v in data.items() if v['branch']==branch}
    assert set(items)<=set(names),set(items)-set(names)
    rows=max(x['row'] for x in items.values());cols=5 if us else 1
    off=64 if us else 82;dx=275;dy=94;nodew=224;nodeh=59;top=145
    width=off+dx*cols+42;height=top+dy*rows+46
    def xx(slot):return off+((slot-1) if us else 0)*dx
    def yy(row):return top+(row-1)*dy
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img"><title>American Destiny v2.3: {"США" if us else "колонии"}</title>',
       '<style>text {font-family:DejaVu Sans,sans-serif} .sub{fill:#5d615c;font-size:12px}.node{fill:#222c30;font-size:13px;font-weight:600}.tiny{fill:#59615f;font-size:9px}.col{font-size:12px;font-weight:600}</style>',
       '<rect width="100%" height="100%" fill="#f6f3e9"/>',
       '<text x="22" y="30" fill="#57685b" font-size="12" letter-spacing="2">AMERICAN DESTINY · 2.3</text>',
       '<text x="22" y="62" font-size="24" fill="#1d3c3c" font-weight="700">'+('Дерево миссий США' if us else 'Колониальные миссии')+'</text>',
       '<text class="sub" x="22" y="85">'+(f'{len(items)} узлов · {sum(len(v["requires"]) for v in items.values())} прямых зависимостей · 5 слотов' if us else '10 узлов · слот 5 · отдельно от дерева США')+'</text>',
       '<text class="tiny" x="22" y="103">Офлайн-схема по скрипту. Не снимок интерфейса EU4.</text>']
    for i in range(cols):
        slot=i+1 if us else 5;x=xx(slot)
        a+= [f'<rect x="{x-4}" y="{top-25}" width="{nodew+8}" height="{dy*rows}" fill="{COLORS[slot-1]}" opacity=".035"/>',
             f'<text class="col" x="{x+5}" y="{top-10}" fill="{COLORS[slot-1]}">СЛОТ {slot}</text>']
    for row in range(1,rows+1):
        y=yy(row);a.append(f'<text x="19" y="{y+34}" fill="#7b8179" font-size="12">{row:02}</text>')
    for kid,v in sorted(items.items()):
        x=xx(v['slot']); y=yy(v['row'])
        for idx,key in enumerate(v['requires']):
            u=items[key];ox=xx(u['slot']);oy=yy(u['row']);c=COLORS[u['slot']-1]
            if u['slot']==v['slot'] and v['row']==u['row']+1:
                path=f'M {ox+nodew//2},{oy+nodeh} V {y-1}'
            else:
                right=u['slot']<=v['slot'];outer=ox+(nodew+12 if right else -12)+(idx%3)*3
                join=y-10-((u['slot']*3+idx*4)%17)
                target=x+(64+(idx*30)%100)
                path=f'M {ox+(nodew if right else 0)},{oy+nodeh//2} H {outer} V {join} H {target} V {y-1}'
            a.append(f'<path d="{path}" fill="none" stroke="{c}" stroke-width="1.65" stroke-linejoin="round" opacity=".72"><title>{escape(key)} → {escape(kid)}</title></path>')
    for k,v in sorted(items.items()):
        x=xx(v['slot']);y=yy(v['row']);c=COLORS[v['slot']-1];label=names[k]
        ls=textwrap.wrap(label,width=24);assert len(ls)<=3,(k,label)
        a.extend([f'<g><title>{escape(label)} ({k}); зависимости: {escape(", ".join(v["requires"]) or "нет")}</title>',f'<rect x="{x}" y="{y}" width="{nodew}" height="{nodeh}" rx="7" fill="#fffdf5" stroke="{c}" stroke-width="1.3"/>',f'<rect x="{x+3}" y="{y+9}" width="3" height="{nodeh-18}" rx="1.5" fill="{c}"/>'])
        for j,line in enumerate(ls):a.append(f'<text class="node" x="{x+12}" y="{y+16+j*15}">{escape(line)}</text>')
        if len(ls)<3:a.append(f'<text class="tiny" x="{x+12}" y="{y+nodeh-6}">{k}</text>')
        a.append('</g>')
    a.append(f'<text class="tiny" x="22" y="{height-21}">От верхних рядов к нижним. Линии = прямые зависимости.</text></svg>');return '\n'.join(a)+'\n'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--titles-from',choices=['2.2','2.3'],default='2.3');x=ap.parse_args()
    data=json.loads((x.out/'graph.json').read_text()); names=titles(x.repo,x.titles_from)
    for branch in ['USA','CN']:(x.out/('mission-tree-'+branch+'.svg')).write_text(draw(data,names,branch),encoding='utf8')
if __name__=='__main__':main()
