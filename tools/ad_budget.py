"""Emit long-form raw EU4 ledger and conditional per-key bounds, never add across scopes."""
from ad_build import assemble,data,check,VERSION
import csv,re
from collections import defaultdict
from decimal import Decimal as D

f=assemble('EN',False,[])
check(f)
s='\n'.join(v for k,v in f.items() if k.endswith('.txt'))
rows=[]
def emit(scope,key,unit,value,kind,source,duration,group=''):
    rows.append([scope,key,unit,D(str(value)),kind,source,duration,group or source])

ideas=data('usa-ideas-baseline-v05')['baseline']
units={'global_unrest':'points','local_unrest':'points','diplomatic_reputation':'points',
       'inflation_reduction':'points/year','prestige':'points/year','global_autonomy':'points/month',
       'merchants':'count','colonists':'count','tolerance_heretic':'points','republican_tradition':'points/year',
       'legitimacy':'points/year','meritocracy':'points/year','devotion':'points/year','horde_unity':'points/year'}
for name,values in [('traditions',ideas['traditions']),('ambition',ideas['ambition'])]+[(x['id'],x['modifiers']) for x in ideas['ideas']]:
    for k,v in values.items():emit('country',k,units.get(k,'ratio'),v,'ideas',name,'conditional')
mapping={'Manpower recovery speed':'manpower_recovery_speed','Yearly prestige':'prestige','Land morale':'land_morale',
 'Construction cost':'build_cost','State maintenance':'state_maintenance_modifier','Yearly inflation reduction':'inflation_reduction',
 'Local development cost':'local_development_cost','Local construction cost':'local_build_cost','Diplomatic reputation':'diplomatic_reputation'}
with open('research/G1-B/VANILLA_BALANCE_REFERENCE.csv',encoding='utf-8-sig') as file:
    for r in csv.DictReader(file):
        if r['tag']!='USA' or r['source_type']=='national ideas':continue
        name=r['modifier']
        unit=r['unit']
        v=D(r['value'])
        if unit=='%':v/=100;unit='ratio'
        reform=r['source_type']=='government reform'
        emit('country' if r['scope']=='national' else 'province',mapping.get(name,name),unit,v,
             'reform' if reform else 'instant' if r['duration']=='one-time' else 'vanilla',
             r['name'],r['duration'],'reform' if reform else '')
calls=defaultdict(set)
for scope,name,d in re.findall(r'add_(country|province)_modifier\s*=\s*\{\s*name\s*=\s*(\w+)\s+duration\s*=\s*(-?\d+)',s):
    calls[name].add((scope,d))
defs=re.findall('^(ad_\\w+) = \\{([^{}]*)\\}', '\n'.join(v for k,v in f.items() if k.startswith('common/event_modifiers')),re.M)
assert set(calls)=={k for k,v in defs}
for name,body in defs:
    scopes={a for a,d in calls[name]}
    assert len(scopes)==1
    duration='/'.join(sorted({d for a,d in calls[name]}))
    group=name
    for prefix in ('ad_priority_','ad_exp_law_','ad_v04_reconstruction_'):
        if name.startswith(prefix):group=prefix
    if name.startswith('ad_project_') and not name.startswith('ad_project_dc_'):group='single_anchor'
    if name in ('ad_pacific_centre','ad_broker_network'):group='distinct_trade_targets'
    if name in ('ad_circuit_term','ad_county_term'):group='appropriation'
    for k,v in re.findall(r'(\w+)\s*=\s*(-?[\d.]+)',body):
        emit(next(iter(scopes)),k,units.get(k,'ratio'),v,'permanent' if duration=='-1' else 'window',name,duration,group)
# Profile upper bounds assume vanilla rewards survive. No cross-key total.
bounds=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
for scope,k,u,v,kind,source,duration,group in rows:
    if kind!='instant':bounds[scope,k,u][kind][group].append(v)
def extrema(groups,op):
    return sum((op([D(0)]+vs) for vs in groups.values()),D(0))
with open('data/ad_budget.csv','w',newline='',encoding='utf8') as file:
    w=csv.writer(file,lineterminator='\n')
    w.writerow(['scope','key','unit','value','source_type','source','duration_days_or_vanilla_label','exclusive_per_key'])
    w.writerows(sorted(rows))
with open('data/ad_bounds.csv','w',newline='',encoding='utf8') as file:
    w=csv.writer(file,lineterminator='\n')
    kinds=['ideas','reform','vanilla','permanent','window']
    w.writerow(['scope','key','unit']+[kind+x for kind in kinds for x in ('_min','_max')]+['floor','ceiling'])
    for key,parts in sorted(bounds.items()):
        values=[extrema(parts[kind],op) for kind in kinds for op in (min,max)]
        lo,hi=sum(values[::2]),sum(values[1::2])
        w.writerow([*key,*values,lo,hi])
        if key[1]=='global_unrest':assert lo>=-4
        if key[1]=='global_trade_goods_size_modifier':assert hi<=D('0.35')
        if key[1]=='diplomatic_reputation':assert hi<=3
        assert key[1]!='interest'
print(VERSION,len(rows),'effects',len(bounds),'scope/key bounds')
