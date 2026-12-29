"""Private contact sheets, exported from the compiler's measured boxes."""
from deck import *
from proof import Sheet,samples,prepare,data
from layout_test import measure
import zipfile,subprocess
from concurrent.futures import ThreadPoolExecutor
# Choices are illustration fixtures, never values assigned in game.
PRESETS={'home':[0,0,1,0],'companies':[0,0,0,-1],'congress':[0,-1,0,0],
'bank':[0,0,0,2],'notes':[0,0,0,0],'debt_GBR':[0,0,0,0],
'states_0':[1,2,0,-1],'groups_0':[1,0,3,-1],'partner_GBR':[0,0,0,0],
'history':[0,2,3,1],'alternate':[2,0],'repair_va':[2,0,0],'schools_va':[3,4,0,1],
'migration':[0,0,0,0],'union':[1,0,-1,0],'firm_steel':[0,0,0,0]}
def draw(panel,page,lang):
    province=page=='province'
    s=Sheet(480 if province else 500,208 if province else 492)
    if province:
        s.text(240,35,['District 932   /   Provincial controls','Округ 932   /   Провинциальные действия'][lang],'#edcf94',21)
        s.text(240,65,['USA   ·   individual and regional cost','США   ·   оплата за округ и за группу'][lang])
    crisis=page in ('union','recovery','repair_va')
    values={'program':0,'law':0,'alert':1 if crisis else 3}
    rows={}
    for pg,k,kind,x,y,w,h,label,sprite in panel.boxes:
        if (province and (pg!='province' or not k.endswith('_932'))) or (not province and pg not in ('*',page)):continue
        if re.match('^(rift|house)(?:v|num)?[0-4]$',k) and int(k[-1])!=(3 if k.startswith('house') else 4 if crisis else 2):continue
        mode=re.match('(.+)_([0-9]+)$',k)
        if mode and kind=='text_box':
            a=mode[1]
            rows.setdefault(a,[]).append((x,y,w,label))
            continue
        if province:x=128
        if kind=='shield':
            tag=k.split('_')[-1]
            mask='mask_'+tag
            s.parts.append(f'<defs><mask id="{mask}" maskUnits="userSpaceOnUse" x="{x}" y="{y}" width="32" height="32"><image x="{x+6}" y="{y+4}" width="20" height="23" xlink:href="{data("mask")}"/></mask></defs>')
            s.parts.append(f'<image x="{x+6}" y="{y+4}" width="20" height="23" preserveAspectRatio="none" mask="url(#{mask})" xlink:href="{data(tag)}"/>')
            s.image('overlay',x,y)
            continue
        if kind=='icon':
            s.image(sprite,x,y,w,h)
            continue
        text=pair(label)[lang]
        color='#f3e9cd'
        if kind=='button':
            s.image(sprite,x,y,w,h)
            if k.startswith('tab') and int(k[-1])==panel.book[page][0]:color='#ffcd78'
            if (page,k) in [('union','union_r2'),('congress','congress_r0'),('congress','congress_r2'),('congress','congress_r1'),('bank','bank_r3'),('partner_GBR','partner_GBR_r0')]:color='#9e9d91'
        elif k.endswith('_title'):color='#f6d9a0'
        s.text(x+w/2,y+h/2+5,text,color,18 if k==page+'_title' else 17)
    for a,items in rows.items():
        i=values.get(a)
        if i is None:
            r=int(a.split('_r')[-1][0])
            i=PRESETS.get(page,[-1]*4)[r]
        x,y,w,label=items[i]
        v=pair(label)[lang]
        color='#b9ced4' if y>140 else '#f5e5c3'
        if ('Доступно' in v or 'Ready' in v or '2/2' in v):color='#b9d19a'
        if crisis and a=='alert':color='#f8b591'
        s.text(x+w/2,y+16,v,color,16 if y>140 else 17)
    return s
def contact(panel,out):
    s=Sheet(1564,1120)
    s.text(782,44,'AMERICAN DESTINY    /    Федеральный регистр', '#edce92',30)
    s.text(782,75,'G15     ·     Статические макеты     ·     Условные состояния     ·     Текстуры EU4 1.37.5',size=19)
    for i,page in enumerate(['congress','companies','states_0','partner_GBR','repair_va','history']):
        panelart=draw(panel,page,1)
        s.parts.append(f'<g transform="translate({16+516*(i%3)},{98+504*(i//3)})">'+''.join(panelart.parts[1:])+'</g>')
    s.save(out,'G15_Native_Overview')
def gallery(out):
    out=Path(out).resolve()
    panel=Panel(set(prior.COMBINED)|{'province'})
    assert not measure(panel)
    samples(out);contact(panel,out)
    records=[]
    work=[]
    for lang in (1,0):
        for p in [*panel.book,'province']:
            stem=['EN','RU'][lang]+'-'+p
            records.append([stem+'.png',p,'static mockup','EU4 PNG + substitute font','NOT TESTED'])
            work.append((p,lang,stem))
    def export(args):
        p,lang,stem=args
        draw(panel,p,lang).save(out,stem)
    with ThreadPoolExecutor(3) as pool:list(pool.map(export,work))
    for stem in ('00-components','G15_Native_Overview'):
        records.append([stem+'.png',stem,'static sheet','EU4 PNG','NOT TESTED'])
    for row in records:
        p=out/row[0]
        assert p.read_bytes().startswith(b'\x89PNG')
        row.append(sha(p))
    csvout('UI_PREVIEW_MANIFEST','filename page type art engine sha256',records)
    print(len(records),'proofs')
if __name__=='__main__':
    prepare(sys.argv[1])
    gallery(sys.argv[2])
