"""One US declaration, different terms for the two negotiating principals."""
from conflict import *

def terms():
    only='ADS = { NOT = { any_owned_province = { NOT = { AND = { '+DISTRICT+' is_core = USA controlled_by = USA } } } } }'
    home=any_of([province(p,'owned_by = ADS controlled_by = ADS is_capital = yes') for p in IDS])
    # No transfer of third-country land. No inheritance of subjects or armies.
    restore=' '.join(guard(province(p,'owned_by = ADS'),province(p,'cede_province = USA')) for p in IDS)
    restore+=' ad_12_recover = yes'
    out=[]
    for key,who,other,cost,test,act,en,ru,desc,detail in [
     ('union','USA','ADS',70,only,restore,
      'Restore the Union','Восстановить Союз','Occupy every Confederate holding. All must be Union core districts.','Займите все владения Конфедерации. Каждое должно быть округом с ядром США.'),
     ('independence','ADS','USA',60,home,'USA = { set_country_flag = ad_g10_partition } set_country_flag = ad_12_recognised',
      'Confederate independence','Независимость Конфедерации','Retain the Confederate capital and force recognition.','Удержите столицу Конфедерации и добейтесь признания.')]:
        k='ad_12_'+key
        pair=f'tag = {who} is_subject = no FROM = {{ tag = {other} is_subject = no }} USA = {{ {OPEN} }}'
        victory=f'war_score_against = {{ who = {other} value = {cost} }} '+test
        # Score belongs to proposal time. Ownership and participant checks survive peace teardown.
        out.append(f'''{k} = {{
 category = 6 requires_is_allowed = yes
 warscore_cost = {{ no_provinces = {cost} }} warscore_cap = {cost}
 is_visible = {{ {pair} }}
 is_allowed = {{ {pair} {victory} }}
 effect = {{ {guard(pair+' '+test,act)} }}
 ai_weight = {{ export_to_variable = {{ variable_name = ai_value value = {cost} }} }}
}}''')
        for prefix in ('','CB_ALLOWED_','PEACE_'):label(prefix+k,en,ru)
        label(k+'_desc',desc,detail)
    label(CB,'Restoration of the Union','Восстановление Союза')
    label('ad_12_war','War of Secession','Война за отделение')
    label('ad_12_core','Recover a district','Вернуть округ')
    for key in (CB,'ad_12_core'):
        label(key+'_desc','Control the contested Union district.','Установите контроль над спорным округом Союза.')
    return {'common/cb_types/ad_12.txt':f'{CB} = {{ is_triggered_only = yes months = 24 war_goal = ad_12_core allowed_provinces = {{ {DISTRICT} owned_by = ADS is_core = USA }} }}',
    'common/wargoal_types/ad_12.txt':'''ad_12_core = {
 type = take_core
 attacker = {
  badboy_factor = 0.75 prestige_factor = 1 peace_cost_factor = 1
  allowed_provinces = { '''+DISTRICT+''' is_core = USA owned_by = ADS }
  allow_annex = yes
  peace_options = { po_demand_provinces po_return_cores po_gold ad_12_union }
 }
 defender = {
  badboy_factor = 1 prestige_factor = 1 peace_cost_factor = 1
  peace_options = { po_demand_provinces po_gold po_concede_defeat ad_12_independence }
 }
 war_name = ad_12_war
}''','common/peace_treaties/ad_12.txt':'\n'.join(out)}

def ads():
    k='ADS_ideas'
    label(k,'Confederate ideas','Идеи Конфедерации')
    label(k+'_start','Confederate traditions','Традиции Конфедерации')
    label(k+'_bonus','Confederate ambition','Амбиции Конфедерации')
    rows=['ADS_ideas = { trigger = { tag = ADS } free = yes',' start = { defensiveness = 0.10 land_morale = 0.10 }']
    for i,(en,ru,d,u,stat) in enumerate([
      ('State arsenals','Арсеналы штатов','State depots arm local companies.','Из складов штатов снабжаются местные роты.','global_regiment_cost = -0.10'),
      ('Port factors','Портовые посредники','Cotton merchants depend on credit and coerced labour under slavery.','Хлопковая торговля зависела от кредита и принудительного труда порабощённых людей.','trade_efficiency = 0.10'),
      ('Rail links','Железные дороги','Limited tracks connect inland depots to ports.','Немногочисленные линии связывают склады с побережьем.','movement_speed = 0.10'),
      ('Ordnance shops','Артиллерийские мастерские','Local workshops repair imported guns.','Местные мастерские ремонтируют привозные орудия.','production_efficiency = 0.10'),
      ('Blockade runners','Прорыв блокады','Small vessels carry supplies past patrols.','Малые суда доставляют припасы в обход патрулей.','light_ship_cost = -0.10'),
      ('Field hospitals','Полевые госпитали','Medical services return wounded soldiers to their units.','После лечения раненые возвращаются в строй.','manpower_recovery_speed = 0.10'),
      ('Agents abroad','Агенты за рубежом','Envoys seek recognition without any guarantee of success.','Посланники пытаются добиться признания без гарантий успеха.','improve_relation_modifier = 0.10')]):
        name=label('ad_12_ads_'+str(i),en,ru)
        label(name+'_desc',d,u)
        rows.append(' '+name+' = { '+stat+' }')
    return {'common/ideas/00_ad_12.txt':'\n'.join(rows+[' bonus = { global_manpower_modifier = 0.10 }','}'])}
