import re
def apply(m):
    if 'states' in m.off:return
    src=m.files['common/scripted_triggers/ad_v09_state_triggers.txt']
    cores=dict(re.findall(r'AND = \{ has_country_flag = ad_v09_anchor_(\w+) (owns_core_province = [^}]+)\}',src))
    triggers=[]
    def define(k,cond):
        triggers.append(k+' = { '+cond+' }')
        return k+' = yes'
    active={s:define('ad_21_member_'+s,m.flag('v2_integrated_'+s)+' '+c) for s,c in cores.items()}
    areas=set()
    live=[]
    for i,row in enumerate((m.ROOT/'corridors.tsv').read_text().splitlines()):
        k,states,industry,a,b,c,d=row.split('|')
        states=states.split();areas.update(states)
        pair='calc_true_if = { amount = 2 '+' '.join('AND = { '+active[s]+' }' for s in states)+' }'
        if k=='islands':pair='OR = { '+active['ak']+' '+active['hi']+' } OR = { '+active['wa']+' '+active['ca']+' }'
        ready=define('ad_21_pair_'+k,pair)
        nodes='OR = { '+' '.join('province_id = '+cores[s].split()[2] for s in states)+' }'
        works=dict(port='has_port = yes',river=m.market,mill=m.work,grain='base_production = 4')[industry]
        # A hub must itself have joined, independently of which two members meet the quorum.
        hub='OR = { '+' '.join('AND = { province_id = '+cores[s].split()[2]+' ROOT = { '+active[s]+' } }' for s in states)+' }'
        cond='is_core = ROOT is_city = yes '+hub+' '+works
        eligible=ready+' any_owned_province = { '+cond+' }'
        title=(a,b)
        m.act('route_'+k,title,(c+' Two integrated members must sponsor a hub. Cost 100 ducats.',d+' Нужны два интегрированных участника и подходящий узел. Цена 100 дукатов.'),m.flag('project_network'),'is_at_war = no treasury = 100 '+eligible,'add_treasury = -100 '+m.call(2300+i),nodes)
        place='set_province_flag = ad_21_hub_'+k+' '
        outcomes=[]
        for mode,caption,stat,step in [
          ('trade',('Adopt common commercial standards','Установить общие правила торговли'),dict(port='province_trade_power_modifier = 0.05',river='local_tax_modifier = 0.05',mill='local_production_efficiency = 0.04',grain='local_production_efficiency = 0.04')[industry],1),
          ('county',('Seat a joint county tribunal','Созвать межокружной суд'),'local_unrest = -1',-1)]:
            effect='random_owned_province = { limit = { '+cond+' } '+place+m.mod(k+'_'+mode,title,stat,3650,True)+' } '+m.setf('21_signed_'+k)+' '+m.move('house',step)
            outcomes.append((caption,'if = { limit = { '+eligible+' } '+effect+' }',eligible))
        outcomes.append((('Dissolve the commission','Распустить комиссию'),'','NOT = { '+eligible+' }'))
        m.event(2300+i,title,(c+' A common standard strengthens Congress. A tribunal shifts authority to the counties.',d+' Общие правила усилят Конгресс. Суд передаст полномочия округам.'),outcomes,m.notf('21_signed_'+k))
        live.append(define('ad_21_live_'+k,ready+' '+m.flag('21_signed_'+k)+' any_owned_province = { is_core = ROOT has_province_flag = ad_21_hub_'+k+' '+hub+' }'))
    assert len(areas)==50 and areas==cores.keys()
    quorum=define('ad_21_routes','calc_true_if = { amount = 3 '+' '.join('AND = { '+x+' }' for x in live)+' }')
    m.files['common/scripted_triggers/ad_21_states.txt']='\n'.join(triggers)
    # Renewal checks all registered cores, hub ownership and the federal seat again.
    m.act('accounts',('Federal clearing house','Федеральная расчётная палата'),('The District can reconcile freight accounts for three active corridors. Every five years renew the appropriation for 65 ducats. Lost routes no longer count.','Округ сводит счета трёх действующих маршрутов. Каждые пять лет продлевайте полномочия за 65 дукатов. Потерянные маршруты не учитываются.'),m.flag('project_dc_done'),quorum+' treasury = 65 capital_scope = { is_core = ROOT continent = north_america } NOT = { has_country_modifier = ad_21_accounts }','add_treasury = -65 '+m.mod('accounts',('Interstate clearing','Межштатные расчёты'),'trade_steering = 0.03 state_maintenance_modifier = -0.02',1825),repeat=True)
