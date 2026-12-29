"""Small compiler for bilingual event pages. All player actions are country effects."""
from collections import defaultdict
from common12 import flag,no,event,guard,ENTRY,loc,block
from panel import HOUSE,RIFT
from pathlib import Path

YES='always = yes'
PEACE='is_at_war = no'
def f(k):return flag('ad_14_'+k)
def setf(k):return 'set_country_flag = ad_14_'+k
def clear(k):return 'clr_country_flag = ad_14_'+k
def has(k):return 'has_country_modifier = ad_14_'+k
def drop(k):return 'remove_country_modifier = ad_14_'+k
def pair(text):return tuple(text.split('|'))
def title(text,cost):
    return '|'.join(t+(f' ({cost})' if cost else '') for t in pair(text))
def allof(*values):return ' '.join(v for v in values if v)
def join(*values):return 'OR = { '+' '.join('AND = { '+v+' }' for v in values)+' }'
def delay(n,days):return f'country_event = {{ id = american_destiny.{n} days = {days} }}'
def replace(path,old,new,count=1):
    raw=path.read_text(encoding='utf8')
    if raw.count(old)!=count:raise ValueError((path,old,raw.count(old)))
    path.write_text(raw.replace(old,new),encoding='utf8')

class Agenda:
    def __init__(self,root,layers):
        self.root,self.layers=root,layers
        self.labels,self.mods,self.events,self.effects,self.triggers={},{},{},{},{}
        self.pages=defaultdict(list)
        self.tick=[]
        self.label('close','Return to the map|Вернуться к карте')
        self.label('home','Federal business|Федеральные дела')
        self.label('back','Back|Назад')
        self.label('next','Next|Далее')
    def label(self,key,text):
        k='ad_14_'+str(key)
        val=pair(text)
        assert len(val)==2 and self.labels.get(k,val)==val,(key,text)
        self.labels[k]=val
        return k
    def mod(self,k,text,stats,days,local=False):
        name=self.label('m_'+k,text)
        self.mods[name]=stats
        target='province' if local else 'country'
        return f'add_{target}_modifier = {{ name = {name} duration = {days} }}'
    def option(self,name,cond,act,weight=None):
        ai='' if weight is None else f'ai_chance = {{ factor = {weight} }}'
        return f'option = {{ name = {name} trigger = {{ {cond} }} {act} {ai} }}'
    def story(self,n,text,desc,gate,choices):
        options=[]
        for i,row in enumerate(choices):
            prompt,test,effect,*weight=row
            k=self.label(f'e{n}_{i}',prompt)
            options.append(self.option(k,test,guard(gate+' '+test,effect) if effect else '',*weight))
        assert any(row[1]==YES for row in choices)
        self.render(n,text,desc,gate,options)
    def render(self,n,text,desc,gate,options):
        assert n not in self.events,n
        t=self.label(f'e{n}_t',text)
        d=self.label(f'e{n}_d',desc)
        self.events[n]=f'''country_event = {{
 id = american_destiny.{n} title = {t} desc = {d}
 picture = ad_21_event_2100_eventPicture is_triggered_only = yes
 trigger = {{ {gate} }}
 '''+'\n '.join(options)+'\n}'
    def action(self,page,k,text,gate,effect,cost=0,once=True):
        test=allof(ENTRY,gate,no(f(k)) if once else '',f'treasury = {cost}' if cost else '')
        act=allof(setf(k) if once else '',f'add_treasury = -{cost}' if cost else '',effect)
        check='ad_14_can_'+k
        do='ad_14_do_'+k
        assert check not in self.triggers
        self.triggers[check]=test
        self.effects[do]=guard(check+' = yes',act)
        self.pages[page].append(self.option(self.label(k,title(text,cost)),check+' = yes',do+' = yes'))
    def menus(self):
        home=[]
        for page,options in self.pages.items():
            ix=SECTIONS.index(pair(page)[0])
            start=6100+ix*20
            name=self.label('section_'+str(ix),page)
            home.append(self.option(name,YES,event(start)))
            for index in range(0,len(options),6):
                n=start+index//6
                assert n<start+20
                rows=[]
                for offset,opt in enumerate(options[index:index+6]):
                    rows.append(opt)
                    action=next((key for key in self.effects if key.startswith('ad_14_do_') and ' '+key+' = yes' in opt),None)
                    if action:
                        rows.append(diagnostic(self,action,7000+ix*100+index+offset,n))
                if index:rows.append(self.option('ad_14_back',YES,event(n-1)))
                if index+6<len(options):rows.append(self.option('ad_14_next',YES,event(n+1)))
                rows.extend([self.option('ad_14_home',YES,event(6000)),self.option('ad_14_close',YES,'')])
                self.render(n,page,'Prices in ducats. A question mark explains a blocked action without spending.|Цены в дукатах. Знак вопроса открывает причину отказа без списания.',ENTRY,rows)
        for i in range(0,len(home),6):
            n=6000+i//6
            opts=home[i:i+6]
            if i:opts.append(self.option('ad_14_back',YES,event(n-1)))
            if i+6<len(home):opts.append(self.option('ad_14_next',YES,event(n+1)))
            opts.extend([self.option(self.label('congress','Congress|Конгресс'),YES,event(4000)),self.option('ad_14_close',YES,'')])
            self.render(n,'Federal business|Федеральные дела','Choose a committee. Closing this agenda costs nothing.|Выберите комиссию. Закрыть повестку можно бесплатно.',ENTRY,opts)
        raw=self.root/'events/ad_24.txt'
        at='option = { name = ad_24_4000_o0'
        replace(raw,at,self.option('ad_14_home',YES,event(6000))+'\n    '+at)
    def write(self,lang):
        self.menus()
        if 'ad_14_honours' in self.effects:
            self.events[6000]=self.events[6000].replace('\n option =','\n immediate = { ad_14_honours = yes }\n option =',1)
        if self.tick:
            self.effects['ad_14_session']=guard('tag = USA '+flag('ad_g2_federal_act_done'),' '.join(self.tick))
            p=self.root/'events/ad_21.txt'
            s=p.read_text()
            for n in (2100,2101,2102):
                i=s.index(f'id = american_destiny.{n}\n')
                j=i+block(s[i:s.index('\n}',i)],'immediate')[1]
                s=s[:j]+' ad_14_session = yes '+s[j:]
            p.write_text(s,encoding='ascii')
        for kind,items in [('scripted_triggers',self.triggers),('scripted_effects',self.effects),('event_modifiers',self.mods)]:
            if items:
                (self.root/'common'/kind/'ad_14.txt').write_text(''.join(k+' = { '+v+' }\n' for k,v in items.items()),encoding='ascii')
        (self.root/'events/ad_14.txt').write_text('namespace = american_destiny\n'+'\n'.join(self.events.values())+'\n',encoding='ascii')
        (self.root/'localisation/ad_14_l_english.yml').write_bytes(loc(self.labels,lang))

def compose(root,game,lang,layers):
    a=Agenda(root,layers)
    if 'civic' in layers:
        import republic
        republic.apply(a)
    if 'foreign' in layers:
        import overseas
        overseas.apply(a)
    if layers&{'gui','province'}:
        import controls
        controls.apply(a,game)
    a.write(lang)

# Fixed even when an entire opt-in section is absent.
SECTIONS=['Constitution and rights','Bank and recovery','Frontier and land','Colleges and defence',
          'Industrial contracts','District services','Communities','Distinctions','Partner agreements',
          'Ports and envoys','Export notes']
def diagnostic(a,action,index,back):
    """Read-only explanation, generated from the ordered executable guard."""
    from static import parse
    def flatten(node):
        return node.key+" = "+("{ "+" ".join(map(flatten,node.children()))+" }" if node.group else node.value)
    k=action.removeprefix('ad_14_do_')
    check='ad_14_can_'+k
    messages={
        'treasury':'Insufficient treasury|Недостаточно денег',
        'is_at_war':'Peace required|Требуется мир',
        'is_subject':'Independence required|Нужна независимость',
        'government':'Republic required|Нужна республика',
        'stability':'Raise stability to one|Нужна стабильность 1',
        'any_owned_province':'No eligible city, supplier or centre|Нет подходящего города, поставщика или центра',
        'has_country_flag':'Complete the prerequisite first|Выполните предыдущее условие',
        'has_country_modifier':'Required programme inactive|Нужная программа не действует',
        'exists':'Counterparty does not exist|Страна отсутствует',
        'owns':'District not owned|Округ утрачен',
        'controls':'District not controlled|Нет контроля над округом',
        'ad_13_can_export_credit':'Check credit history, allies and 600 reserve|Проверьте кредит, союз и резерв 600',
        'is_bankrupt':'Bankruptcy|Банкротство',
        'has_spy_network_in':'Need a network of 40|Нужна сеть 40',
        'NOT':'Already used or incompatible state|Уже использовано или действует ограничение',
        'check_variable':'Insufficient federal power|Мало влияния центра',
        'OR':'No qualifying alternative|Не выполнено ни одно из условий'}
    prev=[]
    rows=[]
    for i,node in enumerate(parse(a.triggers[check]).children()):
        clause=flatten(node)
        reason=messages.get(node.key,'Check territory or diplomatic conditions|Проверьте территорию или отношения')
        if clause==no(f(k)):reason='Already completed|Уже выполнено'
        if node.key not in ('tag','ai'):
            rows.append(a.option(a.label(f'why_{index}_{i}',reason),allof(*prev,no(clause)),event(back)))
        prev.append(clause)
    rows.append(a.option('ad_14_back',YES,event(back)))
    label=a.labels['ad_14_'+k]
    a.render(index,'|'.join(label),'First unmet requirement. Return to refresh availability.|Первое невыполненное условие. Вернитесь для обновления.',ENTRY,rows)
    blocked=a.label('blocked_'+k,'|'.join('? '+v for v in label))
    return a.option(blocked,no(check+' = yes'),event(index))
