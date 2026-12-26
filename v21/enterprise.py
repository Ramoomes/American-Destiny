"""Investment survives as knowledge. Operating advantages require a paid charter."""
def apply(m):
    if 'enterprise' in m.off:return
    p='decisions/ad_institutions.txt'
    delay=m.mod('receivership',('Bank supervision','Банковский надзор'),'interest = 0.25',730)
    for i,(firm,good,sector,rate,stat,story,story_ru) in enumerate([
      ('fur','fur','hudson',40,'trade_steering = 0.025','Merchants have advanced supplies on the next trapping season. Falling auction prices expose their debts.','Купцы выдали авансы на следующий пушной сезон. Цены на торгах упали, кредиторы требуют расчёта.'),
      ('steel','iron','lakes',50,'ship_cost = -0.025','The furnaces were rebuilt on credit. Buyers now demand smaller batches than the works can profitably supply.','Печи перестроили в кредит. Покупатели заказывают слишком малые партии для рентабельной работы.'),
      ('ford','cloth','sound',50,'build_time = -0.03','A stoppage in the supply of cloth has exposed the risks of uniform batch contracts.','Задержка ткани показала уязвимость серийных заказов.'),
      ('standard','naval_supplies','delta',50,'naval_maintenance_modifier = -0.025','A carrier has cornered the barrel market. Creditors refuse to renew advances on naval stores.','Перевозчик скупил бочки. Кредиторы отказываются продлить авансы под флотские припасы.')]):
        k='ad_exp_company_'+firm
        live='has_country_modifier = '+k
        supply='is_core = ROOT is_city = yes trade_goods = '+good
        supplier='any_owned_province = { '+supply+' }'
        linked='ad_21_live_'+sector+' = yes' if 'states' not in m.off else m.flag('project_network')
        name=(m.en[k+'_charter_title'],m.ru[k+'_charter_title'])
        effect=m.mod('works_'+firm,(name[0]+' — branch offices',name[1]+' — филиалы'),stat,365)
        upgrade='21_scale_'+firm+'_done'
        service='if = { limit = { '+m.flag(upgrade)+' NOT = { num_of_loans = 3 } } '+effect+' }'
        mark='add_country_modifier = { name = '+k+' duration = 365 }'
        audit='if = { limit = { '+m.notf('21_audit_'+firm)+' } '+m.setf('21_audit_'+firm)+' '+m.call(2400+i,270)+' }'
        m.change(p,mark,mark+' '+audit+' '+service)
        cancel='remove_country_modifier = '+k+'\n'
        m.change(p,cancel,cancel+'            remove_country_modifier = ad_21_works_'+firm+'\n')
        m.act('scale_'+firm,('Expand '+name[0],'Расширить '+name[1]),('Finance a second production site for 110 ducats. A connected corridor can substitute for a second supplier. The advantage starts on the next annual charter.', 'Вложите 110 дукатов во вторую площадку. Действующий маршрут заменяет второго поставщика. Эффект начнётся со следующей годовой хартии.'),live+' '+m.flag('early_industry_rewarded'),'treasury = 110 NOT = { num_of_loans = 3 } '+supplier+' OR = { '+linked+' '+m.count(2,'trade_goods = '+good)+' }','add_treasury = -110','owned_by = ROOT '+supply)
        close='remove_country_modifier = '+k+' remove_country_modifier = ad_21_works_'+firm+' add_country_modifier = { name = '+k+'_cooldown duration = 365 }'
        crisis='OR = { num_of_loans = 3 NOT = { '+supplier+' } }'
        m.event(2400+i,('Receivers at '+name[0],'Внешнее управление — '+name[1]),(story+' Pay 70 for supervised restructuring or liquidate without refund.',story_ru+' Заплатите 70 за реструктуризацию под надзором или закройте предприятие без возврата вложений.'),[
          (('Restructure the liabilities','Пересмотреть обязательства'),'if = { limit = { treasury = 70 '+live+' } add_treasury = -70 '+delay+' remove_country_modifier = ad_21_works_'+firm+' }','treasury = 70 '+live+' '+supplier),
          (('Liquidate and suspend the charter','Ликвидировать и приостановить хартию'),'if = { limit = { '+live+' } '+close+' }','')],live+' '+crisis)
        # Audit each annual charter. Cancellation prevents re-entry for longer than the delay.
        m.files[p]=m.files[p].replace(audit,m.call(2400+i,270))
        m.label(k+'_charter_desc',f'Annual prepaid dues: {rate}. On day 270, three loans or a lost supplier can force restructuring. No automatic renewal.',f'Годовая предоплата — {rate}. На 270-й день три займа или потеря поставщика грозят внешним управлением. Продление вручную.')
