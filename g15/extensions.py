"""Opt-in extensions compiled in the same event agenda as G14."""
import itertools
from deck import TX
from agenda import *
from overseas import TAGS,PORT,CREDIT,exists,scope,PEER,relation
import overseas,republic,agenda
from unittest.mock import patch
from contextlib import contextmanager
def once(text,old,new):
    if text.count(old)!=1:raise ValueError('unexpected source pattern '+old)
    return text.replace(old,new)
def add_tx(k,cost):
    TX[k]=dict(handler='ad_14_do_'+k,guard='ad_14_can_'+k,debits=str(cost))
def portfolio(a):
    # Retire the old random-export path after the first targeted offer. Never reopen
    # a legacy reservation. Per-tag receipts isolate all pending replies and timers.
    lock=flag('ad_v2_export_asked')
    line=next(x for x in (a.root/'common/scripted_triggers/ad_13_actions.txt').read_text().splitlines() if x.startswith('ad_13_can_export_credit = '))
    basis=once(line.split('{ ',1)[1].rsplit(' }',1)[0],no(lock),join(no(lock),f('portfolio')))
    occupied=[join(f('note_'+t+'_open'),f('note_'+t+'_due')) for t in TAGS]
    for key,items in [('full',occupied),('capital400',[f('note_'+t+'_due') for t in TAGS])]:
        a.triggers['ad_15_'+key]=join(*(allof(x,y) for x,y in itertools.combinations(items,2)))
    a.triggers['ad_15_room']=allof(basis,no('ad_15_full = yes'))
    for i,t in enumerate(TAGS):
        key='ad_14_can_offer_'+t
        a.triggers[key]=once(a.triggers[key],'ad_13_can_export_credit = yes','ad_15_room = yes')
        do=key.replace('_can_','_do_')
        a.effects[do]=once(a.effects[do],'set_country_flag = ad_v2_export_asked',setf('portfolio')+' set_country_flag = ad_v2_export_asked')
        # Retain refusal and settlement outcomes even after the due flag disappears.
        n=5600+i*6
        for j in (2,3):
            raw=a.events[n+j]
            for old,suffix in [('set_country_flag = ad_v2_export_paid','paid'),('set_country_flag = ad_v2_export_loss','loss')]:
                raw=once(raw,old,old+' '+setf('note_'+t+'_'+suffix))
            a.events[n+j]=raw
        for obj,k in [(a.events,n+4),(a.effects,'ad_14_do_forgive_'+t)]:
            obj[k]=once(obj[k],'set_country_flag = ad_v2_export_loss','set_country_flag = ad_v2_export_loss '+setf('note_'+t+'_loss'))
        a.tick=[x.replace('set_country_flag = ad_v2_export_loss','set_country_flag = ad_v2_export_loss '+setf('note_'+t+'_loss')) if f('note_'+t+'_due') in x else x for x in a.tick]
    for cond,en,ru in [('ad_15_capital400 = yes','Principal 400','Выдано 400'),(allof(no('ad_15_capital400 = yes'),join(*(f('note_'+t+'_due') for t in TAGS))),'Principal 200','Выдано 200'),('ad_15_full = yes','Two reservations','Заняты оба места')]:
        a.pages[CREDIT].insert(0,a.option(a.label('summary_'+str(len(a.pages[CREDIT])),en+'|'+ru),cond,event(6000)))
def diplomacy(a):
    a.tick.insert(0,guard(allof(has('m_council'),no(join(*(allof(f('partner_'+t),'alliance_with = '+t,no('war_with = '+t)) for t in TAGS)))),drop('m_council')))
    for i,t in enumerate(TAGS):
        # Maximum life of former proposal + treaty. Old timeout cannot close a renewed pact.
        k='invite_'+t
        lock=a.mod('term_'+t,'Convention cycle '+t+'|Срок конвенции '+t,'',2010)
        a.triggers['ad_14_can_'+k]=once(a.triggers['ad_14_can_'+k],no(f(k)),no(has('m_term_'+t)))
        a.effects['ad_14_do_'+k]=once(a.effects['ad_14_do_'+k],setf(k),lock)
        n=5520+i
        reply=a.events[n]
        a.events[n]=once(reply,'add_treasury = -70','add_treasury = -70 '+clear('declined_'+t))
        a.events[n]=once(a.events[n],'USA = { '+clear('negotiating')+' '+clear('proposal_'+t)+' }','USA = { '+clear('negotiating')+' '+clear('proposal_'+t)+' '+setf('declined_'+t)+' }')
        # Strategic consultations require an existing alliance and mutual trade pact.
        live=allof(PEER,f('partner_'+t),'alliance_with = '+t,exists(t,allof(PEER,f('partner_'+t),relation('USA',75))))
        reward=a.mod('council','Strategic consultations|Стратегические консультации','diplomatic_reputation = 1',730)
        key='council_'+t
        a.action(PORT,key,t+' · Allied council|'+t+' · Совет союзников',allof(live,no(has('m_council'))),reward,85)
        a.tick.append(guard(allof(f('partner_'+t),has('m_council'),no('AND = { '+live+' }')),drop('m_council')))
        for bucket,k in [(a.effects,'ad_14_do_end_'+t),(a.events,n+20)]:
            bucket[k]=once(bucket[k],clear('partner_'+t)+' '+drop('m_pact')+' '+drop('m_ports')+' if',clear('partner_'+t)+' '+drop('m_council')+' '+drop('m_pact')+' '+drop('m_ports')+' if')
def spy(a):
    for t in ('GBR','SPA'):
        for k,title,stats in [('counter','Counterintelligence|Контрразведка','global_spy_defence = 0.10'),('pressure','Commercial pressure|Торговое давление','global_trade_power = 0.03'),('delegates','Support delegates|Поддержать делегатов','improve_relation_modifier = 0.10')]:
            key=k+'_'+t
            gate=allof(PEACE,exists(t,'is_subject = no'),f'has_spy_network_in = {{ who = {t} value = 40 }}',no(has('m_agents')))
            success=a.mod(k,title,stats,1095)
            risk='random_list = { 65 = { '+success+' } 35 = { add_prestige = -8 } }'
            a.action(PORT,key,'|'.join(t+' · '+v for v in pair(title)),gate,allof(f'add_spy_network_in = {{ who = {t} value = -40 }}',a.mod('agents','Agents recalled|Агенты отозваны','spy_offence = -0.05',1825),risk),50,False)
ORIGINAL=republic.communities
def waves(a):
    from civil15 import GROUPS as titles
    ORIGINAL(a)
    # A second pool runs only if no invitation is active. G14 handles the first seven.
    calls=[]
    for group in ('italian','polish','jewish','japanese','chinese','ocean','nordic'):
        n=5447+len(calls)
        open_gate=allof(ENTRY,'stability = 1','ad_13_can_petition_'+group+' = yes',no(has('m_invitation')),no(f('invite_wave_'+group)))
        offer=a.mod('invitation','Passage petitions|Прошения о переезде','global_tax_modifier = -0.005',365)
        a.tick.append(guard(no(has('m_invitation')),clear('invite_wave_'+group)))
        calls.append(('else_' if calls else '')+guard(open_gate,allof(setf('invite_wave_'+group),offer,event(n))))
        a.story(n,group.title()+' petition|Прошение о переезде · '+titles[group],
            'Passage agents have found room for families. An existing petition can fund their reception. The offer lasts one year.|Нашлись места на судах для семей. Используйте действующую петицию для оплаты приёма. Предложение действует год.',
            allof(ENTRY,has('m_invitation'),f('invite_wave_'+group)),[
            ('Sponsor passage (75)|Оплатить переезд (75)','stability = 1 ad_13_can_petition_'+group+' = yes',allof(clear('invite_wave_'+group),drop('m_invitation'),'ad_13_do_petition_'+group+' = yes')),
            ('Defer|Отложить',YES,allof(clear('invite_wave_'+group),drop('m_invitation')))])
    a.tick.append(republic.chance(allof(ENTRY,PEACE,no(has('m_invitation')),'stability = 1',no(has('m_wave')),no('has_country_modifier = ad_21_arrival')),25,' '.join(calls)))
def reform(a):
    if 'law' not in a.layers:return
    base=a.root/'common'
    file=next(p for p in (base/'governments').glob('*.txt') if b'ad_v2_joint_reform' in p.read_bytes())
    body=file.read_bytes()
    if body.count(b'ad_v2_joint_reform')!=1:raise ValueError('reform conflict')
    file.write_bytes(body.replace(b'ad_v2_joint_reform',b'ad_v2_joint_reform ad_14_delegates'))
    a.label('delegates','Rotating state delegation|Ротация делегаций штатов')
    a.label('delegates_desc','State delegates rotate through a federal council. Local administration gains at the cost of tariff oversight.|Штаты по очереди направляют делегации в совет. Местное управление дешевле, сбор налогов слабее.')
    with (base/'government_reforms/ad_v2.txt').open('ab') as p:
        p.write(b'\nad_14_delegates = { icon = bench potential = { tag = USA government = republic has_country_flag = ad_g2_federal_act_done } trigger = { has_country_flag = ad_bill_of_rights_rewarded stability = 1 } modifiers = { state_maintenance_modifier = -0.08 global_tax_modifier = -0.03 } ai = { factor = 0 } }\n')
@contextmanager
def extensions():
    civic,foreign=republic.apply,overseas.apply
    def domestic(a):
        civic(a)
        reform(a)
    def international(a):
        foreign(a)
        portfolio(a)
        diplomacy(a)
        spy(a)
    with patch.object(republic,'communities',waves),patch.object(republic,'apply',domestic),patch.object(overseas,'apply',international):
        yield
