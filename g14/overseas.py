"""Bilateral offers. Fixed counterparties keep state and cleanup bounded."""
from agenda import *
from republic import reward,WEST
from common12 import province
from domain import body

TRADE='Partner agreements|Договоры с партнёрами'
CREDIT='Export notes|Внешние займы'
PORT='Ports and envoys|Порты и послы'
TAGS=['GBR','SPA','NED','JAP','MEX','BRA','POR']
PEER='is_subject = no is_at_war = no'
SOLVENT='is_bankrupt = no'
def scope(tag,test):return tag+' = { '+test+' }'
def exists(tag,test):return 'exists = '+tag+' '+scope(tag,test)
def relation(tag,minimum=50):return 'has_opinion = { who = '+tag+' value = '+str(minimum)+' }'
def exclude(test):return no('AND = { '+test+' }')
def timer(a,n,gate,effect):
    assert n not in a.events
    a.events[n]=f'country_event = {{ id = american_destiny.{n} hidden = yes is_triggered_only = yes trigger = {{ {gate} }} immediate = {{ {guard(gate,effect)} }} }}'

def market(a):
    # Restrict historical sales to European administrations. Revalidate both decision and response.
    seller='capital_scope = { continent = europe }'
    for path,prefix in [('ad_v2_external','ad_v2_purchase_'),('ad_21','ad_21_treaty_')]:
        p=a.root/'decisions'/(path+'.txt')
        raw=p.read_text()
        for place in ('louisiana','florida','oregon','alaska'):
            i,j=block(raw,prefix+place)
            section=raw[i:j]
            allow=body(section,'allow')
            test=allow.replace('owner = { ', 'owner = { '+seller+' ')
            assert test!=allow
            effect=body(section,'effect')
            section=section.replace(effect,guard(body(section,'potential')+' '+test,effect)).replace(allow,test)
            raw=raw[:i]+section+raw[j:]
        p.write_text(raw,encoding='ascii')
        p=a.root/'events'/(path+'.txt')
        raw=p.read_text()
        for n in range(2010 if path=='ad_v2_external' else 2500,2014 if path=='ad_v2_external' else 2504):
            i=raw.index(f'id = american_destiny.{n}\n')
            j=raw.index('\n}',i)
            page=raw[i:j]
            token='NOT = { tag = USA }'
            assert page.count(token)==2
            raw=raw[:i]+page.replace(token,token+' '+seller)+raw[j:]
        p.write_text(raw,encoding='ascii')
    for n,(k,p,text,price) in enumerate([('texas',884,'Texas|Техас',325),('california',868,'California|Калифорния',375),('hawaii',1240,'Hawaii|Гавайи',300)],5500):
        # A sovereign island government may negotiate a partnership, never an automatic sale.
        owner=allof(PEER,relation('USA'),no('tag = USA'),join(seller,'tag = MEX') if k!='hawaii' else seller)
        land='is_city = yes is_capital = no NOT = { development = 25 }'
        pending='offer_'+k
        eligible=allof(PEER,'treasury = '+str(price),reward('western_expeditions'),province(p,land+' owner = { '+owner+' controls = '+str(p)+' }'))
        a.action(WEST,'buy_'+k,'Offer '+str(price)+' for '+text.split('|')[0]+' '+str(p)+'|Предложить '+str(price)+' за округ '+str(p)+' · '+text.split('|')[1],eligible,
            allof(setf(pending),province(p,scope('owner',event(n))),delay(n+10,180)))
        clear_offer=guard(exists('USA',f(pending)),scope('USA',clear(pending)))
        test=allof(owner,f'owns = {p} controls = {p}',province(p,land),exists('USA',allof(ENTRY,PEER,f(pending),f'treasury = {price}')))
        act=allof(scope('USA',allof(clear(pending),setf(k+'_paid'),f'add_treasury = -{price}')),f'add_treasury = {price}',province(p,'cede_province = USA'))
        a.story(n,text,f'The United States offers {price} for district {p}. A refusal retains all rights.|США предлагают {price} за округ {p}. При отказе все права сохраняются.',
            exists('USA',f(pending)),[('Accept the sale|Согласиться на продажу',test,act,10),('Keep the district|Оставить округ',YES,clear_offer,90)])
        timer(a,n+10,f(pending),clear(pending))

def agreements(a):
    busy=join(*(f('partner_'+t) for t in TAGS))
    def contact(t):
        return allof(f('partner_'+t),no('war_with = '+t),exists(t,allof(f('partner_'+t),relation('USA',0),'is_subject = no')))
    current=join(*(contact(t) for t in TAGS))
    name='Reciprocal port access|Взаимный доступ к торговле'
    benefit=a.mod('pact',name,'trade_efficiency = 0.025',1825)
    for i,t in enumerate(TAGS):
        n=5520+i
        pending='proposal_'+t
        partner='partner_'+t
        sign='signed_'+t
        gate=allof(PEER,reward('recognition'),no(busy),no(f('negotiating')),'treasury = 70',exists(t,allof(PEER,relation('USA'))))
        if t=='JAP':gate+=' '+reward('pacific_commerce')
        a.action(TRADE,'invite_'+t,f'{t} · Trade offer (70)|{t} · Торговый договор (70)',gate,
                 allof(setf('negotiating'),setf(pending),scope(t,event(n)),delay(n+10,180)))
        release=allof(clear('negotiating'),clear(pending))
        valid=allof('tag = '+t,PEER,relation('USA'),exists('USA',allof(ENTRY,PEER,'treasury = 70',f(pending),no(busy),reward('recognition'),reward('pacific_commerce') if t=='JAP' else '')))
        accept=allof(scope('USA',allof(release,setf(partner),setf(sign),'add_treasury = -70',benefit,delay(n+20,1825))),setf(partner),benefit,delay(n+30,1825))
        a.story(n,'Commercial convention|Торговая конвенция','Both markets gain 2.5 percent trade efficiency for five years. Washington funds the consulates. No military obligations.|Обе стороны получают 2,5 процента эффективности торговли на пять лет. США оплачивают консульства. Военных обязательств нет.',
                exists('USA',f(pending)),[('Ratify|Ратифицировать',valid,accept,60),('Decline|Отклонить',YES,scope('USA',release),40)])
        timer(a,n+10,f(pending),release)
        stop=allof(clear(partner),drop('m_pact'),drop('m_ports'),guard(exists(t,f(partner)),scope(t,allof(clear(partner),drop('m_pact'),drop('m_ports')))))
        timer(a,n+20,f(partner),stop)
        timer(a,n+30,f(partner),allof(clear(partner),drop('m_pact'),drop('m_ports')))
        a.action(TRADE,'end_'+t,f'End pact with {t}|Расторгнуть договор с {t}',f(partner),stop,once=False)
        live=allof('tag = USA',no('war_with = '+t),exists(t,allof(f(partner),relation('USA',0),'is_subject = no')))
        a.tick.append(guard(allof(f(partner),exclude(live)),stop))
        a.action(PORT,'port_'+t,f'{t} · Naval stores|{t} · Морские склады',allof(live,PEER,f(partner),reward('naval_foundations'),scope(t,'any_owned_province = { has_port = yes }')),
            allof(a.mod('ports','Consular depots|Консульские склады','naval_maintenance_modifier = -0.025',1095),scope(t,a.mod('ports','Consular depots|Консульские склады','naval_maintenance_modifier = -0.025',1095))),60)
    a.action(PORT,'summit','Pan-American meeting|Панамериканская встреча',allof(PEER,reward('hemisphere_policy'),join(contact('MEX'),contact('BRA'))),a.mod('summit','Regional mediation|Региональное посредничество','improve_relation_modifier = 0.05',1825),90)
    a.action(PORT,'maritime_congress','Congress of maritime powers|Конгресс морских держав',allof(PEER,reward('global_competition'),reward('global_markets'),current),a.mod('envoys','Maritime arbitration|Морской арбитраж','diplomatic_reputation = 1',1095),160)
    a.action(PORT,'canal','Panama pilot service|Лоцманы Панамы',allof(PEER,reward('interoceanic_link'),current),a.mod('canal','Isthmus pilot service|Лоцманы перешейка','trade_steering = 0.025',1825),75)

def credit(a):
    # Share the G13 export reservation. The historical Paris note is separate (100).
    original='ad_13_can_export_credit = yes'
    lock=flag('ad_v2_export_asked')
    for i,t in enumerate(TAGS):
        n=5600+i*6
        key='note_'+t
        pending=key+'_open'
        due=key+'_due'
        late=key+'_late'
        borrower=key+'_borrower'
        base=allof(PEER,SOLVENT,'alliance_with = USA',no(flag('ad_v2_import_due')))
        a.action(CREDIT,'offer_'+t,f'{t} · Lend 200 for 3 years|{t} · Заём 200 на 3 года',
            allof(original,PEER,SOLVENT,exists(t,base)),
            allof('set_country_flag = ad_v2_export_asked',setf(pending),scope(t,event(n)),delay(n+1,180)))
        valid=allof('tag = '+t,base,exists('USA',allof(ENTRY,f(pending),lock,PEER,SOLVENT,'treasury = 600 NOT = { num_of_loans = 2 } NOT = { has_country_modifier = ad_21_receivership }')))
        accept=allof(scope('USA',allof(clear(pending),setf(due),'set_country_flag = ad_v2_export_advanced add_treasury = -200',delay(n+4,1550))),
                     setf(borrower),'add_treasury = 200',delay(n+2,1095))
        a.story(n,'Export finance|Экспортное финансирование','Receive 200 now. Repay 210 in three years, a flat five percent. A single one-year extension is possible.|Получите 200 сейчас. Возврат 210 через три года, пять процентов за весь срок. Возможна одна отсрочка на год.',
            exists('USA',f(pending)),[('Sign|Подписать',valid,accept,60),('Refuse|Отказаться',YES,scope('USA',clear(pending)),40)])
        timer(a,n+1,f(pending),clear(pending))
        debt=allof(f(borrower),exists('USA',f(due)))
        repay=allof('tag = '+t,'treasury = 210',SOLVENT,no('war_with = USA'),scope('USA',ENTRY))
        close=allof(clear(due),clear(late))
        pay=allof(clear(borrower),'add_treasury = -210',scope('USA',allof(close,'add_treasury = 210 set_country_flag = ad_v2_export_paid')))
        loss=allof(clear(borrower),'add_prestige = -8',scope('USA',allof(close,'set_country_flag = ad_v2_export_loss')))
        for step in (2,3):
            choices=[('Pay 210|Вернуть 210',repay,pay,85)]
            if step==2:
                choices.append(('Request 365 days|Продлить на 365 дней',allof('tag = '+t,base,scope('USA',allof(ENTRY,no(f(late))))),
                    allof(scope('USA',setf(late)),'add_prestige = -3',delay(n+3,365)),12))
            choices.append(('Default|Объявить дефолт',YES,loss,3))
            a.story(n+step,'Note due|Срок платежа','War suspends payment. Loss of the alliance blocks extension. Default costs eight prestige.|Война блокирует платёж. После разрыва союза отсрочка недоступна. Дефолт стоит восемь престижа.',
                allof(debt,scope('USA',no(f(late)) if step==2 else f(late))),choices)
        writeoff=allof(close,'set_country_flag = ad_v2_export_loss',guard(exists(t,f(borrower)),scope(t,clear(borrower))))
        timer(a,n+4,f(due),writeoff)
        timer(a,n+5,f(borrower),clear(borrower))
        # Unconditional borrower cleanup also follows a tag change or loss of USA.
        a.events[n]=a.events[n].replace(delay(n+2,1095),delay(n+2,1095)+' '+delay(n+5,1551))
        a.action(CREDIT,'forgive_'+t,f'{t} · Write off 200|{t} · Списать 200',f(due),writeoff,once=False)
        for suffix,condition,desc in [('on',allof(f(due),no(f(late))),'210 outstanding|К возврату 210'),('late',f(late),'Rescheduled|Продлено')]:
            a.pages[CREDIT].append(a.option(a.label(key+suffix,'|'.join(t+' · '+v for v in pair(desc))),condition,event(6000)))
        a.tick.append(guard(allof(f(due),exclude(allof('tag = USA',exists(t,allof(f(borrower),SOLVENT)),no('war_with = '+t)))),writeoff))

def intelligence(a):
    for t in ('GBR','SPA'):
        cond=allof(PEACE,exists(t,'is_subject = no'),f'has_spy_network_in = {{ who = {t} value = 40 }}',no(has('m_agents')))
        outcome='random_list = { 65 = { add_dip_power = 12 } 35 = { add_prestige = -8 } }'
        a.action(PORT,'spy_'+t,f'{t} · Obtain workshop plans|{t} · Разведать устройство мастерских',cond,
            allof(f'add_spy_network_in = {{ who = {t} value = -40 }}',a.mod('agents','Agents recalled|Агенты отозваны','spy_offence = -0.05',1825),outcome),50,False)

def apply(a):
    market(a)
    agreements(a)
    credit(a)
    intelligence(a)
