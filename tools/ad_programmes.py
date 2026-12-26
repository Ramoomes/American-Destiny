from ad_content import decision,event

def institutions(files,lang):
    from pathlib import Path
    base=Path('prototype/g2-lab-v05-companies')
    loc='localisation' if lang=='EN' else 'geks-source'
    for source,target in [('decisions/ad_lab_laws_companies.txt','decisions/ad_institutions.txt'),
                          ('common/event_modifiers/ad_lab_modifiers.txt','common/event_modifiers/ad_institutions.txt'),
                          (loc+'/ad_lab_l_english.yml','localisation/ad_institutions_l_english.yml')]:
        s=(base/source).read_text(encoding='utf8')
        if source.startswith('decisions'):
            # Do not let tariff and charter decisions bypass the respective missions.
            a,b=s.split('    ad_exp_unlock_slots_2 =')
            s=a.replace('tag = USA','tag = USA ai = no has_country_flag = ad_federal_laws_rewarded')+'    ad_exp_unlock_slots_2 ='+b.replace('tag = USA','tag = USA ai = no has_country_flag = ad_corporate_charters_rewarded')
            s=s.replace('any_owned_province = { trade_goods','any_owned_province = { is_core = ROOT is_city = yes trade_goods')
        files[target]=s

def programmes(c):
    def fund(key,title,desc,requires,gate,cost,effect):
        decision(c,'ad_'+key,title,(desc[0]+f' Cost: {cost} ducats.',desc[1]+f' Расход — {cost} дукатов.'),
                 ' '.join('has_country_flag = ad_'+x for x in requires.split()),f'treasury = {cost} '+gate,
                 f'add_treasury = -{cost} '+effect)
    def timed(key,body,en,ru,days=1825):
        c.modifier('ad_'+key,body,en,ru)
        return f'add_country_modifier = {{ name = ad_{key} duration = {days} }}'
    # One legislative appropriation, policy-specific eligibility.
    for key,flag,title,desc,bonus in [
      ('circuit','federalist',('Federal circuit courts','Федеральные выездные суды'),
       ('Send judges to hear appeals in distant counties.','Направить судей для рассмотрения апелляций в дальних округах.'),'state_maintenance_modifier = -0.05'),
      ('county','republican',('County assemblies','Собрания округов'),
       ('Let local assemblies hear tax petitions.','Передать местным собраниям жалобы по налогам.'),'global_unrest = -0.5')]:
        fund(key,title,desc,'v12_'+flag+'_program federal_laws_rewarded','stability = 1 NOT = { has_country_flag = ad_appropriated }',60,
             'set_country_flag = ad_appropriated '+timed(key+'_term',bonus,*title))
    fund('inspection',('Inspect the charter books','Проверка корпоративных счетов'),
        ('Inspect an active charter and train treasury clerks.','Проверить действующую хартию и обучить служащих казначейства.'),
        'exp_slots_2','OR = { '+' '.join('has_country_modifier = ad_exp_company_'+n for n in ('fur','steel','ford','standard'))+' }',30,'add_adm_power = 15')
    for num,key,p,title,desc,prior in [
      (21,'german',955,('German workshops','Немецкие мастерские'),('Families seek space for workshops near Philadelphia.','Семьи переселенцев ищут место для мастерских у Филадельфии.'),'v04_migration_centre_created'),
      (22,'pacific',868,('Pacific arrivals','Переселенцы на Тихом океане'),('Chinese merchants need warehouses and interpreters on the Pacific coast.','Китайским торговцам на тихоокеанском побережье нужны склады и переводчики.'),'german_done')]:
        c.modifier('ad_'+key+'_centre','local_production_efficiency = 0.10' if num==21 else 'province_trade_power_modifier = 0.10',*title)
        call=event(c,num,title,desc,[
          ('Lease premises to the community','Передать общине помещения',f'trigger = {{ tag = USA owns_core_province = {p} }} {p} = {{ add_province_modifier = {{ name = ad_{key}_centre duration = 3650 }} set_province_flag = ad_{key}_centre }}'),
          ('Train interpreters instead','Открыть школу переводчиков','if = { limit = { tag = USA } add_dip_power = 15 }')])
        fund(key,title,desc,prior+' migration_centres_rewarded',f'owns_core_province = {p} {p} = {{ development = 8 }}',60,call)
    fund('survey',('Survey the Oregon route','Съёмка Орегонского пути'),
        ('Map the approaches after a successful expedition.','После удачной экспедиции нанести на карту подступы к Орегону.'),
        'v04_expedition_completed western_expeditions_rewarded','owns_core_province = 872',45,
        '872 = { add_province_modifier = { name = ad_route_depot duration = 1825 } }')
    c.modifier('ad_route_depot','local_defensiveness = 0.10','Survey depots','Базы землемеров')
    fund('boundary',('Implement the boundary accord','Исполнение пограничного соглашения'),
        ('Register existing land titles without changing borders.','Внести в реестр существующие права на землю без изменения границ.'),
        'survey_done ext_oregon_boundary_rewarded',' '.join('owns_core_province = '+str(i) for i in (872,2481,2482,2483)),50,'add_dip_power = 20')
    fund('mediation',('Union mediation','Посредничество в конфликте Союза'),
        ('Fund negotiations during the crisis. A settlement still requires a separate vote.','Оплатить переговоры в кризис. Для урегулирования потребуется отдельное голосование.'),
        'v04_union_crisis','NOT = { has_country_flag = ad_v04_union_resolved }',65,
        timed('mediators','global_unrest = -0.5','Union mediators','Посредники Союза',730))
    fund('freedmen',('Legal aid after emancipation','Правовая помощь после эмансипации'),
        ('Document labour contracts and protect family claims.','Оформить трудовые договоры и защитить имущественные права семей.'),
        'v04_emancipation_act','stability = 0',80,timed('legal_aid','global_unrest = -0.5','Legal assistance','Юридическая помощь',1095))
    fund('schools',('Rebuild public schools','Восстановление школ'),
        ('Reopen schools after reconstruction.','Возобновить занятия после реконструкции.'),
        'freedmen_done v04_reconstruction_completed','stability = 1',100,'add_adm_power = 25')
    credit(c)
    choices=[]
    for i,(en,ru,body) in enumerate([('Public works','Общественные работы','build_cost = -0.05'),
       ('Research fellowships','Научные стипендии','advisor_cost = -0.05'),('Reserve training','Подготовка резервистов','manpower_recovery_speed = 0.05')]):
        choices.append((en,ru,timed('priority_'+str(i),body,en,ru,3650)))
    title=('A decade of federal investment','Десятилетняя программа вложений')
    desc=('Choose a single priority for the next ten years.','Выберите одно направление на ближайшие десять лет.')
    fund('priority',title,desc,'public_education_rewarded mobilization_rewarded','total_development = 500 stability = 1',150,event(c,23,title,desc,choices))

def credit(c):
    # One principal, one bilateral offer, no interest or automatic debt collection.
    lender='exists = USA USA = { has_country_flag = ad_paris_offer_done NOT = { has_country_flag = ad_disbursed } treasury = 400 alliance_with = FRA is_at_war = no }'
    repay='tag = FRA exists = USA treasury = 200 has_country_flag = ad_paris_due USA = { has_country_flag = ad_receivable }'
    settle='clr_country_flag = ad_paris_due USA = { clr_country_flag = ad_receivable }'
    event(c,25,('The Paris note matures','Срок платежа по парижскому займу'),
          ('Repay 100 ducats or default. Default closes the account.','Вернуть 100 дукатов или объявить дефолт. Дефолт закрывает счёт.'),[
          ('Repay principal','Вернуть основную сумму','trigger = { '+repay+' } '+settle+' add_treasury = -100 USA = { add_treasury = 100 set_country_flag = ad_repaid } ai_chance = { factor = 9 }'),
          ('Write off the note','Списать обязательство','if = { limit = { has_country_flag = ad_paris_due } clr_country_flag = ad_paris_due add_prestige = -5 if = { limit = { exists = USA } USA = { clr_country_flag = ad_receivable } } } ai_chance = { factor = 1 }')])
    call=event(c,24,('A note from Washington','Предложение из Вашингтона'),
          ('Borrow 100 ducats for two years without interest?','Принять беспроцентный заём в 100 дукатов на два года?'),[
          ('Accept the loan','Принять заём','trigger = { tag = FRA is_at_war = no '+lender+' } USA = { add_treasury = -100 set_country_flag = ad_disbursed set_country_flag = ad_receivable } add_treasury = 100 set_country_flag = ad_paris_due country_event = { id = american_destiny.25 days = 730 }'),
          ('Decline','Отказаться','')])
    decision(c,'ad_paris_offer',('Offer France a loan','Предложить Франции заём'),
        ('One offer of 100 ducats. Repayment after two years is not guaranteed.','Одно предложение на 100 дукатов. Возврат через два года не гарантирован.'),
        'has_country_flag = ad_recognition_rewarded','exists = FRA alliance_with = FRA treasury = 400 FRA = { is_at_war = no }','FRA = { '+call+' }')
    decision(c,'ad_close_note',('Close a lost receivable','Списать утраченный долг'),
        ('If France ceases to exist, close the account without compensation.','При исчезновении Франции закрыть счёт без компенсации.'),
        'has_country_flag = ad_receivable','NOT = { exists = FRA }','clr_country_flag = ad_receivable')
