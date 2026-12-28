"""Values in script units. The centre column is the sole staging candidate."""
LEVELS=('Balanced','Strong','Historical Maximum')
# Keys correspond to G10 historical concepts, with a separate commercial start.
NUMBERS={
'civic.start':dict(tolerance_heretic=(3,5,5),tolerance_heathen=(1,2,3)),
'ports.start':dict(merchants=(1,1,1),tolerance_heretic=(2,3,5)),
'compact_rights':dict(global_unrest=(-1,-2,-2)),
'valley':dict(land_morale=(.10,.10,.10)),
'ordinance':dict(colonists=(1,1,1)),
'naturalisation':dict(num_accepted_cultures=(1,2,2)),
'paterson':dict(global_trade_goods_size_modifier=(.10,.15,.20)),
'post':dict(state_maintenance_modifier=(-.10,-.15,-.25)),
'bench':dict(stability_cost_modifier=(-.10,-.10,-.10)),
'bonus':dict(republican_tradition=(.2,.3,.3)),
'customs':dict(trade_efficiency=(.10,.15,.20)),
'refuge':dict(global_colonial_growth=(15,20,25)),
'yards':dict(production_efficiency=(.10,.15,.20)),
'canals':dict(build_cost=(-.10,-.10,-.15)),
'ad_v2_treasury_reform':dict(governing_capacity_modifier=(.05,.10,.15),build_cost=(-.05,-.10,-.10)),
'ad_v2_county_reform':dict(num_accepted_cultures=(1,1,2),global_manpower_modifier=(.05,.10,.10)),
'ad_v2_joint_reform':dict(republican_tradition=(.1,.2,.2),global_unrest=(-1,-1,-1)),
'ad_g11_customhouse':dict(trade_efficiency=(.05,.10,.10),global_trade_power=(.05,.05,.10)),
'ad_g11_foundries':dict(production_efficiency=(.05,.10,.10),global_trade_goods_size_modifier=(.05,.05,.05)),
'ad_g11_defence':dict(global_manpower_modifier=(.05,.10,.10),land_maintenance_modifier=(-.05,-.05,-.05)),
'ad_g11_patrol':dict(global_sailors_modifier=(.05,.10,.10),naval_morale=(.05,.05,.10)),
'ad_g10_circuit':dict(years_of_nationalism=(-3,-5,-5),yearly_corruption=(-.05,-.10,-.25)),
'ad_g10_appointments':dict(governing_capacity=(100,150,250),improve_relation_modifier=(.05,.10,.15)),
'county':dict(diplomatic_upkeep=(1,1,2),mil_advisor_cost=(-.10,-.15,-.25)),
'wharf':dict(global_colonial_growth=(5,10,10),dip_advisor_cost=(-.10,-.15,-.25)),
'shop':dict(production_efficiency=(.05,.05,.05),inflation_reduction=(.05,.10,.15)),
'schools':dict(adm_advisor_cost=(-.10,-.15,-.25),tolerance_heathen=(1,1,2))}
def stats(key,level=1):
    return {m:v[level] for m,v in NUMBERS[key].items()}
