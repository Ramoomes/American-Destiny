"""Opt-in host patches. No assets or vanilla host bytes leave the staging directory."""
import re
from install import blocks,direct
from agenda import *
from territory import REG
from g10.panel import exact
SPRITE='GFX_button_150_24'

def attach(data,host,fragment):
    if b'ad_14_' in data.lower() or b'\0' in data or b'ad_g10_' in data:raise ValueError('binary or occupied host')
    clean,items=blocks(data)
    if b'"' in clean:raise ValueError('broken quotes')
    matches=[]
    for i,(kind,start,end,parent) in enumerate(items):
        if kind not in (b'windowType',b'containerWindowType') or parent is None:continue
        if items[parent][0]!=b'guiTypes' or items[parent][3] is not None:continue
        names=list(re.finditer(rb'\bname\s*=',direct(clean,items,i)))
        for m in names:
            if re.match(rb'\s*(?:"'+host+rb'"|'+host+rb'(?=[\s}]))',data[start+1+m.end():]):
                if len(names)!=1:raise ValueError('ambiguous name')
                matches.append(end)
    if len(matches)!=1:raise ValueError('expected one verified top-level '+host.decode())
    j=matches[0]
    return data[:j]+b'\n'+fragment.encode('ascii')+b'\n'+data[j:]

def apply(a,game):
    gfx=game/'interface/core.gfx'
    clean=re.sub(rb'#[^\n]*',b'',gfx.read_bytes())
    if len(re.findall(rb'\bname\s*=\s*"?GFX_button_150_24"?(?=\s|})',clean))!=1:
        raise ValueError('ambiguous or missing base button')
    rules=[]
    def button(k,x,y,label,visible,test,effect,tip):
        name='ad_14_ui_'+k
        t=a.label('ui_'+k+'_label',label)
        helpkey=a.label('ui_'+k+'_tip',tip)
        rules.append(f'custom_button = {{ name = {name} potential = {{ {visible} }} trigger = {{ {test} }} tooltip = {helpkey} effect = {{ '+guard(allof(visible,test),effect)+' } }')
        return f'guiButtonType = {{ name = "{name}" scripted = yes position = {{ x = {x} y = {y} }} quadTextureSprite = "{SPRITE}" buttonText = "{t}" buttonFont = "vic_18" }}'
    def line(k,y,label,test):
        name='ad_14_ui_'+k
        text=a.label('ui_'+k+'_label',label)
        rules.append(f'custom_text_box = {{ name = {name} potential = {{ {test} }} }}')
        return f'instantTextBoxType = {{ name = "{name}" scripted = yes position = {{ x = 0 y = {y} }} font = "vic_18" text = "{text}" maxWidth = 320 maxHeight = 23 format = centre }}'
    def host(path,name,fragment):
        out=a.root/'interface'/path
        data=(game/'interface'/path).read_bytes()
        if out.exists():raise ValueError('host conflict')
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(attach(data,name,fragment))
    if 'gui' in a.layers:
        entry=allof(ENTRY,'FROM = { tag = USA ai = no }')
        rules.append('custom_window = { name = ad_14_panel potential = { '+entry+' } }')
        layout=['windowType = { name = "ad_14_panel" scripted = yes position = { x = 535 y = 72 } size = { x = 320 y = 150 }']
        for i in range(5):
            layout.append(line('house'+str(i),0,f'Federal power {i}/4|Влияние центра {i}/4',exact(HOUSE,i)))
            layout.append(line('rift'+str(i),23,f'Union strain {i}/4|Раскол Союза {i}/4',exact(RIFT,i)))
        for i,(key,n,name) in enumerate([('business',6000,'Agenda|Повестка'),('states',4500,'States|Штаты'),('charters',4030,'Charters|Хартии')]):
            layout.append(button(key,(i%2)*158,48+(i//2)*28,name,entry,YES,event(n),'Open without payment|Открыть бесплатно'))
        layout.append(button('bond',158,76,'Bonds (80)|Облигации (80)',entry,'ad_24_can_bond = yes','ad_24_do_bond = yes','Federal laws, public credit, sufficient influence and 80 ducats. Once.|Нужны законы, кредит, влияние и 80 дукатов. Однократно.'))
        for i,(test,text) in enumerate([
            ('ad_24_can_bond = yes','Ready to issue|Выпуск доступен'),
            (flag('ad_21_bond_done'),'Already issued|Уже выпущены'),
            (no('treasury = 80'),'Need 80 ducats|Нужно 80 дукатов'),
            (no(flag('ad_public_credit_rewarded')),'Public credit required|Нужен госкредит'),
            (no(flag('ad_federal_laws_rewarded')),'Federal laws required|Нужны законы'),
            (YES,'Check federal power|Проверьте влияние центра')]):
            if not i:prior=[]
            layout.append(line('reason'+str(i),104,text,allof(*prior,test)))
            prior.append(no(test))
        host('countrygovernmentview.gui',b'countrygovernmentview','\n'.join(layout+['}']))
    if 'province' in a.layers:
        layout=[]
        for s,ids in REG.items():
            for p in ids:
                key='school_'+str(p)
                if 'ad_14_can_'+key not in a.triggers:continue
                visible=f'province_id = {p} owned_by = USA controlled_by = USA FROM = {{ {ENTRY} }} owner = {{ {ENTRY} has_country_flag = ad_g11_roll_{p} }}'
                test='owner = { ad_14_can_'+key+' = yes }'
                layout.append(button(key,15,95,'School (35)|Школа (35)',visible,test,'owner = { ad_14_do_'+key+' = yes }',
                    f'District {p}. Peace, core city, district administration, 35 ducats. Once before withdrawal.|Округ {p}. Мир, национальный город, администрация, 35 дукатов. Один раз до вывода войск.'))
        host('provinceview.gui',b'province_window','\n'.join(layout))
    path=a.root/'common/custom_gui/ad_14.txt'
    path.parent.mkdir(exist_ok=True)
    path.write_text('\n'.join(rules)+'\n',encoding='ascii')
