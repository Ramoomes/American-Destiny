"""Mutually exclusive one-district and regional offers, one actual seller."""
from foreign import DEALS
regions=[([893,2014,2516],900),([926,2535,2536],750),([872,2481,2482,2483],1100),([978,979,2611,977],850)]
def apply(m):
    if 'west' in m.off:return
    m.act('stagecoach',('Stagecoach depots','Станции дилижансов'),('After the survey, spend 140 to connect an inland settlement with the Oregon boundary.','После съёмки соедините поселение с орегонской границей за 140 дукатов.'),m.flag('survey_done')+' '+m.flag('v04_settlement_supported'),'treasury = 140 owns_core_province = 948 owns_core_province = 872','add_treasury = -140 948 = { add_base_production = 1 } 872 = { '+m.mod('depots',('Overland relay','Сухопутная эстафета'),'local_unrest = -0.5',3650,True)+' }','OR = { province_id = 948 province_id = 872 }')
    m.act('junction',('The Pacific junction','Тихоокеанский узел'),('Connect the continental route to Pacific producers. Requires a workshop and either an artisan centre or a completed local project.','Свяжите континентальный путь с тихоокеанскими производителями. Нужны мастерская и местный проект либо центр ремесленников.'),m.flag('21_stagecoach_done')+' '+m.flag('continental_routes_rewarded'),'treasury = 240 owns_core_province = 872 872 = { '+m.work+' } OR = { '+m.flag('v2_integrated_or')+(' any_owned_province = { is_core = ROOT has_province_flag = ad_21_german }' if 'communities' not in m.off else '')+' }','add_treasury = -240 872 = { add_base_production = 1 } '+m.mod('express',('Pacific express','Тихоокеанский экспресс'),'movement_speed = 0.03',3650),'province_id = 872')
    if m.SAFE or 'treaties' in m.off:return
    for i,((deal,anchor,_,a,b,c,d),(ids,cost)) in enumerate(zip(DEALS,regions)):
        single='ad_v2_purchase_'+deal+'_asked'
        k='treaty_'+deal
        p='decisions/ad_v2_external.txt'
        m.change(p,'NOT = { has_country_flag = '+single+' }','NOT = { has_country_flag = '+single+' } '+m.notf('21_'+k+'_done'))
        valid=' '.join(f'{n} = {{ is_city = yes is_capital = no NOT = {{ development = 25 }} }}' for n in ids)
        seller='NOT = { tag = USA } is_subject = no is_at_war = no alliance_with = USA '+' '.join('owns = '+str(n) for n in ids)
        buyer='is_subject = no is_at_war = no NOT = { num_of_loans = 2 } treasury = '+str(cost)
        num=2500+i
        pending='21_'+k+'_pending'
        title=('Regional compact — '+a,'Региональный договор — '+b)
        desc=(c+f' One allied owner can sell {len(ids)} districts for {cost} ducats. Requesting either offer closes the other. No cores.',d+f' Один союзный владелец может уступить все указанные провинции за {cost} дукатов. Предложения взаимоисключающие. Национализация отдельно.')
        m.act(k,title,desc,m.flag('western_expeditions_rewarded')+' '+m.flag('v04_expedition_completed')+' NOT = { has_country_flag = '+single+' }',buyer+' '+valid+f' {anchor} = {{ owner = {{ '+seller+' } }',m.setf(pending)+f' {anchor} = {{ owner = {{ '+m.call(num)+' } }','OR = { '+' '.join('province_id = '+str(n) for n in ids)+' }')
        guard='exists = USA '+seller+' '+valid+' USA = { '+buyer+' '+m.flag(pending)+' }'
        pay='USA = { clr_country_flag = ad_'+pending+' add_treasury = -'+str(cost)+' } add_treasury = '+str(cost)+' '+' '.join(f'{n} = {{ secede_province = USA }}' for n in ids)
        clear='if = { limit = { exists = USA } USA = { clr_country_flag = ad_'+pending+' } }'
        m.event(num,title,desc,[(('Ratify the full agreement','Утвердить договор целиком'),'if = { limit = { '+guard+' } '+pay+' } '+clear+' ai_chance = { factor = 10 }',guard),(('Reject the proposed boundary','Отклонить границу'),clear+' ai_chance = { factor = 90 }','')],recipient="exists = USA")
