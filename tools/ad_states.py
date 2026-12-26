"""Profiles from research/G1-B/STATES_REFERENCE.csv, no inferred trade goods."""
import csv
from ad_content import data,event,decision

# cost, trigger in target province, effect
MARKET='OR = { has_building = marketplace has_building = trade_depot has_building = stock_exchange }'
SECTORS={
 'market':(40,MARKET,'province_trade_power_modifier = 0.15'),
 'mill':(35,'base_production = 3','local_production_efficiency = 0.15'),
 'forge':(45,'base_production = 4','local_production_efficiency = 0.20'),
 'farm':(30,'base_production = 2','local_development_cost = -0.05'),
 'ranch':(30,'base_manpower = 2','local_manpower_modifier = 0.15'),
 'yard':(35,'base_production = 3','local_tax_modifier = 0.15'),
 'assay':(25,'development = 6','local_tax_modifier = 0.10'),
 'civic':(75,'development = 15','local_tax_modifier = 0.15')}
def states(c):
    registry={x['postal']:x for x in data('state-anchors-v03')['states']}
    with open('data/ad_projects.psv',encoding='utf8') as f:
        profiles=list(csv.reader(f,delimiter='|'))[1:]
    assert len(profiles)==51 and {p[0] for p in profiles}==set(registry)|{'DC'}
    c.modifier('ad_local_council','local_unrest = -1','Elected local council','Выборный местный совет')
    for postal,sector,en,ru in profiles:
        dc=postal=='DC'
        s=registry.get(postal,dict(name='Federal District',name_ru='Федеральный округ',anchor_ids=[]))
        scope='capital_scope' if dc else str(s['anchor_ids'][0])
        # Stable event IDs independent of profile order.
        num=100+(ord(postal[0])-65)*26+ord(postal[1])-65
        k='ad_project_'+postal.lower()
        cost,condition,bonus=SECTORS[sector]
        registration='ad_federal_laws_rewarded' if dc else 'ad_v09_anchor_'+postal.lower()
        cores=' '.join(f'owns_core_province = {p}' for p in s['anchor_ids'])
        gate=f'{cores} {scope} = {{ continent = north_america is_core = ROOT {condition} }}' if dc else f'{cores} {scope} = {{ is_city = yes {condition} }}'
        title=(s['name']+' — '+en,s['name_ru']+' — '+ru)
        c.modifier(k+'_bonus',bonus,en,ru)
        def apply(mod,days):
            return f'trigger = {{ tag = USA {gate} }} {scope} = {{ add_province_modifier = {{ name = {mod} duration = {days} }} }} set_country_flag = ad_project_network'
        options=[(en,ru,apply(k+'_bonus',3650)),('Fund a local council','Создать местный совет',apply('ad_local_council',5475 if sector=='assay' else 1825)),
                 ('Close the commission without a grant','Закрыть комиссию без субсидии','trigger = { NOT = { AND = { tag = USA '+gate+' } } }')]
        call=event(c,num,title,('The appropriation has passed. Invest in '+en.lower()+' for ten years or give residents a voice in local disputes.',
            'Средства выделены. Можно поддержать проект «'+ru+'» на десять лет или поручить урегулирование споров местному совету.'),options)
        place=('the current capital','текущая столица') if dc else (f'pilot province {scope}',f'опорная провинция {scope}')
        decision(c,k,title,(f'One grant of {cost} ducats. Target — {place[0]}. Opens federal coordination.',f'Разовый взнос {cost} дукатов. Цель — {place[1]}. Открывает федеральную координацию.'),
          'has_country_flag = '+registration,f'treasury = {cost} {gate}',f'add_treasury = -{cost} {call}')
    decision(c,'ad_coordinate',('Federal coordination','Федеральная координация'),
        ('Publish the first regional accounts for 25 ducats.','Опубликовать первые региональные отчёты за 25 дукатов.'),
        'has_country_flag = ad_project_network','treasury = 25 stability = 1','add_treasury = -25 add_adm_power = 10')
