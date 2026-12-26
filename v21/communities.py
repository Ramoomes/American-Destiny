"""HB-F, adapted eras. These are institutions, not a count of ethnic residents."""
def apply(m):
    if 'communities' in m.off:return
    rows=(m.ROOT/'communities.tsv').read_text().splitlines()
    assert len(rows)==16
    site={'port':'has_port = yes '+m.market,'inland':'has_port = no development = 8','mill':m.work,'river':'OR = { province_id = 893 province_id = 2014 province_id = 2516 }','town':'development = 14','west':'OR = { area = california_area area = northern_california_area area = oregon_area province_id = 1240 }'}
    cooldown=m.mod('arrival',('Hearings in session','Слушания общин'),'global_tax_modifier = -0.02',730)
    charter=m.mod('college',('Local service charter','Устав местной службы'),'local_unrest = -0.5',3650,True)
    dispute=m.mod('exclusion',('Contested petitions','Оспоренные петиции'),'global_unrest = 0.5',730)
    for i,line in enumerate(rows):
        k,gate,kind,a,b,c,d,x,y=line.split('|')
        host='is_core = ROOT is_city = yes continent = north_america NOT = { has_province_flag = ad_21_centre } '+site[kind]
        evidence={'irish':'irish','english':'english','scots':'scottish','dutch':'dutch'}.get(k)
        # Language services also serve a minority province irrespective of its specific culture.
        minority=m.diverse if not evidence else 'OR = { culture = '+evidence+' '+m.diverse+' }'
        cond='any_owned_province = { '+host+' }'
        allowed='treasury = 75 is_at_war = no NOT = { has_country_modifier = ad_21_arrival } '+cond
        pre=m.flag(gate+'_rewarded')
        m.act('petition_'+k,(a,b),(c+' A hearing costs 75 ducats and occupies the commission for two years.',d+' Слушания стоят 75 дукатов и займут комиссию на два года.'),pre,allowed,'add_treasury = -75 '+cooldown+' '+m.call(2200+i),'owned_by = ROOT '+host)
        # The recipient rechecks the live location. No development is ever minted on repeat.
        target='set_province_flag = ad_21_centre set_province_flag = ad_21_'+k+' '+charter
        grant='random_owned_province = { limit = { '+host+' } '+target+' } '+m.move('house',-1)
        bilingual='random_owned_province = { limit = { '+host+' '+minority+' } '+target+' add_base_tax = 1 } '+m.move('house',1)
        if k in ('native','freed'):
            bilingual='random_owned_province = { limit = { '+host+' '+minority+' } '+target+' } '+m.move('rift',-1)
        available='treasury = 30 any_owned_province = { '+host+' '+minority+' }'
        m.event(2200+i,(a,b),(c+' Local sponsorship strengthens the counties. A federal interpreter service needs 30 more ducats and an eligible cultural centre.',d+' Местное попечительство укрепит округа. Федеральным переводчикам нужны ещё 30 дукатов и подходящая культурная среда.'),[
         ((x,y),'if = { limit = { '+cond+' } '+grant+' }',cond),
         (('Commission federal interpreters','Назначить федеральных переводчиков'),'if = { limit = { '+available+' } add_treasury = -30 '+bilingual+' }',available),
         (('Adjourn the hearing','Закрыть слушания без решения'),dispute,'')],m.flag('21_petition_'+k+'_done'))
    graduate='is_core = ROOT is_city = yes has_province_flag = ad_21_centre NOT = { has_province_flag = ad_21_graduate } development = 15'
    m.act('network',('Federate the service centres','Объединить общинные службы'),('Three developed centres can share training and records. A lasting endowment costs 150 ducats.','Три развитых центра могут вести общие архивы и обучение. Взнос 150 дукатов.'),m.flag('melting_pot_rewarded'),'treasury = 150 '+m.count(3,graduate),'add_treasury = -150 every_owned_province = { limit = { '+graduate+' } set_province_flag = ad_21_graduate '+m.mod('graduate',('Shared archives','Общие архивы'),'local_tax_modifier = 0.03',3650,True)+' }','owned_by = ROOT '+graduate)
