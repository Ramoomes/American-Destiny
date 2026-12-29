"""Congress and state programmes, subscribed to the single 730-day sitting."""
from agenda import *
from territory import REG,NAMES,ROWS
from union import marked,holds,SPLIT
from common12 import province
import re

HOUSE_PAGE='Constitution and rights|Конституция и права'
BANK='Bank and recovery|Банк и восстановление'
WEST='Frontier and land|Фронтир и земля'
ARMY='Colleges and defence|Колледжи и оборона'
IND='Industrial contracts|Промышленные заказы'
COMM='Communities|Общины'
SOUTH='District services|Помощь округам'
BADGES='Distinctions|Достижения'
def shift(meter,delta):
    return guard(no(meter%4) if delta>0 else meter%1,'change_variable = { which = ad_21_'+('house' if meter==HOUSE else 'rift')+f' value = {delta} }}')
def reward(k):return flag('ad_'+k+'_rewarded')
def chance(gate,percent,act):
    return guard(gate,'random = { chance = '+str(percent)+' '+act+' }')
def anycity(test):
    return 'any_owned_province = { is_core = USA controlled_by = USA is_city = yes '+test+' }'

def institutions(a):
    law='law' in a.layers
    judge=join(HOUSE%2,'has_reform = ad_g10_appointments') if law else HOUSE%2
    a.action(HOUSE_PAGE,'bench','Nominate federal judges|Назначить федеральных судей',allof(PEACE,reward('constitution'),'government = republic',judge),event(5400),45)
    a.story(5400,'Advice and consent|Совет и согласие','The president nominates circuit judges. State delegates demand open confirmation hearings.|Президент предложил окружных судей. Делегаты штатов требуют открытых слушаний.',
        allof(ENTRY,f('bench'),no(f('confirmed'))),[
        ('Hear the state delegates|Выслушать делегатов штатов',YES,allof(setf('confirmed'),shift(HOUSE,-1),shift(RIFT,-1))),
        ('Press for a federal slate|Настоять на списке президента',no(flag('ad_v04_union_resolved')),allof(setf('confirmed'),shift(HOUSE,1),shift(RIFT,1)))])
    a.action(HOUSE_PAGE,'review','Circuit review of state acts|Проверка актов штатов',allof(PEACE,f('confirmed'),reward('bill_of_rights')),a.mod('appeal','Circuit appeals|Окружная апелляция','global_unrest = -0.5 global_tax_modifier = -0.02',1825),60)
    a.action(HOUSE_PAGE,'worship','Enforce freedom of worship|Защитить свободу веры',allof(PEACE,flag('ad_v12_conscience_act'),reward('bill_of_rights')),event(5401),30)
    a.story(5401,'A test for public office|Условие приёма на службу','A county refuses a clerk who will not swear a religious oath. Will Congress fund an appeal?|Округ отказывает писарю, который не принёс религиозную клятву. Оплатит ли Конгресс апелляцию?',
        allof(ENTRY,f('worship'),no(f('oath'))),[
        ('Fund a civil affirmation (40)|Ввести гражданское заверение (40)','treasury = 40',allof(setf('oath'),setf('separation'),'add_treasury = -40',a.mod('liberty','Equal access to office|Равный доступ к должностям','tolerance_heretic = 1 tolerance_heathen = 1',1825))),
        ('Leave the test in place|Сохранить ценз',YES,allof(setf('oath'),'add_prestige = -5',shift(HOUSE,-1)))])
    for k,n,gate,t,d,choice,other in [
        ('shays',5402,allof('num_of_loans = 2',no(reward('financial_resilience'))),'Shays and the debt courts|Шейс и долговые суды','Indebted farmers close county courts to halt foreclosures. State officers call for militia.|Должники закрывают суды, чтобы остановить продажу ферм. Власти штата призывают ополчение.','Postpone foreclosures (60)|Отложить продажу ферм (60)','Send the militia|Послать ополчение'),
        ('whiskey',5403,allof('has_country_modifier = ad_21_excise',no(flag('ad_v12_excise_settlement'))),'The Whiskey Rebellion|Восстание из-за виски','Western distillers resist federal excise collectors. A court summons has drawn an armed crowd.|Винокуры на западе не пускают сборщиков акциза. У суда собрались вооружённые люди.','Offer local collection (60)|Передать сбор округам (60)','Enforce the excise|Взыскать акциз силой')]:
        a.tick.append(chance(allof(ENTRY,gate,no(f(k))),40,setf(k)+' '+event(n)))
        a.story(n,t,d,allof(ENTRY,f(k),no(f(k+'_done'))),[
            (choice,'treasury = 60',allof(setf(k+'_done'),'add_treasury = -60',shift(HOUSE,-1),shift(RIFT,-1))),
            (other,YES,allof(setf(k+'_done'),shift(HOUSE,1),guard(no(flag('ad_v04_union_resolved')),shift(RIFT,1)),a.mod(k,'County resistance|Сопротивление округов','global_unrest = 1 global_tax_modifier = -0.04',1095)))])
    # Excise lasts exactly one sitting, so sample when Congress adopts it.
    p=a.root/'events/ad_21.txt'
    token='add_country_modifier = { name = ad_21_excise duration = 730 }'
    raw=p.read_text()
    assert raw.count(token)>=1
    replace(p,token,token+' '+a.tick.pop(),raw.count(token))

def finance(a):
    threshold=join(HOUSE%2,'has_reform = ad_v2_treasury_reform') if 'law' in a.layers else HOUSE%2
    a.action(BANK,'reserve','Charter a reserve bank|Учредить резервный банк',allof(reward('public_credit'),PEACE,threshold),a.mod('reserve','Redemption fund|Фонд погашения','interest = -0.1 global_tax_modifier = -0.02',3650),120)
    a.action(BANK,'audit','Inspect note issuers|Проверить эмитентов',allof(f('reserve'),PEACE,no(has('m_audit'))),a.mod('audit','Bank examiners|Банковский надзор','global_tax_modifier = -0.015',2190),45,False)
    stress=join('num_of_loans = 3','has_country_modifier = ad_21_receivership','inflation = 6')
    risk=allof(ENTRY,reward('public_credit'),stress,no(has('m_audit')),no(has('m_quiet')),no(f('panic')),no(f('slump')))
    a.tick.append(chance(risk,30,setf('panic')+' '+event(5410)))
    a.story(5410,'A run on the banks|Очереди у банков','Merchants refuse distant notes. Mills cannot meet payroll. A reserve can keep the clearing house open.|Купцы отказываются от чужих банкнот. Фабрикам нечем платить рабочим. Резерв позволит продолжить расчёты.',
        allof(ENTRY,f('panic')),[
        ('Redeem the notes (90)|Выкупить банкноты (90)',allof('treasury = 90',join(has('m_reserve'),reward('ext_bank_reserves'))),allof(clear('panic'),'add_treasury = -90',a.mod('quiet','Restored credit|Доверие к кредиту','global_tax_modifier = -0.01',2190))),
        ('Suspend redemption|Приостановить обмен',YES,allof(clear('panic'),setf('slump'),shift(HOUSE,-1),a.mod('slump','Idle mills|Остановка фабрик','production_efficiency = -0.15 global_tax_modifier = -0.07 global_unrest = 2',1460)))])
    recover=a.mod('recovery','Gradual reopening|Постепенное открытие','production_efficiency = -0.04 global_unrest = 0.5',730)
    end=allof(clear('slump'),drop('m_slump'),recover,a.mod('quiet','Restored credit|Доверие к кредиту','global_tax_modifier = -0.01',2190))
    a.action(BANK,'works','Canal and road payroll|Нанять рабочих на каналы и дороги',allof(f('slump'),has('m_slump'),PEACE,HOUSE%1),allof(end,shift(HOUSE,-1)),130,False)
    a.tick.insert(0,guard(allof(f('slump'),no(has('m_slump'))),end))

def programmes(a):
    a.action(WEST,'journals','Lewis and Clark journals|Дневники Льюиса и Кларка',allof(PEACE,flag('ad_v04_expedition_completed')),event(5420),45)
    a.story(5420,'Crossing the divide|За водоразделом','Local guides know the passes. Their communities ask for written protection of trading grounds before sharing routes.|Проводники знают перевалы. Их общины просят гарантировать право на торговлю до передачи карт.',allof(ENTRY,f('journals'),no(f('guides'))),[
        ('Pay interpreters (35)|Нанять переводчиков (35)','treasury = 35',allof(setf('guides'),'add_treasury = -35 add_dip_power = 10',setf('compact'))),
        ('Send an armed survey|Послать вооружённый отряд',YES,allof(setf('guides'),'add_prestige = -5',a.mod('frontier','Disputed survey|Спорная съёмка','global_unrest = 1',730)))])
    for k,p,req,text,stats in [
        ('homestead',884,'northwest_ordinance','Homesteads in Texas|Наделы в Техасе','local_production_efficiency = 0.08 local_unrest = 1'),
        ('assay',868,'gold_and_settlement','California assay office|Пробирная палата Калифорнии','local_tax_modifier = 0.08 local_unrest = -1'),
        ('mail',872,'continental_routes','Overland mail to Oregon|Почта до Орегона','local_production_efficiency = 0.08')]:
        a.action(WEST,k,text,allof(PEACE,reward(req),holds(p),province(p,'is_core = USA is_city = yes')),province(p,a.mod(k,text,stats,1825,True)),65)
    for k,name,req,test,stats in [
        ('college','Land-grant engineering school|Инженерный колледж','patent_system','has_building = university','advisor_cost = -0.05'),
        ('staff','Civil service examinations|Экзамены для чиновников','public_education','has_building = courthouse','state_maintenance_modifier = -0.04'),
        ('depot','National Guard depots|Склады гвардии','military_academies','OR = { has_building = barracks has_building = training_fields }','manpower_recovery_speed = 0.04 land_maintenance_modifier = 0.02'),
        ('patrol','Anti-piracy patrols|Патрули против пиратов','naval_foundations','has_port = yes has_building = shipyard','naval_maintenance_modifier = 0.03 trade_efficiency = 0.025'),
        ('pilots','Merchant marine pilots|Лоцманы торгового флота','inland_trade','has_port = yes OR = { has_building = marketplace has_building = trade_depot has_building = stock_exchange }','trade_steering = 0.04')]:
        a.action(ARMY,k,name,allof(PEACE,reward(req),anycity(test)),a.mod(k,name,stats,1825),80)
    # One procurement slot, no additional charter. Supplier and parent must survive.
    contracts=[]
    for k,parent,goods,name,stats in [
        ('armaments','steel','iron','Arsenal contracts|Заказы арсеналов','global_regiment_cost = -0.04'),
        ('yards','standard','naval_supplies','Naval yards|Военные верфи','naval_maintenance_modifier = -0.04'),
        ('warehouse','fur','fur','Trading houses|Торговые дома','global_trade_power = 0.025'),
        ('tools','ford','cloth','Canal equipment|Оснащение каналов','build_time = -0.04')]:
        cond=allof('has_country_modifier = ad_exp_company_'+parent,anycity('trade_goods = '+goods))
        contracts.append((k,cond,name,stats))
    busy=join(*(has('m_'+k) for k,*_ in contracts))
    for k,cond,name,stats in contracts:
        a.action(IND,k,name,allof(PEACE,cond,no(busy)),a.mod(k,name,stats+' global_tax_modifier = -0.015',1825),95)
        a.tick.append(guard(allof(has('m_'+k),no('AND = { '+cond+' }')),drop('m_'+k)))
    if a.layers&{'war','south'}:
        for state,ids in REG.items():
            if 'south' not in a.layers and state not in ('ga','sc'):continue
            for p in ids:
                regional(a,state,p)

def regional(a,s,p):
    t='Freedmen schools '+str(p)+'|Школы вольноотпущенников '+str(p)
    gate=allof(SPLIT,flag('ad_g11_admin'),PEACE,marked(p),holds(p),province(p,'is_core = USA is_city = yes'),no(flag('ad_g11_withdrawn')))
    a.action(SOUTH,'school_'+str(p),t,gate,province(p,a.mod('schools','District schools|Окружные школы','local_unrest = -1 local_tax_modifier = -0.03',1095,True)),35)

def communities(a):
    # Derive the community list from the actual petition handlers, including their vanilla order.
    text=(a.root/'common/scripted_effects/ad_13_actions.txt').read_text()
    groups=re.findall(r'ad_13_do_petition_(\w+) =',text)
    titles=dict(english='Английская',irish='Ирландская',scots='Шотландская',german='Немецкая',french='Французская',dutch='Нидерландская',spanish='Испанская',italian='Итальянская',polish='Польская',jewish='Еврейская',japanese='Японская',chinese='Китайская',ocean='Островная',nordic='Скандинавская',freed='Вольноотпущенники',native='Коренные народы')
    assert set(groups)==titles.keys()
    raw=(a.root/'events/ad_21.txt').read_text()
    calls=[]
    for group in ('irish','german','scots','english','french','dutch','spanish'):
        n=5440+len(calls)
        open_gate=allof(ENTRY,'stability = 1','ad_13_can_petition_'+group+' = yes',no(has('m_invitation')),no(f('invite_wave_'+group)))
        offer=a.mod('invitation','Passage petitions|Прошения о переезде','global_tax_modifier = -0.005',365)
        a.tick.append(guard(no(has('m_invitation')),clear('invite_wave_'+group)))
        calls.append(('else_' if calls else '')+guard(open_gate,allof(setf('invite_wave_'+group),offer,event(n))))
        a.story(n,group.title()+' petition|Прошение о переезде · '+titles[group],
            'Passage agents have found room for families. An existing petition can fund their reception. The offer lasts one year.|Нашлись места на судах для семей. Используйте действующую петицию для оплаты приёма. Предложение действует год.',
            allof(ENTRY,has('m_invitation'),f('invite_wave_'+group)),[
            ('Sponsor passage (75)|Оплатить переезд (75)','stability = 1 ad_13_can_petition_'+group+' = yes',allof(clear('invite_wave_'+group),drop('m_invitation'),'ad_13_do_petition_'+group+' = yes')),
            ('Defer|Отложить',YES,allof(clear('invite_wave_'+group),drop('m_invitation')))])
    a.tick.append(chance(allof(ENTRY,PEACE,'stability = 1',no(has('m_wave')),no('has_country_modifier = ad_21_arrival')),25,' '.join(calls)))
    for g in groups:
        assert 'set_province_flag = ad_21_'+g+' ' in raw,g
        # Freedpeople and Indigenous communities have legal programmes, never immigration waves.
        wave=g not in ('freed','native')
        k='welcome_'+g
        town='is_city = yes is_core = USA controlled_by = USA has_province_flag = ad_21_centre has_province_flag = ad_21_'+g
        gate=allof(PEACE,flag('ad_21_petition_'+g+'_done'),'stability = 1',no(has('m_wave')),no('has_country_modifier = ad_21_arrival'),anycity('has_province_flag = ad_21_centre has_province_flag = ad_21_'+g))
        name=g.title()+' · '+('family passage' if wave else 'legal aid')+'|'+titles[g]+(' · переезд семей' if wave else ' · правовая помощь')
        local=a.mod('welcome','Community registry|Реестр общины','local_unrest = -1 local_production_efficiency = 0.025',1095,True)
        a.action(COMM,k,name,gate,allof(a.mod('wave','Community services|Помощь общинам','global_tax_modifier = -0.015',1095),
            'random_owned_province = { limit = { '+town+' } set_province_flag = ad_14_service '+local+' }'),45)
    a.action(COMM,'fellows','Visiting lecturers|Приглашённые преподаватели',allof(PEACE,reward('research_network'),anycity('has_province_flag = ad_14_service has_building = university')),a.mod('lecturers','Visiting lecturers|Приглашённые преподаватели','advisor_cost = -0.04',1825),75)

def achievements(a):
    tests=[
        ('charter','History · A written charter|История · Писаная хартия',reward('constitution'),f('confirmed'),'Constitution and judges|Конституция и судьи'),
        ('equal','History · Equal standing|История · Равноправие',reward('emancipation'),reward('civil_rights'),'Emancipation and rights|Освобождение и права'),
        ('map','History · Passes and posts|История · Перевалы и почта',f('compact'),f('mail'),'Guides and overland mail|Проводники и почта'),
        ('schools','History · A place to study|История · Право учиться',reward('public_education'),f('college'),'Public schools and engineering|Школы и инженеры'),
        ('markets','Alternate · Two oceans|Альтернатива · Два океана',reward('pacific_commerce'),reward('global_markets'),'Pacific and global markets|Тихий океан и рынки'),
        ('peace','Alternate · Continental accord|Альтернатива · Согласие',reward('hemisphere_policy'),f('summit'),'Doctrine and summit|Доктрина и саммит')]
    if 'foreign' not in a.layers:tests.pop()
    checks=[]
    for k,name,one,two,goal in tests:
        key='award_'+k
        checks.append(guard(allof(one,two,no(f(key))),setf(key)))
        for i,test in enumerate([allof(no(one),no(two),no(f(key))),allof(join(one,two),no(f(key))),f(key)]):
            text=title(goal,0) if i<2 else name
            label=a.label(key+str(i),'|'.join(s+f' {i}/2' for s in pair(text)))
            a.pages[BADGES].append(a.option(label,test,event(6000)))
    a.effects['ad_14_honours']=' '.join(checks)
    a.tick.append('ad_14_honours = yes')
def apply(a):
    institutions(a)
    finance(a)
    programmes(a)
    communities(a)
    achievements(a)
