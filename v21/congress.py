"""Congress and sectional tension. Initial party flags remain historical choices."""
def apply(m):
    flag,setf,notf,act,event,mod=m.flag,m.setf,m.notf,m.act,m.event,m.mod
    has,put,move=m.has,m.put,m.move
    central=move('house',1)
    local=move('house',-1)
    settle=move('rift',-1)
    escalate='if = { limit = { '+notf('v04_union_resolved')+' } '+move('rift',1)+' }'
    middle=put('house',2)
    start='decisions/ad_g2_decisions.txt'
    politics='decisions/ad_v12_programmes.txt'
    congress='congress' not in m.off
    crisis='crisis' not in m.off
    if congress:
        m.after(start,'g2_federal_act_done',middle+' '+m.call(2100,730))
        for party,step in [('federalist',central),('republican',local)]:
            m.after(politics,'v12_'+party+'_program',step)
        m.after(politics,'v12_excise_settlement',middle+' '+settle)
        for id,move_to in [('federal',central),('commercial',local)]:
            p='decisions/ad_institutions.txt'
            mark='add_treasury = -25 add_country_modifier = { name = ad_exp_law_'+id
            m.change(p,mark,'add_treasury = -25 '+move_to+' add_country_modifier = { name = ad_exp_law_'+id)
        extreme='OR = { '+has('house',4)+' NOT = { '+has('house',1)+' } }'
        penalty=mod('impasse',('Constitutional deadlock','Конституционный тупик'),'global_unrest = 1 global_tax_modifier = -0.05')
        session='if = { limit = { '+extreme+' } '+penalty+' '+escalate+' }'
        central_bill=mod('post',('Federal mail contracts','Федеральная почта'),'movement_speed = 0.025 global_tax_modifier = -0.02')
        local_bill=mod('excise',('Local excise rebates','Возврат местных акцизов'),'state_maintenance_modifier = -0.025 global_tax_modifier = -0.03')
        event(2100,('The new Congress convenes','Новый созыв Конгресса'),
          ('Federal influence [Root.ad_21_house]/4. Sectional strain [Root.ad_21_rift]/4. Postmasters want national routes. County delegates demand a share of customs revenue. Either extreme at the opening of a session brings two years of obstruction.',
           'Влияние центра [Root.ad_21_house]/4. Напряжённость [Root.ad_21_rift]/4. Почтмейстеры требуют общих трактов, округа претендуют на часть пошлин. При 0 или 4 в начале сессии противники на два года блокируют работу палат.'),
          [(('Award federal contracts (+1)','Передать заказы центру (+1)'),central+' '+central_bill,''),
           (('Return the excise to counties (-1)','Вернуть акциз округам (-1)'),local+' '+local_bill,''),
           (('Broker a compromise for 40 ducats','Согласовать компромисс за 40 дукатов'),'add_treasury = -40 '+middle+' '+settle,'treasury = 40')],
          flag('g2_federal_act_done'),session+' '+m.call(2100,730))
        for id,title,desc,condition,stat in [
          ('bond',('Federal infrastructure bonds','Облигации на строительство'),('A federal majority can pool customs receipts for five years.','Федералистское большинство объединит сборы на пять лет.'),has('house',3)+' '+flag('public_credit_rewarded'),'build_time = -0.05 interest = 0.25'),
          ('compact',('County road compact','Дорожный договор округов'),('Three registered states can maintain roads under a local majority.','При перевесе республиканцев три зарегистрированных штата могут содержать дороги.'),'NOT = { '+has('house',2)+' } ad_v09_registered_3 = yes','movement_speed = 0.04 global_tax_modifier = -0.02')]:
            act(id,title,(desc[0]+' Costs 80. Consumes the majority.',desc[1]+' Цена 80. Большинство распадётся.'),flag('federal_laws_rewarded'),condition+' treasury = 80','add_treasury = -80 '+middle+' '+mod(id,title,stat,1825))
        m.label('ad_v12_federalist_program_desc','Found the Federalist caucus for 75 ducats. Future sessions can overturn its majority.','Создайте фракцию федералистов за 75 дукатов. Следующие созывы могут лишить её большинства.')
        m.label('ad_v12_republican_program_desc','Organise the Republican caucus for 75 ducats. Future sessions may return power to the centre.','Организуйте республиканцев за 75 дукатов. Следующие созывы могут вернуть власть центру.')
    m.after(start,'g2_federal_act_done',put('rift',0))
    if not crisis:return
    for key in ['northwest_ordinance','early_industry','ext_federalist_debate']:
        m.mission(key,escalate)
    p='decisions/ad_v04_crisis.txt'
    e='events/ad_v04_events.txt'
    m.after(p,'v04_union_convention','if = { limit = { '+has('rift',3)+' } '+setf('21_break')+' }')
    mark='name = ad_v04_union_peace'
    m.change(e,mark,mark+' trigger = { '+notf('21_break')+' }')
    m.label('ad_v04_union_d','Northern workshops demand protective duties. Southern plantation owners threaten secession over slavery in the territories. At strain 3 or 4 the truce requires prior mediation.','Северные мастерские требуют защитных тарифов. Южные плантаторы грозят отделением из-за рабства на территориях. При напряжённости 3 или 4 для перемирия нужно посредничество до съезда.')
    act('mediation',('Broker a Senate settlement','Посредничество в Сенате'),('Spend 90 before the convention. Two points of tension subside, but the dispute over slavery remains.','До съезда потратьте 90 дукатов. Напряжённость снизится на два пункта, спор о рабстве сохранится.'),flag('g2_federal_act_done')+' '+notf('v04_union_convention'),has('rift',2)+' treasury = 90 is_at_war = no','add_treasury = -90 '+settle+' '+settle+' '+middle)
    m.after(e,'v04_union_crisis',m.call(2110,30))
    event(2110,('The arsenals are divided','Раскол в арсеналах'),('State militias demand control of the armouries. Regular officers ask Congress to pay for a national mobilisation.','Ополчения штатов требуют передать им арсеналы. Кадровые офицеры просят Конгресс оплатить общую мобилизацию.'),[
      (('Pay regulars 120 ducats','Выделить регулярным частям 120 дукатов'),'add_treasury = -120 '+central+' '+mod('regulars',('Federal mobilisation','Федеральная мобилизация'),'land_maintenance_modifier = 0.1 land_morale = 0.03',1095),'treasury = 120'),
      (('Call out the state guards','Созвать гвардию штатов'),local+' add_war_exhaustion = 1 '+mod('guard',('Militia levy','Сбор ополчений'),'global_tax_modifier = -0.07 manpower_recovery_speed = -0.05',1095),'')],flag('v04_union_crisis'))
    m.after(p,'v04_emancipation_act',put('rift',0))
    # The original schools/commissioners choice leads to different readmission terms.
    for key in ['v2_community_schools','v2_commissioners']:
        m.after(e,key,m.call(2111,1095))
    event(2111,('Readmission hearings','Слушания о возвращении штатов'),('Freed families contest exclusion from county rolls. Congress can insist on federal registration or rely on community schools to record claims.','Освобождённые семьи оспаривают исключение из окружных списков. Конгресс может поручить регистрацию федеральным служащим или школам общин.'),[
      (('Dispatch commissioners','Направить комиссаров'),setf('21_rolls')+' '+central+' '+mod('clerks',('Registration service','Служба регистрации'),'global_tax_modifier = -0.03',3650),flag('v2_commissioners')),
      (('Register through schools','Провести регистрацию через школы'),setf('21_rolls')+' '+local+' '+mod('schools',('School registers','Школьные реестры'),'advisor_cost = 0.03',3650),flag('v2_community_schools'))],flag('v04_reconstruction_completed')+' '+notf('21_rolls'))
    m.change(p,'has_country_flag = ad_v04_reconstruction_completed\n        }','has_country_flag = ad_v04_reconstruction_completed\n            has_country_flag = ad_21_rolls\n        }')
    m.label('ad_v04_rights_desc','After three years of readmission hearings, protect equal rights for 75 ducats.','Спустя три года после выбора курса реконструкции закрепите равноправие за 75 дукатов.')

def sessions(m):
    if 'congress' in m.off:return
    # Rotate business instead of awarding the same economic act every two years.
    for i,s in enumerate(m.events21):
        if '    id = american_destiny.2100\n' in s:
            m.events21[i]=s.replace(m.call(2100,730),m.call(2101,730))
    def step(n):return m.move('house',n)
    def option(a,b,x,test=''):return ((a,b),x,test)
    check=m.has
    pressure='if = { limit = { OR = { '+check('house',4)+' NOT = { '+check('house',1)+' } } } add_country_modifier = { name = ad_21_impasse duration = 730 } if = { limit = { '+m.notf('v04_union_resolved')+' } '+m.move('rift',1)+' } }'
    m.event(2101,('Who pays for the customs service?','Кто платит за таможню?'),('Importers want uniform tariffs. Inland districts threaten to withhold their share unless Congress audits the collectors.','Импортёры требуют единых пошлин. Внутренние округа грозят задержать платежи, пока Конгресс не проверит сборщиков.'),[
      option('Appoint a federal inspector','Назначить федерального ревизора',step(1)+' '+m.mod('inspector',('Customs inspection','Таможенная ревизия'),'interest = -0.05 global_tax_modifier = -0.015')),
      option('Leave collection to port councils','Передать сбор портовым советам',step(-1)+' '+m.mod('tolls',('Port councils','Портовые советы'),'trade_steering = 0.015 state_maintenance_modifier = 0.03')),
      option('Publish a joint report','Опубликовать общий отчёт',m.put('house',2)+' '+m.move('rift',-1),m.flag('coordinate_done'))],m.flag('g2_federal_act_done'),pressure+' '+m.call(2102,730))
    m.event(2102,('A petition from the counties','Петиция округов'),('The counties dispute recruitment quotas. Local command satisfies governors but makes a general muster harder.','Округа оспаривают нормы набора. Местное командование устроит губернаторов, но затруднит общий сбор.'),[
      option('Maintain the national roll','Сохранить федеральный список',step(1)+' '+m.mod('roll',('Federal muster','Общий сбор'),'land_maintenance_modifier = 0.03 army_tradition = 0.15')),
      option('Let governors set the quotas','Разрешить губернаторам назначать квоты',step(-1)+' '+m.mod('quota',('County quotas','Окружные квоты'),'manpower_recovery_speed = -0.03 improve_relation_modifier = 0.04')),
      option('Hear appeals before a jury','Передать жалобы присяжным',m.put('house',2)+' '+m.move('rift',-1),m.flag('v2_appeals_done'))],m.flag('g2_federal_act_done'),pressure+' '+m.call(2100,730))
    for n,(a,b) in enumerate([('County veto','Вето округов'),('Republican majority','Большинство республиканцев'),('Divided chambers','Равновесие палат'),('Federalist majority','Большинство федералистов'),('Executive overreach','Превышение полномочий')]):
        cond=(check('house',n) if n else '')+' NOT = { '+check('house',n+1)+' }'
        m.act('caucus_'+str(n),(f'Congress {n}/4 — '+a,f'Конгресс {n}/4 — '+b),('Call an early conference for 60 ducats. Influence returns to 2, tension falls by one. Available once every five years when divided or under strain.','За 60 дукатов созовите конференцию. Влияние вернётся к 2, напряжённость уменьшится на один пункт. Доступно раз в пять лет при перевесе или напряжённости.'),m.flag('g2_federal_act_done')+' '+cond,'treasury = 60 is_at_war = no NOT = { has_country_modifier = ad_21_conference } '+(check('rift',1) if n==2 else ''),'add_treasury = -60 '+m.put('house',2)+' '+m.move('rift',-1)+' '+m.mod('conference',('Joint conference','Совместная конференция'),'global_tax_modifier = -0.01',1825),repeat=True)
