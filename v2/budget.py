"""Conservative simultaneous bounds, no double-counting old mission estimates."""
from collections import defaultdict
import csv,re
from decimal import Decimal as D
from pathlib import Path
root=Path(__file__).resolve().parent
aliases={'Construction time':'build_time','Land maintenance':'land_maintenance_modifier','Stability cost':'stability_cost_modifier','Global settler increase':'global_colonial_growth'}
# Limit overlap by tuning the strengths of each source, not runtime clamping.
tuning={
 'ad_v2_world':('global_trade_power','0.015'),'ad_v2_atlantic_compact':('global_trade_power','0.015'),
 'ad_ext_erie_link_bonus':('global_trade_power','0.02'),
 'ad_v2_invent':('production_efficiency','0.01'),'ad_v2_interior_compact':('production_efficiency','0.01'),
 'ad_v2_ford_capital':('production_efficiency','0.01'),
 'ad_exp_company_steel':('production_efficiency','0.01'),'ad_exp_company_ford':('production_efficiency','0.01'),
 'ad_priority_0':('build_cost','-0.025'),'ad_v2_mill':('build_cost','-0.015'),'ad_v2_steel_capital':('build_cost','-0.01'),
 'ad_v2_trade':('trade_efficiency','0.02'),'ad_ext_open_door_bonus':('trade_efficiency','0.03'),
 'ad_priority_1':('advisor_cost','-0.025'),'ad_v2_schools':('advisor_cost','-0.015'),'ad_v2_classrooms':('advisor_cost','-0.025'),
 'ad_ext_colonial_colleges_bonus':('advisor_cost','-0.035'),
 'ad_ext_land_grant_colleges_bonus':('development_cost','-0.03'),'ad_v2_homesteads':('development_cost','-0.02'),
 'ad_ext_valley_forge_bonus':('manpower_recovery_speed','0.05'),
 'ad_v2_treaty':('diplomatic_reputation','0.5'),'ad_ext_recovery_partnership_bonus':('diplomatic_reputation','0.25'),'ad_ext_federalist_debate_bonus':('diplomatic_reputation','0.25'),
 'ad_fiscal_window':('inflation_reduction','0.025'),'ad_v2_specie':('inflation_reduction','0.025'),
}
for id in "ext_freedom_of_conscience_bonus exp_law_federal county_term mediators legal_aid v04_reconstruction_b v04_rights v2_voice v2_freedom v2_deputies v2_jury v2_republican".split():
    tuning['ad_'+id]=('global_unrest','-0.15')
tuning['ad_v04_reconstruction_a']=('global_unrest','-0.2')
tuning['ad_v2_council']=('stability_cost_modifier','-0.04')
tuning['ad_v2_mandate']=('stability_cost_modifier','-0.06')
tuning['ad_v2_artisans_centre']=('local_production_efficiency','0.05')
tuning['ad_german_centre']=('local_production_efficiency','0.05')
tuning['ad_v2_district']=('local_tax_modifier','0.05')
tuning['ad_v2_delta']=('province_trade_power_modifier','0.10')

tuning['ad_project_dc_bonus']=('local_tax_modifier','0.05')
tuning['ad_v2_florida']=('local_defensiveness','0.10')
def tune(files):
    for id,(stat,value) in tuning.items():
        found=0
        for p in list(files):
            if 'event_modifiers/' in p:
                files[p],n=re.subn(r'(?m)^('+id+r' = \{[^}]*?\b'+stat+r' = )-?[.\d]+',lambda m:m[1]+value,files[p])
                found+=n
        assert found==1,id

def calculate(files):
    totals=defaultdict(dict)
    s='\n'.join(files.values())
    scopes={id:scope for scope,id in re.findall(r'add_(country|province)_modifier = \{\s*name = (\w+)',s)}
    for p,body in files.items():
        if 'event_modifiers/' not in p:continue
        for id,block in re.findall(r'^(ad_\w+) = \{([^}]*)\}',body,re.M):
            if id not in scopes:continue
            for key,value in re.findall(r'(\w+) = (-?[.\d]+)',block):
                totals[scopes[id],key][id]=D(value)
    # Include the two installer-only reform alternatives in the outer envelope.
    from install import REFORM_STATS
    for k,party,stats in REFORM_STATS:
        for key,value in re.findall(r'(\w+) = (-?[.\d]+)',stats):
            totals['country',key]['ad_v2_'+k+'_reform']=D(value)
    baseline={}
    with (root.parent/'data/ad_bounds.csv').open() as f:
        for row in csv.DictReader(f):
            baseline[row['scope'],aliases.get(row['key'],row['key'])]=row
    # Numeric targets can stack only on the same province. Treat capitals
    # and random hosts as free to coincide with every candidate location.
    targets=defaultdict(set)
    for province,id in re.findall(r'\b(\d+) = \{ (?:set_province_flag = \w+ )?add_province_modifier = \{ name = (\w+)',s):
        targets[id].add(province)
    table=[]
    for (scope,key),sources in sorted(totals.items()):
        b=baseline.get((scope,key))
        low=sum(min(x,0) for x in sources.values())
        high=sum(max(x,0) for x in sources.values())
        if scope=='province':
            places=set().union(*targets.values())|{'other'}
            cases=[[v for id,v in sources.items() if not targets[id] or place in targets[id]] for place in places]
            low=min(sum(min(v,0) for v in case) for case in cases)
            high=max(sum(max(v,0) for v in case) for case in cases)
        floor=low
        ceiling=high
        if b:
            floor+=sum(D(b[k+'_min']) for k in ['ideas','reform','vanilla'])
            ceiling+=sum(D(b[k+'_max']) for k in ['ideas','reform','vanilla'])
        table.append((scope,key,low,high,floor,ceiling,b['floor'] if b else '',b['ceiling'] if b else '',','.join(sources)))
    return table
if __name__=='__main__':
    from build import files
    with (root/'budget.csv').open('w') as out:
        w=csv.writer(out)
        w.writerow('scope key mod_min mod_max combined_min combined_max prior_min prior_max sources'.split())
        w.writerows(calculate(files))
