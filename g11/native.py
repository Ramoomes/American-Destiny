"""Local-only alternatives. Exactly one variant in a fresh Experimental copy."""
import re
from panel import loc,HOUSE,RIFT,FED,REP,LAWS,flag,no,exact
from package import LOC
from install import blocks,direct,REFORM_STATS
from options import stats as values

def write(root,name,data):
    path=root/name
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(data.encode('ascii') if isinstance(data,str) else data)

def files(game,kind):
    for path in sorted((game/'common'/kind).glob('*.txt')):
        raw=path.read_bytes()
        if b'ad_g11_' in raw or b'ad_g10_' in raw or b'ad_v2_treasury_reform' in raw:raise ValueError('already patched')
        clean,items=blocks(raw)
        yield path,raw,clean,items

def one(seq,what):
    seq=list(seq)
    if len(seq)!=1:raise ValueError(f'expected one {what}, found {len(seq)}')
    return seq[0]

def children(items,i,key=None):
    return [j for j,(k,_,_,parent) in enumerate(items) if parent==i and (key is None or k==key)]

def mods(items):
    return ' '.join(f'{key} = {value}' for key,value in items.items())

# Numeric inputs are native EU4 units. All positive additions remain proposals.
COMMON=[
 ('start',None,'Federal traditions','Федеральные традиции','',''),
 ('compact_rights',None,'The Bill of Rights','Билль о правах',
  'The amendments of 1791 limit federal power and protect petitions and worship. Their promises still exclude many inhabitants.',
  'Поправки 1791 года ограничили власть центра и защитили право на петиции и свободу веры. Многие жители по-прежнему лишены этих гарантий.'),
 ('valley',None,'The Valley Forge drill','Учения в Вэлли-Фордж',
  'In 1778 von Steuben trained a model company. Officers carried its drills back to their regiments.',
  'В 1778 году фон Штойбен обучил образцовую роту. Офицеры перенесли этот опыт в свои полки.'),
 ('ordinance',None,'Northwest Ordinance','Северо-Западный ордонанс',
  'Congress laid down a path to statehood in 1787. Surveys and settlement also intensified conflict over Native lands.',
  'В 1787 году Конгресс определил порядок вступления территорий в Союз. Межевание и переселение обострили конфликты за земли коренных народов.'),
 ('naturalisation',None,'Petitions for citizenship','Прошения о гражданстве',
  'Local courts hear petitions from immigrants. The racial restrictions of the 1790 law leave many residents outside the system.',
  'Местные суды принимают заявления переселенцев. Расовые ограничения закона 1790 года оставляют многих жителей за пределами этой системы.'),
 ('paterson',None,'The falls of the Passaic','Водопады Пассеика',
  'In Paterson, a manufacturing society channels the river to power mills. Subscribers bear the cost of canals and machinery.',
  'В Патерсоне промышленное общество направляет речную воду к фабрикам. Вкладчики оплачивают каналы и машины.'),
 ('post',None,'Post roads','Почтовые тракты',
  'The postal law of 1792 connects county seats. Courts, printers and customs officers can exchange papers on a schedule.',
  'Почтовый закон 1792 года связал центры округов. Суды, типографии и таможни получили регулярную доставку бумаг.'),
 ('bench',None,'Circuit courts','Выездные суды',
  'Under the Judiciary Act of 1789, judges ride circuit to hear federal cases far from the capital.',
  'Закон 1789 года направил судей в округа. Теперь федеральные дела разбирают и вдали от столицы.'),
 ('bonus',None,'Peaceful transfer of office','Мирная передача власти','','')]
PORTS={1:('customs',None,'Customs districts','Таможенные округа',
          'Collectors at the ports keep a common tariff ledger under the law of 1789.',
          'По закону 1789 года портовые сборщики ведут книги по единому тарифу.'),
       4:('refuge',None,'Passage inland','Путь в глубь страны',
          'Boatmen carry families and their tools down the Ohio. New arrivals depend on river landings.',
          'Лодочники везут семьи и их инструменты вниз по Огайо. От речных пристаней зависит снабжение поселений.'),
       5:('yards',None,'Private yards','Частные верфи',
          'The naval contracts of the 1790s put shipwrights, rope makers and sawmills to work in several ports.',
          'Морские заказы 1790-х годов дали работу корабелам, канатным дворам и лесопилкам в нескольких портах.'),
       7:('canals',None,'Canal subscriptions','Подписка на каналы',
          'Shares spread the cost of locks among merchants with an interest in cheaper freight.',
          'Купцы вкладывают деньги в шлюзы, рассчитывая снизить цену перевозки грузов.')}
def ideas(variant):
    if variant not in ('ports','civic'):raise ValueError(variant)
    result=[]
    for i,base in enumerate(COMMON):
        k,_,*text=PORTS.get(i,base) if variant=='ports' else base
        result.append((k,values(variant+'.start' if not i else k),*text))
    return result

def idea_body(variant):
    labels={}
    result=['    trigger = { tag = USA }','    free = yes']
    for key,stats,en,ru,desc,detail in ideas(variant):
        if desc:
            key='ad_g10_'+key
            labels[key]=en,ru
            labels[key+'_desc']=desc,detail
        result.append('    '+key+' = { '+mods(stats)+' }')
    return ('\n'+'\n'.join(result)+'\n').encode(),labels

def replace_ideas(game,root,variant):
    hits=[]
    for p,raw,clean,items in files(game,'ideas'):
        for i in children(items,None,b'USA_ideas'):
            _,a,b,_=items[i]
            j=one(children(items,i,b'trigger'),'USA trigger')
            _,s,e,_=items[j]
            names=[items[t][0] for t in children(items,i)]
            if not (re.fullmatch(rb'\s*tag\s*=\s*USA\s*',clean[s+1:e]) and
                    re.search(rb'\bfree\s*=\s*yes\b',direct(clean,items,i)) and
                    len(names)==10 and len(set(names))==10 and {b'start',b'bonus'}<=set(names)):
                raise ValueError('review nonstandard USA idea group')
            hits.append((p,raw,a,b))
    p,raw,a,b=one(hits,'USA_ideas')
    body,labels=idea_body(variant)
    write(root,p.relative_to(game),raw[:a+1]+body+raw[b:])
    return labels

def institution_data():
    # Preserve keys and admission rules. Party endorsement is an alternative
    # to a favourable majority only at parity, never a second payout.
    debate=flag('ad_ext_federalist_debate_rewarded')
    parity=exact(HOUSE,2)
    result=[]
    for k,party,stats in REFORM_STATS:
        if k=='joint':
            gate=LAWS+' '+parity
            text=('Equal power and federal laws permit joint review of appropriations.',
                  'При равновесии и федеральных законах расходы проверяет совместная комиссия.')
        else:
            center=k=='treasury'
            majority=HOUSE%3 if center else no(HOUSE%2)
            endorsement=FED if center else REP
            gate=debate+' OR = { '+majority+' AND = { '+parity+' '+endorsement+' } }'
            text=(('After the debate, a federal majority or Federalists at parity can centralise collection.',
                   'После дебатов сборы можно передать центру при его перевесе или при равновесии с программой федералистов.') if center else
                  ('After the debate, a state majority or Republicans at parity can delegate collection to county assemblies.',
                   'После дебатов сборы можно передать округам при перевесе штатов или при равновесии с программой республиканцев.'))
        result.append((2,'ad_v2_'+k+'_reform',gate,stats,None,text))
    result.extend([(3,'ad_g10_circuit',LAWS+' '+no(RIFT%3),'',
                    ('Circuit review','Окружной надзор'),('Circuit judges hear appeals against officials in newly admitted districts. Requires strain below 3.',
                     'В новых округах судьи разбирают жалобы на чиновников. Нужен раскол ниже 3.')),
                   (3,'ad_g10_appointments',LAWS+' '+flag('ad_public_credit_rewarded'),
                    '',
                    ('Executive appointments','Назначения президента'),('The executive appoints salaried officers. Envoys coordinate the territories. Requires public credit.',
                     'Президент назначает служащих. Посланники координируют управление территориями. Нужен государственный кредит.'))])
    result.extend([
        (2,'ad_g11_customhouse',LAWS,'',('Customs union','Таможенный союз'),
         ('A common tariff gives the port collectors a single ledger.','Единый тариф связывает таможни портов общей отчётностью.')),
        (2,'ad_g11_foundries',flag('ad_patent_system_rewarded'),'',('Federal contracts','Федеральные заказы'),
         ('Armouries order interchangeable parts from small workshops.','Арсеналы заказывают взаимозаменяемые детали у небольших мастерских.')),
        (2,'ad_g11_defence',LAWS,'',('State militia rolls','Списки ополчения'),
         ('County rolls supply officers and recruits to the militia.','Округа ведут списки офицеров и новобранцев ополчения.')),
        (2,'ad_g11_patrol',LAWS,'',('Revenue cutters','Таможенные катера'),
         ('Coastal crews patrol harbours for the Treasury.','Прибрежные команды охраняют гавани по поручению казначейства.'))])
    return [(t,k,g,mods(values(k)),title,desc) for t,k,g,_,title,desc in result]

def icon_for(game,folder,keys):
    for p,raw,clean,items in files(game,folder):
        for i in children(items,None):
            if items[i][0] in keys:
                m=re.search(rb'\bicon\s*=\s*(\w+)',direct(clean,items,i))
                if m:return m[1].decode()
    raise ValueError('missing native icon for '+folder)

def institutions(game,root,lang):
    rows=institution_data()
    matches=[]
    for p,raw,clean,items in files(game,'governments'):
        for rep in children(items,None,b'republic'):
            levels=one(children(items,rep,b'reform_levels'),'republican levels')
            tiers=children(items,levels)
            if len(tiers)<3:raise ValueError('third tier absent')
            slots={}
            for n in (2,3):
                _,a,b,_=items[one(children(items,tiers[n-1],b'reforms'),'tier list')]
                if not re.fullmatch(rb'[\s\w]+',clean[a+1:b]):raise ValueError('tier shape')
                slots[n]=b,icon_for(game,'government_reforms',clean[a+1:b].split())
            matches.append((p,raw,slots))
    p,raw,slots=one(matches,'republic')
    for tier in (3,2):
        end=slots[tier][0]
        raw=raw[:end]+(' '+' '.join(row[1] for row in rows if row[0]==tier)+' ').encode()+raw[end:]
    write(root,p.relative_to(game),raw)
    defs=[]
    labels={}
    original=(root/LOC).read_bytes()
    for tier,key,gate,stats,title,desc in rows:
        defs.append(f'''{key} = {{
    icon = {slots[tier][1]}
    potential = {{ tag = USA government = republic has_country_flag = ad_g2_federal_act_done }}
    trigger = {{ {gate} }}
    modifiers = {{ {stats} }}
    ai = {{ factor = 0 }}
}}
''')
        if title:
            labels[key]=title
            labels[key+'_desc']=desc
        else:
            target=key+'_desc'
            new=loc({target:desc},lang).split(b'\n')[1]
            original,n=re.subn(rb'(?m)^ '+target.encode()+rb':[^\n]*$',lambda m:new,original)
            if n!=1:raise ValueError(target)
    (root/LOC).write_bytes(original)
    write(root,'common/government_reforms/ad_v2.txt',''.join(defs))
    return labels

PRIVS=[
 ('nobles','county',no(HOUSE%3),2,5,10,
  'County delegations','Делегации округов','State envoys recruit militia officers and keep foreign missions staffed.',
  'Представители штатов набирают офицеров и направляют секретарей в дипломатические миссии.'),
 ('burghers','wharf',LAWS,2,5,10,
  'Port commissions','Портовые комиссии','Port agents recruit settlers and interpreters for the frontier.',
  'Портовые агенты нанимают переводчиков и помогают переселенцам добраться до границы.'),
 ('burghers','shop',flag('ad_patent_system_rewarded'),2,5,10,
  'Mechanics societies','Общества ремесленников','Workshop banks extend credit against inspected goods instead of speculative notes.',
  'Кассы мастерских выдают ссуды под залог проверенных товаров и ограничивают выпуск необеспеченных бумаг.'),
 ('church','schools',no(RIFT%3),1,5,10,
  'Community schools','Общинные школы','Congregations train clerks and open classrooms to children of other faiths.',
  'Общины готовят писарей и принимают в школы детей другого вероисповедания.')]

def privileges(game,root,scaled=False):
    labels={}
    changes={}
    defs=[]
    for estate in sorted(set(row[0] for row in PRIVS)):
        tag='estate_'+estate
        found=[]
        for p,raw,clean,items in files(game,'estates'):
            for i in children(items,None,tag.encode()):
                j=one(children(items,i,b'privileges'),tag)
                _,a,b,_=items[j]
                if not re.fullmatch(rb'[\s\w]+',clean[a+1:b]):raise ValueError('privilege list')
                found.append((p,b,icon_for(game,'estate_privileges',clean[a+1:b].split())))
        p,end,icon=one(found,tag)
        names=[]
        for who,k,gate,land,loyal,influence,en,ru,d,u in PRIVS:
            if estate!=who:continue
            name='ad_g10_'+k
            names.append(name)
            labels[name]=en,ru
            labels[name+'_desc']=d,u
            exclusive=' '.join(no('has_estate_privilege = ad_g10_'+r[1]) for r in PRIVS if r[0]==who and r[1]!=k)
            fixed=values(k)
            dynamic=''
            if scaled:
                axis,metric={'county':('influence','mil_advisor_cost'),'wharf':('influence','dip_advisor_cost'),
                             'shop':('influence','inflation_reduction'),'schools':('loyalty','adm_advisor_cost')}[k]
                del fixed[metric]
                cap=values(k,2)[metric]
                dynamic=f'{axis}_scaled_conditional_modifier = {{ trigger = {{ tag = USA }} modifier = {{ {metric} = {cap} }} is_bad = no }}'
            defs.append(f'''{name} = {{
    icon = {icon}
    land_share = {land}
    max_absolutism = -5
    loyalty = {loyal/100}
    influence = {influence/100}
    is_valid = {{ tag = USA government = republic has_country_flag = ad_g2_federal_act_done has_estate = {tag} }}
    can_select = {{ ai = no {gate} {exclusive} }}
    can_revoke = yes
    benefits = {{ {mods(fixed)} }}
    {dynamic}
    ai_will_do = {{ factor = 0 }}
}}
''')
        changes.setdefault(p,[]).append((end,(' '+' '.join(names)+' ').encode()))
    for p,edits in changes.items():
        raw=p.read_bytes()
        for end,data in sorted(edits,reverse=True):raw=raw[:end]+data+raw[end:]
        write(root,p.relative_to(game),raw)
    write(root,'common/estate_privileges/ad_g10.txt',''.join(defs))
    return labels

def apply(variant,root,game,lang):
    if 'Experimental' not in (root/'descriptor.mod').read_text():raise ValueError('Experimental only')
    if variant in ('civic','ports'):labels=replace_ideas(game,root,variant)
    elif variant=='institutions':labels=institutions(game,root,lang)
    elif variant in ('privileges','scaled'):labels=privileges(game,root,variant=='scaled')
    elif variant in ('federal','mercantile'):
        labels=replace_ideas(game,root,'civic' if variant=='federal' else 'ports')
        labels.update(institutions(game,root,lang))
        labels.update(privileges(game,root))
    elif variant=='split':
        from union import split
        labels=split(game,root)
    else:raise ValueError(variant)
    write(root,'localisation/ad_g10_native_l_english.yml',loc(labels,lang))
