"""Single-use bilateral offers. Payment requires fresh consent."""
DEALS=[
 ('louisiana',893,350,'Lower Mississippi','Низовья Миссисипи','River merchants want secure passage to the Gulf.','Купцам нужен надёжный выход из Миссисипи в залив.'),
 ('florida',926,275,'Florida station','Пост во Флориде','Coastal pilots request a supply station.','Лоцманы просят пункт снабжения у побережья.'),
 ('oregon',872,325,'Oregon landing','Пристань в Орегоне','Both sides seek access to the Columbia trade.','Обе стороны стремятся к торговле на Колумбии.'),
 ('alaska',978,250,'Alaskan fisheries','Промыслы Аляски','Fishing crews petition for a northern base before winter.','Рыбаки просят северную базу до наступления зимы.')]
def apply(files,label,safe):
    decisions=[]
    events=[]
    def offer(k,id,pre,allow,send,checks,transfer,close,hint='',weight=15):
        decisions.append(f'''    {k} = {{
        potential = {{ tag = USA ai = no {pre} NOT = {{ has_country_flag = {k}_asked }} }}
        {hint}
        allow = {{ {allow} }}
        effect = {{ set_country_flag = {k}_asked set_country_flag = {k}_pending {send} }}
        ai_will_do = {{ factor = 0 }}
    }}
''')
        clear=f'if = {{ limit = {{ exists = USA USA = {{ has_country_flag = {k}_pending }} }} USA = {{ clr_country_flag = {k}_pending {close} }} }}'
        events.append(f'''country_event = {{
    id = american_destiny.{id}
    title = {k}_title
    desc = {k}_desc
    is_triggered_only = yes
    option = {{
        name = {k}_yes
        trigger = {{ {checks} }}
        if = {{ limit = {{ {checks} }} {transfer} }}
        {clear}
        ai_chance = {{ factor = {weight} }}
    }}
    option = {{ name = ad_v2_refuse {clear} ai_chance = {{ factor = 50 }} }}
}}
''')
    label('ad_v2_refuse','Decline the offer','Отклонить предложение')
    if not safe:
        for n,(region,p,price,a,b,ea,eb) in enumerate(DEALS,2010):
            k='ad_v2_purchase_'+region
            label(k+'_title','Negotiations — '+a,'Переговоры — '+b)
            label(k+'_desc',ea+f' The United States offers {price} ducats for district {p} alone. No cores are granted.',eb+f' США предлагают {price} дукатов за одну провинцию ({p}). Национализация оплачивается отдельно.')
            label(k+'_yes',f'Cede the district for {price} ducats',f'Уступить провинцию за {price} дукатов')
            valid='is_city = yes is_capital = no NOT = { development = 25 }'
            seller='is_at_war = no is_subject = no NOT = { tag = USA }'
            buyer=f'is_at_war = no is_subject = no treasury = {price} NOT = {{ num_of_loans = 2 }}'
            checks=f'exists = USA {seller} owns = {p} {p} = {{ {valid} }} USA = {{ {buyer} has_country_flag = {k}_pending NOT = {{ has_country_flag = {k}_paid }} }}'
            transfer=f'USA = {{ add_treasury = -{price} set_country_flag = {k}_paid }} add_treasury = {price} {p} = {{ secede_province = USA }}'
            offer(k,n,'has_country_flag = ad_western_expeditions_rewarded',buyer+f' {p} = {{ {valid} owner = {{ {seller} }} }}',f'{p} = {{ owner = {{ country_event = {{ id = american_destiny.{n} }} }} }}',checks,transfer,'',f'provinces_to_highlight = {{ province_id = {p} NOT = {{ owned_by = ROOT }} }}')
    k='ad_v2_relief'
    label(k+'_title','An allied relief convoy','Конвой помощи союзнику')
    label(k+'_desc','Washington offers 250 ducats in relief. A current ally is chosen by lot. Acceptance uses the same appropriation as the bilateral offers.','Вашингтон предлагает помощь в 250 дукатов. Получатель выбирается случайно из действующих союзников. При согласии общий лимит двусторонней помощи будет исчерпан.')
    label(k+'_yes','Receive the supplies','Принять поставку')
    pending='has_country_flag = ad_v09_support_pending'
    done='has_country_flag = ad_v09_support_done'
    checks=f'exists = USA alliance_with = USA USA = {{ {pending} has_country_flag = ad_v2_relief_pending NOT = {{ {done} }} treasury = 500 }}'
    offer(k,2020,f'has_country_flag = ad_strategic_partnerships_rewarded NOT = {{ {pending} }} NOT = {{ {done} }}','treasury = 500 num_of_allies = 1','set_country_flag = ad_v09_support_pending random_country = { limit = { alliance_with = USA } country_event = { id = american_destiny.2020 } }',checks,'USA = { add_treasury = -250 set_country_flag = ad_v09_support_done } add_treasury = 250','clr_country_flag = ad_v09_support_pending',weight=95)
    p='decisions/ad_v09_diplomacy.txt'
    files[p]=files[p].replace('clr_country_flag = ad_v09_support_pending','clr_country_flag = ad_v2_relief_pending clr_country_flag = ad_v09_support_pending')
    files['decisions/ad_v2_external.txt']='country_decisions = {\n'+''.join(decisions)+'}\n'
    files['events/ad_v2_external.txt']='namespace = american_destiny\n'+''.join(events)
    p='events/ad_lab.txt'
    for opt in ('24','25'):
        line=next(l for l in files[p].splitlines() if 'name = ad_lab_'+opt+'_opt0 ' in l)
        start=line.index('trigger = { ')+12
        end=line.index(' } USA = { add_treasury' if opt=='24' else ' } clr_country_flag')
        cond=line[start:end]
        tail=line[end+3:]
        effects=tail.split(' ai_chance')[0] if opt=='25' else tail[:-2]
        replaced=line[:end+3]+'if = { limit = { '+cond+' } '+effects+' }'+(' ai_chance = { factor = 9 }' if opt=='25' else '')+' }'
        files[p]=files[p].replace(line,replaced)
    files[p]=files[p].replace('set_country_flag = ad_receivable','set_country_flag = ad_receivable country_event = { id = american_destiny.2021 days = 820 }')
    label('ad_v2_close_title','Audit of the Paris account','Проверка парижского счёта')
    label('ad_v2_close_desc','The grace period has expired without a matching settlement. Cancel the claim without compensation.','Льготный срок истёк. Платёж не подтверждён. Спишите непогашенное требование без компенсации.')
    label('ad_v2_close_option','Close both ledgers','Закрыть обе записи')
    files['events/ad_v2_external.txt']+='''country_event = {
    id = american_destiny.2021
    title = ad_v2_close_title
    desc = ad_v2_close_desc
    is_triggered_only = yes
    trigger = { has_country_flag = ad_receivable }
    option = {
        name = ad_v2_close_option
        clr_country_flag = ad_receivable
        if = { limit = { exists = FRA } FRA = { clr_country_flag = ad_paris_due } }
    }
}
'''
