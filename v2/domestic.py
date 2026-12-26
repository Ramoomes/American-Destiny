"""Build institutions, state networks, corporate investment and crisis alternatives."""
import re

def apply(files,label,en,ru,bonus,count,market,work,diverse):
    acts=[]
    def act(id,title,desc,pre,allow,cost,effect,highlight=''):
        k='ad_v2_'+id
        label(k+'_title',*title)
        label(k+'_desc',desc[0]+f' Cost: {cost} ducats.',desc[1]+f' Расходы: {cost} дукатов.')
        hint='provinces_to_highlight = { owned_by = ROOT is_core = ROOT '+highlight+' }' if highlight else ''
        acts.append(f'''    {k} = {{
        potential = {{ tag = USA ai = no NOT = {{ has_country_flag = {k}_done }} {pre} }}
        {hint}
        allow = {{ treasury = {cost} {allow} }}
        effect = {{ set_country_flag = {k}_done add_treasury = -{cost} {effect} }}
        ai_will_do = {{ factor = 0 }}
    }}
''')
    def buff(id,title,stat,days=1825):
        k='ad_v2_'+id
        label(k,*title)
        return bonus(k,stat,days)
    def flag(k):return 'has_country_flag = ad_'+k
    def change(p,a,b):
        assert a in files[p],a
        files[p]=files[p].replace(a,b)
    federal='events/ad_g2_events.txt'
    label('ad_g2_constitution_desc','The new Constitution gives Congress power to collect taxes. Should customs officers answer to a national treasury or work through state collectors?','Конституция дала Конгрессу право собирать налоги. Кому поручить таможни — служащим казначейства или сборщикам штатов?')
    label('ad_g2_constitution_option','Appoint Treasury officers','Назначить служащих казначейства')
    label('ad_v2_collectors','Keep state collectors','Сохранить сборщиков штатов')
    mark='set_country_flag = ad_g2_constitution_event_seen'
    treasury=buff('customs',('Treasury service','Служба казначейства'),'global_tax_modifier = 0.05 stability_cost_modifier = 0.05',3650)
    delegates=buff('deputies',('State collectors','Сборщики штатов'),'global_unrest = -0.5 global_tax_modifier = -0.03',3650)
    change(federal,mark,mark+' '+treasury+'\n    }\n    option = { name = ad_v2_collectors '+mark+' '+delegates)
    label('ad_g2_federal_act_desc','Constitute the federal executive in peacetime. This opens the legislative and Union agendas.','Учредите исполнительную власть республики в мирное время. Откроются федеральные законы и повестка Союза.')
    act('appeals',('Open circuit courts','Учредить выездные суды'),('Hear petitions under the Bill of Rights in the counties.','Разбирайте в округах жалобы на нарушение Билля о правах.'),flag('bill_of_rights_rewarded'),'stability = 1',80,buff('jury',('Federal juries','Федеральные присяжные'),'global_unrest = -0.5 advisor_cost = 0.03',3650))
    politics='decisions/ad_v12_programmes.txt'
    for side,title,stat,desc in [
        ('federalist',('Assumption of state debt','Принятие долгов штатов'),'interest = -0.25 global_unrest = 0.5',('Consolidate state debts for ten years. Rural taxpayers oppose the terms.','Объедините долги штатов на десять лет. Сельские налогоплательщики недовольны условиями.')),
        ('republican',('County government','Окружное самоуправление'),'global_tax_modifier = -0.04 global_unrest = -0.5',('Leave revenue in the counties for ten years to secure local support.','Оставьте часть сборов в округах на десять лет в обмен на поддержку жителей.'))]:
        k='ad_v12_'+side+'_program'
        label(k+'_desc',desc[0]+' Pay 75 ducats. The rival programme closes.',desc[1]+' Заплатите 75 дукатов. Противоположный курс закроется.')
        change(politics,'set_country_flag = '+k,'set_country_flag = '+k+' '+buff(side,title,stat,3650))
    act('mint',('Charter a federal mint','Учредить монетный двор'),('Use federal bonds to guarantee coin weights.','Обеспечьте вес монеты гарантиями казначейства.'),flag('v12_federalist_program'),flag('public_credit_rewarded')+' NOT = { num_of_loans = 3 }',125,buff('specie',('Uniform specie','Единая монета'),'inflation_reduction = 0.05',3650))
    act('land',('County land banks','Земельные банки округов'),('Lend against surveyed farms in registered districts.','Выдавайте ссуды под залог размежёванных ферм.'),flag('v12_republican_program'),'ad_v09_registered_3 = yes is_at_war = no',125,buff('homesteads',('Farm mortgages','Залог фермерских земель'),'development_cost = -0.03',3650))
    for k,en_text,ru_text in [
        ('college_fund','Endow the first colonial college for 75 ducats.','Выделите 75 дукатов на первый колониальный колледж.'),
        ('conscience_act','Guarantee dissenting congregations a charter for 50 ducats.','За 50 дукатов закрепите права религиозных общин.'),
        ('excise_settlement','Send assessors to the distillers and settle disputed bills for 75 ducats.','Отправьте оценщиков к винокурам и урегулируйте спорные начисления за 75 дукатов.')]:
        label('ad_v12_'+k+'_desc',en_text,ru_text)
    # Registration alone never counts as a completed project.
    state='decisions/ad_lab.txt'
    change(state,'ad_project_dc_done } has_country_flag = ad_federal_laws_rewarded','ad_project_dc_done } has_country_flag = ad_federal_district_rewarded')
    anchors=files['common/scripted_triggers/ad_v09_state_triggers.txt']
    anchors=re.findall(r'AND = \{ has_country_flag = ad_v09_anchor_(\w+) (owns_core_province = [^}]+)\}',anchors)[-50:]
    assert len(set(anchors))==50
    regions=dict(atlantic='me nh vt ma ri ct ny nj pa de md va nc sc ga fl',interior='oh in il mi wi mn ia mo nd sd ne ks ky tn wv al ms ar la ok tx',west='mt id wy co nm az ut nv wa or ca ak hi')
    assert set(' '.join(regions.values()).split())=={s for s,_ in anchors}
    for st,cores in anchors:
        k='ad_v09_anchor_'+st+'_register'
        name=en[k+'_title'].split(': ')[-1]
        local=ru[k+'_title'].split(': ')[-1]
        project='ad_project_'+st
        a=en[project+'_bonus']
        b=ru[project+'_bonus']
        label(k+'_title','Register '+name,'Регистрация штата — '+local)
        label(k+'_desc',f'Record the core districts to unlock {a}. Regional coordination requires continued control of all listed districts.',f'Внесите опорные округа в реестр для проекта «{b}». Для региональной программы нужно сохранять все указанные округа.')
        event=re.search(r'    '+project+r' = \{.*?id = american_destiny\.(\d+)',files[state],re.S)[1]
        # Only a valid local choice contributes. A lapsed grant cannot be counted.
        p='events/ad_lab.txt'
        for option in (0,1):
            marker=f'name = ad_lab_{event}_opt{option} '
            row=next(l for l in files[p].splitlines() if marker in l)
            assert 'set_country_flag = ad_project_network' in row
            change(p,row,row.replace('set_country_flag = ad_project_network',f'set_country_flag = ad_v2_integrated_{st} set_country_flag = ad_project_network'))
    for region,title,stat,goal in [
        ('atlantic',('Coastal customs union','Таможенный союз побережья'),'global_trade_power = 0.04',('Coordinate port dues','Согласуйте портовые сборы')),
        ('interior',('Inland freight compact','Договор о внутренних перевозках'),'production_efficiency = 0.04',('Finance grain depots','Создайте зерновые склады')),
        ('west',('Western post roads','Западные почтовые тракты'),'movement_speed = 0.05',('Link mountain post stations','Свяжите горные почтовые станции'))]:
        checks=' '.join('AND = { '+flag('v2_integrated_'+st)+' '+cores+' }' for st,cores in anchors if st in regions[region].split())
        act(region,title,(goal[0]+' across three integrated states in this region.',goal[1]+' в трёх интегрированных штатах региона.'),flag('project_network'),'calc_true_if = { amount = 3 '+checks+' }',120,buff(region+'_compact',title,stat,3650))
    # Separate communities by province; on conquest no recurring country payout remains.
    for i,(id,title,desc,condition,stat) in enumerate([
        ('harbour',('Atlantic arrivals','Прибытие через Атлантику'),('Open a mutual aid office in a minority port.','Откройте кассу взаимопомощи в порту с иной культурой.'),'has_port = yes '+market,'local_unrest = -1'),
        ('artisans',('Immigrant craft societies','Землячества ремесленников'),('Settle skilled workers in a second community with workshops.','Поддержите мастеров во второй общине с мастерскими.'),work,'local_production_efficiency = 0.1'),
        ('press',('Foreign-language newspapers','Пресса на языках общин'),('Endow a bilingual press in a third university town.','Откройте двуязычную типографию в третьей общине при университете.'),'has_building = university','local_development_cost = -0.05')]):
        cond='is_city = yes '+diverse+' NOT = { has_province_flag = ad_v2_host } '+condition
        k='ad_v2_'+id+'_centre'
        label(k,*title)
        pre=flag('melting_pot_rewarded')+(' '+flag('v2_'+['harbour','artisans'][i-1]+'_done') if i else '')
        allow='is_at_war = no '+count(1,cond)+' NOT = { has_country_modifier = ad_v2_intake }'
        effect='random_owned_province = { limit = { is_core = ROOT '+cond+' } set_province_flag = ad_v2_host add_base_'+['tax','production','tax'][i]+' = 1 '+bonus(k,stat,3650,'THIS').replace('THIS = { ','')[:-2]+' }'
        act(id,title,desc,pre,allow,90+30*i,effect+' '+buff('intake',('Resettlement expenses','Расходы на переселение'),'global_tax_modifier = -0.02',1095),cond)
    from pathlib import Path
    hearings=Path(__file__).with_name('hearings.txt').read_text().splitlines()
    assert {x.split('|')[0] for x in hearings}==set(' '.join(regions.values()).split())|{'dc'}
    for line in hearings:
        st,a,b=line.split('|')
        project='ad_project_'+st
        event=re.search(r'    '+project+r' = \{.*?id = american_destiny\.(\d+)',files[state],re.S)[1]
        label('ad_lab_'+event+'_desc',a+' Fund the project for ten years or a council for five.',b+' Выберите проект на десять лет или совет на пять.')
        cost=re.search(r'    '+project+r' = \{.*?add_treasury = -(\d+)',files[state],re.S)[1]
        label(project+'_desc',a+f' Appropriate {cost} ducats for a hearing.',b+f' Выделите {cost} дукатов по итогам слушаний.')
    # Constitutional confrontation and two post-emancipation settlements.
    crisis='events/ad_v04_events.txt'
    law='decisions/ad_v04_crisis.txt'
    change(law,'has_country_flag = ad_g2_federal_act_done\n            NOT = { has_country_flag = ad_v04_union_convention }','has_country_flag = ad_ext_federalist_debate_rewarded\n            NOT = { has_country_flag = ad_v04_union_convention }')
    label('ad_v04_union_d','Southern delegates threaten secession if Congress bars slavery from the territories. Northern abolitionists reject any agreement that leaves people in bondage. A truce buys time at the expense of federal authority.','Южные делегаты грозят выходом из Союза, если Конгресс запретит рабство на территориях. Аболиционисты Севера отвергают соглашение, сохраняющее неволю. Перемирие даст время ценой ослабления федеральной власти.')
    label('ad_v04_union_peace','Accept a truce and defer enforcement','Принять перемирие и отложить исполнение закона')
    label('ad_v04_union_crisis_choice','Reject the ultimatum and mobilise','Отклонить ультиматум и начать мобилизацию')
    change(crisis,'set_country_flag = ad_v04_union_resolved','set_country_flag = ad_v04_union_resolved set_country_flag = ad_v2_truce '+buff('delay',('Suspended enforcement','Отсрочка исполнения'),'global_autonomy = 0.04 diplomatic_reputation = -1',1825))
    change(law,'has_country_flag = ad_v04_union_resolved\n        }\n        allow = {','has_country_flag = ad_v04_union_resolved\n        }\n        allow = {\n            NOT = { has_country_modifier = ad_v2_delay }')
    change(crisis,'set_country_flag = ad_v04_union_crisis','set_country_flag = ad_v04_union_crisis add_stability = -1 add_war_exhaustion = 2')
    change(law,'clr_country_flag = ad_v04_union_crisis','clr_country_flag = ad_v04_union_crisis '+buff('mandate',('Union preserved','Союз сохранён'),'stability_cost_modifier = -0.1'))
    label('ad_v04_reconstruction_d','Freed families have petitioned Congress for schools and protection against coercive labour contracts. State judges demand jurisdiction. Which institution will receive the next appropriation?','Освобождённые семьи просят Конгресс о школах и защите от кабальных договоров. Суды штатов требуют передать дела им. Кому направить следующие ассигнования?')
    label('ad_v04_reconstruction_finish','Keep federal commissioners in the counties','Оставить в округах федеральных комиссаров')
    label('ad_v2_teachers','Build schools run by the communities','Открыть школы под управлением общин')
    change(crisis,'add_country_modifier = { name = ad_v04_reconstruction_b duration = 730 }','''add_country_modifier = { name = ad_v04_reconstruction_b duration = 730 }
        set_country_flag = ad_v2_commissioners
    }
    option = {
        name = ad_v2_teachers
        set_country_flag = ad_v04_reconstruction_completed
        set_country_flag = ad_v2_community_schools
        remove_country_modifier = ad_v04_reconstruction_a
        '''+buff('classrooms',('Freedmen’s schools','Школы освобождённых'),'advisor_cost = -0.05 global_tax_modifier = -0.02'))
    change(law,'set_country_flag = ad_v04_rights_act','set_country_flag = ad_v04_rights_act if = { limit = { has_country_flag = ad_v2_commissioners } add_prestige = 3 } else = { add_adm_power = 15 }')
    for line in '''migration_fund|80|Assist Irish associations in Manhattan or open a general relief office.|Поддержите ирландскую общину Манхэттена или откройте общую службу помощи.
migration_expand|120|Extend services to the existing Irish community.|Расширьте помощь существующей ирландской общине.
expedition_fund|100|Send guides inland. The expedition reports after 180 days.|Отправьте проводников в глубь страны. Отчёт придёт через 180 дней.
frontier_settlement|100|Supply a settlement along the surveyed route.|Снабдите поселение на изученном маршруте.
union_convention|100|Hear the states on slavery and the threat of secession.|Заслушайте штаты по вопросу рабства и угрозе раскола.
union_settlement|150|Restore the courts after two years of mobilisation.|Восстановите суды после двух лет мобилизации.
emancipation|100|End slavery. A negotiated truce delays enforcement for five years.|Отмените рабство. При перемирии исполнение откладывается на пять лет.
reconstruction|150|Fund two years of recovery before choosing a civil settlement.|Оплатите два года восстановления до выбора гражданской программы.
rights|75|Enforce equal protection through the reconstructed courts.|Обеспечьте равную защиту граждан в восстановленных судах.'''.splitlines():
        id,c,a,b=line.split('|')
        label('ad_v04_'+id+'_desc',a+' '+c+' ducats.',b+' '+c+' дукатов.')
    # Annual prepaid charters. One irreversible capital programme across all firms.
    p='decisions/ad_institutions.txt'
    for side,a,b in [('federal','Finance federal marshals for one year.','Оплатите год работы федеральных маршалов.'),('commercial','Standardise port charges for one year.','Установите единые портовые сборы на год.')]:
        label('ad_exp_law_'+side+'_adopt_desc',a+' 25 ducats. Replaces no active act.',b+' 25 дукатов. Дождитесь окончания действующего закона.')
    for n in (2,3):
        label(f'ad_exp_unlock_slots_{n}_desc',f'Invest {100*(n-1)} ducats to maintain up to {n} companies.',f'Вложите {100*(n-1)} дукатов. Лимит компаний вырастет до {n}.')
    change(p,'treasury = 400 stability = 1 has_country_flag = ad_exp_slots_2','treasury = 400 stability = 1 has_country_flag = ad_ext_industrial_standards_rewarded has_country_flag = ad_exp_slots_2')
    for i,(firm,goods,title,stat) in enumerate([
        ('fur','fur',('Fur trading posts','Меховые фактории'),'trade_steering = 0.05'),
        ('steel','iron',('Integrated steelworks','Металлургический комбинат'),'build_cost = -0.04'),
        ('ford','cloth',('Assembly workshops','Сборочные мастерские'),'production_efficiency = 0.04'),
        ('standard','naval_supplies',('Marine stores','Судовое снабжение'),'naval_maintenance_modifier = -0.05')]):
        k='ad_exp_company_'+firm
        c=40 if not i else 50
        label(k+'_charter_desc',f'Prepay {c} ducats for one year. The company needs a domestic supplier. No refund on closure.',f'Оплатите год работы вперёд за {c} дукатов. Нужен местный поставщик. При закрытии деньги не возвращаются.')
        act('invest_'+firm,title,('Choose a single strategic industry. A heavily indebted treasury suffers a credit squeeze instead of expansion.','Выберите одну стратегическую отрасль. При трёх займах и более вместо расширения наступит кредитный кризис.'),'has_country_modifier = '+k+' NOT = { has_country_flag = ad_v2_underwritten }',count(1,'trade_goods = '+goods),150,'set_country_flag = ad_v2_underwritten if = { limit = { num_of_loans = 3 } '+buff('squeeze',('Credit squeeze','Кредитный кризис'),'interest = 0.5 inflation_reduction = -0.05',1095)+' } else = { '+buff(firm+'_capital',title,stat,3650)+' }','trade_goods = '+goods)
    files['decisions/ad_v2_domestic.txt']='country_decisions = {\n'+''.join(acts)+'}\n'
