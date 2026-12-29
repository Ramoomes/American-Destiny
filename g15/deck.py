"""Single source for scripted gui, bindings and the private layout proofs."""
if __name__=="__main__":
    import sys
    sys.modules["deck"]=sys.modules[__name__]
from style import *
import sys,shutil
from dataclasses import dataclass
sys.path.insert(0,str(ROOT/'g14'))
import build as prior
from controls import attach
from agenda import ENTRY,YES,flag,no,guard,loc,allof,event,join,f,has
from g10.panel import HOUSE,RIFT,exact,FED,REP,MARS,PORT,DONE,CRISIS,CONV,mod
from static import parse
TX={r['handler'].split('_do_')[1]:r for r in csv.DictReader((ROOT/'docs/g14/TRANSACTIONS.csv').open(encoding='utf8'))}
GATE=ENTRY+' FROM = { tag = USA ai = no }'
PAGE='check_variable = { which = ad_15_view value = %d }'
@dataclass
class Row:
    title:str
    button:str
    target:object
    tip:str
    status:tuple=()
    cost:str='0'
    menu:int=4000
def link(title,desc,dest,button='Open|Открыть',states=()):
    return Row(title,button,dest,desc,states)
def act(k,title,tip,menu=6000,states=(),button='Enact|Принять',price=None):
    r=TX[k]
    cost=price if price!=None else r['debits']
    if str(cost)!='0':button='|'.join(t+' · '+str(cost) for t in button.split('|'))
    return Row(title,button,'!'+k,tip,states,str(cost),menu)
def pages(layers):
    book={}
    def add(tab,id,title,*rows):
        assert id not in book and 0<len(rows)<=4
        book[id]=(tab,title,rows)
    add(0,'home','Federal business|Федеральные дела',
        link('Congress|Конгресс','Bills and appropriations|Законы и ассигнования','congress'),
        link('The presidency|Президент и суд','Nominations and appeals|Назначения и апелляции','bench'),
        link('The Union|Состояние Союза','Convention and compromise|Конвент и компромисс','union',states=((DONE,'Settled|Урегулировано'),(CRISIS,'Political crisis|Политический кризис'),(CONV,'Convention called|Созван конвент'))),
        link('Committees|Комиссии','All petitions and conditions|Все дела и условия',6000))
    add(0,'congress','Congress|Конгресс',
        act('federal','Federal marshals|Федеральные маршалы','Annual law · needs federal laws|Годовой акт · нужны законы',4000,((MARS,'In force|В силе'),)),
        act('commercial','Harbour duties|Портовые сборы','One annual act at a time|Один годовой акт',4000,((PORT,'In force|В силе'),)),
        act('compact','Road compact|Дорожный пакт','Federal legislation|Федеральные законы',4000,((flag('ad_21_compact_done'),'Passed|Принят'),)),
        link('Party platform|Программа','Choose a course|Выбор курса','platform'))
    add(0,'platform','Political programme|Политическая программа',
        act('federalist','Federalists|Федералисты','Exclusive programme|Взаимоисключающий курс',4000,((FED,'Adopted|Принята'),)),
        act('republican','Republicans|Республиканцы','Exclusive programme|Взаимоисключающий курс',4000,((REP,'Adopted|Принята'),)),
        link('Congressional caucus|Фракции Конгресса','Choose a proposal in session|Выбор на заседании',4000))
    add(0,'bench','Executive and judiciary|Президент и суд',
        act('bench','Appoint judges|Назначение судей','Republic, peace and constitution|Республика, мир и конституция',6100,((f('confirmed'),'Confirmed|Утверждены'),)),
        act('review','Circuit review|Проверка актов штатов','Judges and bill of rights|Судьи и билль о правах',6100,((has('m_appeal'),'Appeals · 5 years|Апелляции · 5 лет'),)),
        link('Public office|Госслужба','Civil rights and worship|Права и свобода веры',6100))
    add(0,'union','Union crisis|Кризис Союза',
        act('mediation','Federal mediation|Посредничество','Compromise before the split|Компромисс до раскола',4000),
        act('union_convention','Convention|Конвент','Risk of secession at high strain|При расколе возможна сецессия',4000,((CONV,'Convened|Созван'),)),
        act('union_settlement','Settlement|Соглашение','Seek a peaceful settlement|Искать мирное решение',4000,((DONE,'Resolved|Урегулировано'),)),
        link('Record of proceedings|Протоколы','Return to legislative business|Рассмотреть законопроекты',4000))
    from money15 import economy
    economy(add,layers)
    from lands15 import lands
    lands(add,layers)
    from civil15 import civil
    civil(add,layers)
    from district15 import awards
    awards(add,layers)
    book['home'][2][3].target='history'
    book['home'][2][3].title='Distinctions|Достижения'
    book['home'][2][3].tip='History and alternatives|История и альтернативы'
    # EXTENSIONS
    return book
def choices(items):
    previous=[]
    for test,label in items:
        yield allof(test,*previous),label
        previous.append(no('AND = { '+test+' }'))
def pair(label):
    parts=tuple(label.split('|'))
    assert len(parts)==2 and all(parts),label
    return parts
class Panel:
    def __init__(self,layers):
        self.book=pages(layers)
        self.labels={};self.rules={};self.effects={};self.matrix=[];self.boxes=[]
        self.gui=[];self.province=[];self.host='countrygovernmentview'
        self.build()
        if 'province' in layers:
            from district15 import provincial
            provincial(self,layers)
    def put(self,k,kind,x,y,w,h,test,label='',sprite='',gate='',action='',tip='',cost='0',fallback=4000):
        key='ad_15_'+k
        assert key not in self.rules,key
        assert 0<=x and 0<=y and x+w<=480 and y+h<=512,key
        self.boxes.append((self.page,k,kind,x,y,w,h,label,sprite))
        name=f'name = "{key}" scripted = yes position = {{ x = {x} y = {y} }}'
        rule=f'custom_{kind} = {{ name = {key} potential = {{ {test} }}'
        if label:self.labels[key]=pair(label)
        if kind=='button':
            self.labels[key+'_tip']=pair(tip)
            rule+=f' trigger = {{ {gate} }} tooltip = {key}_tip effect = {{ '+guard(allof(test,gate),action)+' }'
            obj=f'guiButtonType = {{ {name} quadTextureSprite = "{sprite}" buttonText = "{key}" buttonFont = "vic_18" }}'
            self.matrix.append([key,self.host,self.page,x,y,test,gate,action,cost,tip,label,fallback])
        elif kind=='icon':obj=f'iconType = {{ {name} spriteType = "{sprite}" }}'
        else:obj=f'instantTextBoxType = {{ {name} font = "vic_18" text = "{key}" maxWidth = {w} maxHeight = {h} format = centre }}'
        self.rules[key]=rule+' }'
        (self.gui if self.host=='countrygovernmentview' else self.province).append(obj)
    def line(self,k,x,y,w,items):
        for i,(test,label) in enumerate(choices(items)):self.put(k+'_'+str(i),'text_box',x,y,w,21,test,label)
    def button(self,k,x,y,label,vis,target,tip,price='0',fallback=4000,tab=False):
        gate=YES
        if isinstance(target,int):action=event(target);fallback=target
        elif target.startswith('!'):
            r=TX[target[1:]]
            gate=r['guard']+' = yes';action=r['handler']+' = yes'
        else:
            dest=list(self.book).index(target)
            effect='ad_15_go_'+target
            self.effects[effect]=guard(ENTRY,'set_variable = { which = ad_15_view value = '+str(dest)+' }')
            action=effect+' = yes'
        self.put(k,'button',x,y,87 if tab else 144,32,vis,label,TAB if tab else 'GFX_ad_15_link',gate,action,tip,price,fallback)
    def build(self):
        self.page='*'
        self.rules['ad_15_panel']='custom_window = { name = ad_15_panel potential = { '+GATE+' } }'
        self.gui.append('windowType = { name = "ad_15_panel" scripted = yes position = { x = %d y = %d } size = { x = 480 y = 512 }'%ORIGIN)
        self.put('board','icon',0,0,480,512,YES,sprite='GFX_ad_15_board')
        for k,x,e,en,ru in [('house',20,HOUSE,'Federal power','Влияние центра'),('rift',244,RIFT,'Union strain','Раскол Союза')]:
            for i in range(5):
                self.put(k+str(i),'icon',x,69,216,12,exact(e,i),sprite='GFX_ad_15_'+k+str(i))
                self.put(k+'v'+str(i),'text_box',x,46,216,21,exact(e,i),f'{en}  {i}/4|{ru}  {i}/4')
        self.line('program',20,85,216,[(FED,'Federalists|Федералисты'),(REP,'Republicans|Республиканцы'),(YES,'No programme|Нет программы')])
        self.line('law',244,85,216,[(MARS,'Federal marshals|Маршалы'),(PORT,'Duties|Пошлины'),(YES,'No annual law|Нет годового акта')])
        self.line('alert',34,115,412,[(DONE,'Union settlement|Кризис урегулирован'),(CRISIS,'Union in crisis|Кризис Союза'),(RIFT%3,'Risk of secession|Угроза отделения'),(YES,'Federal register|Федеральный регистр')])
        for i,label in enumerate(TABS):
            dest=next((k for k,(tab,*_) in self.book.items() if tab==i),6000)
            self.button('tab'+str(i),14+91*i,146,label,GATE,dest,label,tab=True)
        for n,(p,(tab,title,rows)) in enumerate(self.book.items()):
            self.page=p
            show=exact(PAGE,n) if n else no(PAGE%1)
            vis=allof(GATE,show)
            self.rules['ad_15_page_'+p]='custom_window = { name = ad_15_page_'+p+' potential = { '+show+' } }'
            self.gui.append('windowType = { name = "ad_15_page_'+p+'" scripted = yes position = { x = 0 y = 0 } size = { x = 480 y = 512 }')
            self.put(p+'_title','text_box',84,12,312,21,YES,title)
            for i,r in enumerate(rows):
                k=p+'_r'+str(i);y=ROWS[i]
                badge=p in ('history','alternate')
                if badge:
                    self.put(k+'_frame','icon',22,y+10,31,31,YES,sprite=FRAME)
                    self.put(k+'_badge','icon',24,y+12,27,27,YES,sprite=STAR)
                x=54 if badge else 20
                self.put(k+'_title','text_box',x,y+4,310-x,21,YES,r.title)
                modes=list(r.status)
                if str(r.target).startswith('!'):
                    gate=TX[r.target[1:]]['guard']+' = yes'
                    modes.append((gate,'Ready|Доступно'))
                    if r.cost.isdecimal() and int(r.cost)>0:modes.append((no('treasury = '+r.cost),'Insufficient treasury|Мало денег'))
                self.line(k+'_desc',x,y+28,310-x,modes+[(YES,r.tip)])
                self.button(k,316,y+11,r.button,vis,r.target,r.tip,r.cost,r.menu)
            group=[k for k,(t,*_) in self.book.items() if tab==t]
            idx=group.index(p)
            self.put(p+'_count','text_box',30,432,420,21,YES,'|'.join(t+f'    ·    {idx+1} / {len(group)}' for t in pair(TABS[tab])))
            for j,(label,target) in enumerate([('Previous|Назад',group[idx-1]),('Agenda|Повестка',rows[0].menu),('Next|Далее',group[(idx+1)%len(group)])]):
                self.button(p+'_nav'+str(j),20+148*j,459,label,vis,target,label)
            self.gui.append('}')
        self.gui.append('}')
    def write(self,root,game,lang,fixture=False):
        if not fixture:native(game)
        for part,name,host in [(self.gui,'countrygovernmentview.gui',b'countrygovernmentview'),(self.province,'provinceview.gui',b'province_window')]:
            if not part:continue
            raw=(game/'interface'/name).read_bytes()
            path=root/'interface'/name
            if path.exists() or b'ad_15_' in raw.lower():raise ValueError('occupied '+name)
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(attach(raw,host,'\n'.join(part)))
        dest=root/'gfx/interface/ad_15';dest.mkdir(parents=True)
        gfx=[]
        for k in ASSETS:
            shutil.copyfile(art(k),dest/(k+'.dds'))
            gfx.append(f'spriteType = {{ name = "GFX_ad_15_{k}" texturefile = "gfx/interface/ad_15/{k}.dds" }}')
        (root/'interface/ad_15.gfx').write_text('spriteTypes = {\n'+'\n'.join(gfx)+'\n}',encoding='ascii')
        path=root/'common/custom_gui/ad_15.txt';path.parent.mkdir(exist_ok=True)
        path.write_text('\n'.join(self.rules.values())+'\n',encoding='ascii')
        (root/'common/scripted_effects/ad_15.txt').write_text(''.join(k+' = { '+v+' }\n' for k,v in self.effects.items()),encoding='ascii')
        (root/'localisation/ad_15_l_english.yml').write_bytes(loc(self.labels,lang))
if __name__=='__main__':
    panel=Panel(set(prior.COMBINED)|{'province'})
    for part in [panel.gui,panel.province,list(panel.rules.values())]:parse('\n'.join(part))
    for lang in ('RU','EN'):assert loc(panel.labels,lang)
    print(len(panel.book),len(panel.matrix),len(panel.rules),len(panel.labels))
