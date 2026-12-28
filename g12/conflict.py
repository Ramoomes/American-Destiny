"""US country unless explicitly switched. No new recurring event."""
from common12 import *
from union import scripts,FREE
from recovery import timed

BOUND=flag('ad_12_bound')
SENT=flag('ad_12_notice')
WAR=flag('ad_12_fought')
BREAK=flag('ad_21_break')
BASE='tag = USA has_country_flag = ad_g2_federal_act_done'
SEVERE=' '.join([ENTRY,CRISIS,CONV,BREAK,no(DONE),no(SPLIT)])
FINAL=SEVERE+' '+START
CB='ad_12_restore'
PEACE='is_at_war = no is_subject = no'
DISTRICT='OR = { '+' '.join(f'province_id = {p}' for p in IDS)+' }'
labels={}
def label(k,en,ru):
    labels[k]=(en,ru)
    return k

def returns():
    # Shared country receipt with G11. The on_action is province scope.
    effects=[]
    for p in IDS:
        mark=marked(p)
        effects.append(guard(f'owns = {p} '+no(mark),
            f'set_country_flag = ad_g11_roll_{p} '+province(p,
            guard(no('is_core = USA'),'add_core = USA')+' add_local_autonomy = 15 '+timed('ruin',1825))))
    # Defer politics to a sitting, never delay the provincial penalties.
    return guard(BASE+' '+SPLIT,' '.join(effects))

def resistance():
    contested=any_of(holds(p)+' '+marked(p)+' '+province(p,'is_core = ADS has_province_modifier = ad_g11_ruin') for p in IDS)
    return guard(ENTRY+' '+PEACE+' '+no(flag('ad_12_examined'))+' '+contested,
        'set_country_flag = ad_12_examined random = { chance = 40 '+event(5203)+' }')

def war_effect():
    aims=[province(p,'owned_by = ADS controlled_by = ADS is_core = USA') for p in IDS]
    order=' '.join(('' if i==0 else 'else_')+guard(c,
        f'add_casus_belli = {{ type = {CB} target = ADS months = 24 }} declare_war_with_cb = {{ who = ADS casus_belli = {CB} war_goal_province = {IDS[i]} }}')
        for i,c in enumerate(aims))
    legal=PEACE+' exists = ADS NOT = { truce_with = ADS } NOT = { alliance_with = ADS } ADS = { is_subject = no is_at_war = no }'
    return guard('tag = USA '+OPEN+' '+legal,order+' '+guard('war_with = ADS','set_country_flag = ad_12_fought'))

def departure():
    add=' '.join(province(p,'add_core = ADS') for p in IDS)
    fix=' '.join(province(p,guard(no('is_core = USA'),'add_core = USA')) for p in IDS)
    rollback=' '.join(province(p,'remove_core = ADS') for p in IDS)
    check='ADS = { is_subject = no '+' '.join('owns = '+str(p) for p in IDS)+' }'
    setup='ADS = { change_government = republic set_country_flag = ad_12_constituted add_treasury = 80 infantry = 932 infantry = 2537 infantry = 2540 }'
    success='set_country_flag = ad_g10_departed clr_country_flag = ad_12_bound '+setup+' ad_12_open_war = yes'
    # If release produced a subject or wrong territory set, quarantine instead of issuing a second release.
    release=add+' release = ADS '+fix+' '+guard('exists = ADS',guard(check,success)+' else = { set_country_flag = ad_12_quarantine }')+' else = { '+rollback+' }'
    return guard(BOUND+' '+SENT,guard(FINAL,release)+' clr_country_flag = ad_12_notice clr_country_flag = ad_12_bound')

def clock():
    auto=' '.join([ENTRY,no(CONV),no(DONE),RIFT%3,START])
    warning=' '.join([ENTRY,no(CONV),no(DONE),no(flag('ad_12_warned')),RIFT%2,no(RIFT%3)])
    return '\n'.join([
      guard(warning,'random = { chance = 30 set_country_flag = ad_12_warned '+event(5200)+' }'),
      guard(auto,'set_country_flag = ad_v04_union_convention set_country_flag = ad_21_break country_event = { id = ad_lab_v04.3 }'),
      'ad_12_escalate = yes',
      guard(BASE+' '+SPLIT,'ad_12_recover = yes '+resistance()+' '+guard(OPEN+' war_with = ADS','set_country_flag = ad_12_fought')+' '+
        guard(OPEN+' '+PEACE+' '+RECOVER+' '+READY,'set_country_flag = ad_g10_readmitted')+' '+
        guard(OPEN+' '+no(WAR),'ad_12_open_war = yes'))])

def desk():
    """Replace ten G11 decisions with one entry. Routes are callable from G10 or a province view."""
    text,old=scripts()
    acts=[];opts=[];triggers=[];available=[]
    def route(k,cond,action,en,ru):
        key='ad_12_'+k
        label(key,en,ru)
        triggers.append(f'ad_12_can_{k} = {{ {cond} }}')
        gate=f'ad_12_can_{k} = yes'
        available.append(gate)
        acts.append(f'ad_12_do_{k} = {{ '+guard(gate,action)+' }')
        opts.append((key,gate,f'ad_12_do_{k} = yes'))
    for k in ['reconquest','recognise','district_command','state_courts','exile','petition','withdraw']:
        record=body(text,'ad_g10_'+k)
        gate=body(record,'potential')+' '+body(record,'allow')
        inner=body(record,'effect').split('{',1)[1].rsplit('}',1)[0].strip()
        prefix='limit = { '+gate+' }'
        assert inner.startswith(prefix), (prefix,inner)
        b=len(prefix)-1
        action=inner[b+1:].strip()
        if k=='reconquest':
            gate+=' '+WAR
            action='ad_12_open_war = yes'
        if k=='recognise':
            gate+=' OR = { '+WAR+' NOT = { exists = ADS } ADS = { is_subject = yes } }'
        if k=='withdraw':
            for p in IDS:
                pending='OR = { '+' '.join('has_province_modifier = ad_g11_'+m for m in ('ruin','garrison','devolution','survey','codes'))+' }'
                gate+=' '+no(province(p,'owned_by = USA '+pending))
        price={'district_command':'120','state_courts':'40'}.get(k)
        suffix=' ('+price+')' if price else ''
        en,ru=old['ad_g10_'+k+'_title']
        route(k,gate,action,en.replace('LAB · ','')+suffix,ru.replace('Тест · ','')+suffix)
    for state,ids in REGIONS.items():
        needs='OR = { has_province_modifier = ad_g11_ruin has_province_modifier = ad_g11_devolution }'
        eligible=[holds(p)+' '+marked(p)+' '+province(p,needs) for p in ids]
        key='works_'+state
        cond=ENTRY+' '+SPLIT+' '+PEACE+' has_country_flag = ad_g11_admin treasury = 50 '+no(flag('ad_12_'+key))+' '+any_of(eligible)
        action=f'set_country_flag = ad_12_{key} add_treasury = -50 '
        for p,c in zip(ids,eligible):
            action+=guard(c,province(p,'remove_province_modifier = ad_g11_ruin remove_province_modifier = ad_g11_devolution '+timed('garrison',365)))+' '
        name='South Carolina' if state=='sc' else 'Georgia'
        ru='Южная Каролина' if state=='sc' else 'Джорджия'
        route(key,cond,action,name+' — courts and roads (50)',ru+' — суды и дороги (50)')
    opts.append((label('ad_12_close','Return to the map','Вернуться к карте'),'always = yes',''))
    anygate='OR = { '+' '.join(available)+' }'
    decision='country_decisions = { ad_12_desk = { potential = { '+ENTRY+' '+SPLIT+' '+anygate+' } allow = { is_at_war = no } effect = { '+guard(ENTRY+' '+SPLIT+' is_at_war = no '+anygate,event(5202))+' } ai_will_do = { factor = 0 } } }'
    label('ad_12_desk_title','Union and Reconstruction','Союз и Реконструкция')
    label('ad_12_desk_desc','Review the frontier and the petitions of returning states.','Рассмотрите положение на границе и прошения вернувшихся штатов.')
    return decision,'\n'.join(triggers),'\n'.join(acts),opts

def country(n,title,desc,gate,options):
    key='ad_12_e'+str(n)
    label(key+'_t',*title);label(key+'_d',*desc)
    out=[f'country_event = {{ id = american_destiny.{n} title = {key}_t desc = {key}_d picture = ad_21_event_2110_eventPicture is_triggered_only = yes trigger = {{ {gate} }}']
    for name,cond,action in options:out.append(f' option = {{ name = {name} trigger = {{ {cond} }} {action} }}')
    return '\n'.join(out)+'\n}\n'

def render():
    decision,triggers,actions,options=desk()
    effects={'recover':returns(),'open_war':war_effect(),'depart':departure(),'tick':clock(),
      'escalate':guard(FINAL+' '+no(SENT)+' '+no(flag('ad_12_quarantine')),'set_country_flag = ad_12_bound set_country_flag = ad_12_notice '+event(5201))}
    forms='\n'.join('ad_12_'+k+' = { '+a+' }' for k,a in effects.items())+'\n'+actions
    events='namespace = american_destiny\n'
    events+=country(5200,('Petitions from the territories','Петиции территорий'),
      ('Petitioners demand a ban on the extension of slavery. Slaveholders threaten to block the next appropriation.',
       'Авторы петиций требуют запретить распространение рабства. Рабовладельцы угрожают сорвать голосование о расходах.'),
      ENTRY+' '+no(CONV),[(label('ad_12_talk','Fund public hearings for 60','Провести открытые слушания за 60'),'treasury = 60',
      guard(ENTRY+' treasury = 60 '+no(CONV)+' '+no(flag('ad_12_heard')),'set_country_flag = ad_12_heard add_treasury = -60 '+guard(RIFT%1,'change_variable = { which = ad_21_rift value = -1 }'))),
      (label('ad_12_defer','Table the petitions','Отложить петиции'),'always = yes','')])
    events+=country(5201,('The Union breaks','Распад Союза'),
      ('Slaveholders in South Carolina and Georgia have secured secession to defend slavery. The arsenals are contested. Choose which government to lead.',
       'Рабовладельцы Южной Каролины и Джорджии добились отделения ради сохранения рабства. Началась борьба за арсеналы. Выберите правительство.'),
      SEVERE+' '+SENT,[(label('ad_12_north','Defend the Union','Защитить Союз'),'always = yes','ad_12_depart = yes'),
       (label('ad_12_south','Continue as the Confederacy','Продолжить за Конфедерацию'),FINAL,
        guard(FINAL+' '+SENT,'ad_12_depart = yes '+guard(SPLIT+' exists = ADS ADS = { has_country_flag = ad_12_constituted }','switch_tag = ADS')))])
    events+=country(5202,('The returning states','Возвращение штатов'),
        ('War damages are automatic. Choose a frontier settlement, local works, or a hearing. Emergency rule ends once local restrictions expire.',
         'Ущерб от войны учитывается автоматически. Выберите мирный путь, местные работы или слушания. Чрезвычайное управление завершится после снятия местных ограничений.'),
        ENTRY+' '+SPLIT,options)
    pending=ENTRY+' '+SPLIT+' '+flag('ad_12_examined')+' '+no(flag('ad_12_testimony'))
    events+=country(5203,('Threats at the courthouse','Угрозы у здания суда'),
        ('Witnesses report threats by former secessionists. Pay for protected hearings or let the inquiry collapse and lose 5 prestige.',
         'Свидетелям угрожают бывшие сторонники отделения. Обеспечьте охрану слушаний либо закройте дело с потерей 5 престижа.'),
        pending,[(label('ad_12_escort','Protect witnesses for 30','Защитить свидетелей за 30'),'treasury = 30',
          guard(pending+' treasury = 30','set_country_flag = ad_12_testimony add_treasury = -30')),
          (label('ad_12_dismiss','Dismiss the case','Закрыть дело'),'always = yes',
          guard(pending,'set_country_flag = ad_12_testimony add_prestige = -5'))])
    label('ad_12_concede','Allow slavery to persist under state law','Оставить рабство в ведении штатов')
    label('ad_12_concession','The cost of the slavery compromise','Цена компромисса о рабстве')
    hooks='''on_province_owner_change = { if = { limit = { owned_by = USA '''+DISTRICT+''' } USA = { ad_12_recover = yes } } }
on_peace_actor = { if = { limit = { tag = USA } ad_12_recover = yes } }
on_peace_recipient = { if = { limit = { tag = USA } ad_12_recover = yes } }
'''
    return {'decisions/ad_g10.txt':decision,'common/scripted_effects/ad_12.txt':forms,'common/scripted_triggers/ad_12.txt':triggers,
      'events/ad_12.txt':events,'common/on_actions/ad_12.txt':hooks,
      'common/event_modifiers/ad_12.txt':'ad_12_concession = { global_unrest = 2 global_tax_modifier = -0.15 production_efficiency = -0.10 }'}

def wire(root):
    # Use existing sessions. Append after the deadlock change and only once per session.
    p=root/'events/ad_21.txt';s=p.read_text()
    for n in [2100,2101,2102]:
        i=s.index(f'id = american_destiny.{n}\n')
        j=s.index('\n}',i)
        a,b=block(s[i:j],'immediate')
        s=s[:i+b]+' ad_12_tick = yes '+s[i+b:]
    p.write_text(s)
    p=root/'events/ad_v04_events.txt';s=p.read_text()
    i=s.index('id = ad_lab_v04.3\n');j=s.index('\n}',i)
    piece=s[i:j]
    assert piece.count('name = ad_v04_union_crisis_choice')==1
    label('ad_12_debate','The expansion of slavery divides the states. Before the break a truce delays emancipation for five years. At strain 3 a concession costs stability and ten years of restrictions. At 4, secession follows mobilisation if both states are ready.',
          'Штаты расколоты из-за распространения рабства. До разрыва перемирие отложит освобождение на пять лет. При расколе 3 уступка обойдётся в стабильность и десять лет ограничений. При 4 мобилизация ведёт к отделению, если оба штата готовы.')
    piece=piece.replace('desc = ad_v04_union_d','desc = ad_12_debate')
    end=piece.rindex('}')
    piece=piece[:end]+' ad_12_escalate = yes '+piece[end:]
    # Freeze the terminal state on opening the convention, before other windows change the meter.
    piece=piece.replace('    option = {','    immediate = { '+guard(RIFT%4,'set_country_flag = ad_12_terminal')+' }\n    option = {',1)
    gate=ENTRY+' '+BREAK+' '+no(flag('ad_12_terminal'))+' '+no(RIFT%4)+' '+no(flag('ad_v04_union_choice'))
    compromise='set_country_flag = ad_v04_union_choice set_country_flag = ad_v04_union_resolved set_country_flag = ad_v2_truce add_stability = -1 add_country_modifier = { name = ad_v2_delay duration = 3650 } '+mod('concession',3650)
    p.write_text(s[:i]+piece+'\n    option = { name = ad_12_concede trigger = { '+gate+' } '+guard(gate,compromise)+' }'+s[j:])
    patchgate(root,'union_settlement',no(BOUND)+' '+no('AND = { '+FINAL+' }'))

    # The P3 completion flag admits legal actions. Only the last hearing closes the mission.
    p=root/'missions/ad_v2.txt'
    s=p.read_text()
    a,b=block(s,'ad_reconstruction')
    entry=block(s[a:b],'trigger')[0]+a
    p.write_text(s[:entry]+' OR = { NOT = { has_country_flag = ad_g10_departed } has_country_flag = ad_g11_e5111_done } '+s[entry:])
