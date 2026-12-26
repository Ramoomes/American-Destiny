"""Conservative simultaneous bounds, no double-counting old mission estimates."""
from collections import defaultdict
import csv,re
from decimal import Decimal as D
from pathlib import Path
root=Path(__file__).resolve().parent
aliases={'Construction time':'build_time','Land maintenance':'land_maintenance_modifier','Stability cost':'stability_cost_modifier','Global settler increase':'global_colonial_growth'}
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
    # A regional hub is selected only from its own enumerated candidates.
    for line in s.splitlines():
        for key in re.findall(r'add_province_modifier = \{ name = (ad_21_\w+_(?:trade|county)) ',line):
            targets[key].update(re.findall(r'province_id = (\d+)',line))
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
    from main import files
    with (root/'bounds.csv').open('w') as out:
        w=csv.writer(out)
        w.writerow('scope key mod_min mod_max combined_min combined_max prior_min prior_max sources'.split())
        w.writerows(calculate(files))
