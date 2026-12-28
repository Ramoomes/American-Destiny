"""Independent comparison by source. Values are raw, signed EU4 units."""
import csv, itertools, json, re, statistics
from collections import defaultdict,Counter
from decimal import Decimal as D
from zipfile import ZipFile
from panel import HERE,ROOT,panel
from options import LEVELS,NUMBERS,stats
from native import ideas,institution_data,PRIVS,idea_body
from verify import parse
from stage import PINS
from union import scripts
from recovery import content,MODS
DOC=ROOT/'docs/g11'
def table(path,headers,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(headers);w.writerows(rows)

def samples():
    data=defaultdict(dict)
    seen=defaultdict(set)
    with (DOC/'countries.csv').open() as f:
        for tag,i,key,version,url in list(csv.reader(f))[1:]:
            seen[tag].add(int(i))
            m=re.fullmatch(r'(.+?)([-+]\d+)(%?)',key)
            if not m:continue
            name,v,pct=m.groups()
            name={'global_trade_goods_size':'global_trade_goods_size_modifier','stability_cost':'stability_cost_modifier'}.get(name,name)
            data['NI',name][tag+'@'+i]=int(v)/(100 if pct else 1)
    assert len(seen)==17 and all(steps==set(range(9)) for steps in seen.values()),seen
    # Supplemental country cards and comparators documented in REPORT.
    more={
    'NI':{'state_maintenance_modifier':{'WES':-.10,'SWA':-.15,'FRI':-.25},
          'num_accepted_cultures':{'UKR':2,'FRI':1,'LVA':2},
          'production_efficiency':{'ROM':.2,'ISR':.2}},
    'T2':{'governing_capacity_modifier':{'GER':.15},'build_cost':{'MAM':-.10},
          'global_manpower_modifier':{'Noble':.1},'num_accepted_cultures':{'Liberty':2},
          'global_unrest':{'Authoritarianism':-1},'republican_tradition':{'Republicanism':.2,'Statists':.2,'Equality':.25,'Crew':.5,'Privateers':1,'Tysyatsky':.3},
          'trade_efficiency':{'GER':.1,'ARA':.1},'global_trade_power':{'ARA':.1},'production_efficiency':{'GER':.1},
          'global_trade_goods_size_modifier':{'Meritocracy':.05},'land_maintenance_modifier':{'GER':-.05},
          'global_sailors_modifier':{'Crew':.1},'naval_morale':{'Privateers':.1}},
    'T3':{'years_of_nationalism':{'Devotion':-5},'yearly_corruption':{'Formalized':-.1,'Ducal':-.25},
          'governing_capacity':{'Doge':250},'improve_relation_modifier':{'Constituent':.15}},
    'Estate':{'diplomatic_upkeep':{'Strong Duchies':2},'global_colonial_growth':{'New World':10},
          'production_efficiency':{'Monetary':.05},'inflation_reduction':{'Monetary':.15},
          'tolerance_heathen':{'Interfaith':2},**{k+'_advisor_cost':{n:-.25} for k,n in zip(['adm','dip','mil'],['Clerical','Commercial','Aristocratic'])}}}
    for t,mods in more.items():
        for k,obs in mods.items():data[t,k].update(obs)
    return data

def catalog():
    rows=[];bounds=[];seen=set()
    for v in ['civic','ports']:
        for i,(k,_,en,ru,*_) in enumerate(ideas(v)):
            rows.append(('NI',v,i,v+'.start' if not i else k,ru,en,'retain USA ideas'))
    for t,k,g,_,title,_ in institution_data():
        en,ru=title or {'ad_v2_county_reform':('County conventions','Съезды округов'),
                        'ad_v2_joint_reform':('Joint appropriations committee','Согласительная бюджетная комиссия'),
                        'ad_v2_treasury_reform':('Treasury-led federation','Федерация казначейства')}[k]
        rows.append(('T'+str(t),'republic',t,k,ru,en,g))
    for est,k,g,land,loyal,power,en,ru,*_ in PRIVS:
        rows.append(('Estate',est,'-',k,ru,en,f'{g} / land {land} loyalty {loyal} influence {power} absolutism -5'))
    data=samples()
    out=[]
    for t,v,i,k,ru,en,g in rows:
        for m,vals in NUMBERS[k].items():
            out.append((t,v,i,k,ru,en,g,m,*vals))
            obs=data[t,m]
            series=sorted(obs.values(),key=abs)
            assert all(x*series[-1]>0 and abs(x)<=abs(series[-1]) for x in vals),(m,vals,obs)
            assert list(map(abs,vals))==sorted(map(abs,vals))
            if (t,m) in seen:continue
            seen.add((t,m))
            bounds.append((t,m,len(series),series[0],round(statistics.mean(series),5),series[(3*len(series)-1)//4],series[-1],' | '.join(f'{j} {x:g}' for j,x in obs.items())))
    table(HERE/'balance.csv',['source','variant','slot','key','RU','EN','condition','modifier',*LEVELS],out)
    table(DOC/'ranges.csv',['source','modifier','n','weakest_observed','mean','P75','strongest_observed','observations'],bounds)
    print(len(rows),'choices /',len(out),'effects /',len(bounds),'source-specific bounds')

def stack():
    rows=[]
    with (ROOT/'docs/v23/gameplay/stack_all.tsv').open() as f:
        ref={(r['period'],r['key']):r for r in csv.DictReader(f,delimiter='\t') if r['edition']=='Experimental' and r['scope']=='country'}
    known=set(json.loads((ROOT/'tests/autonomous/script/cwt_literals.json').read_text())['modifier'])
    keys=set().union(*NUMBERS.values())
    assert keys<=known
    for _,_,mods in MODS.values():assert {n.key for n in parse(mods).children()}<=known
    tiers=[[None]+[k for tier,k,*_ in institution_data() if tier==t] for t in (2,3)]
    combos=list(itertools.product(*tiers,[None,'county'],[None,'schools'],[None,'wharf','shop']))
    # Check observed modifier dictionary totals, including short-lived and incompatible sources.
    for profile in PINS:
        with ZipFile(ROOT/'dist'/(profile+'.zip')) as z:
            defs=[d for p in z.namelist() if '/common/event_modifiers/' in p for d in parse(z.read(p).decode()).children()]
        if 'Experimental' in profile:
            for m in keys:
                vals=[D(d.scalar(m)) for d in defs if d.scalar(m)]
                for side,sign in [('min',-1),('max',1)]:
                    assert sum(x for x in vals if x*sign>0)==base(ref,'all',m,side),(m,side,vals)
    for v,j in itertools.product(['civic','ports'],range(3)):
        ni=[v+'.start' if not i else k for i,(k,*_) in enumerate(ideas(v))]
        for m in sorted(keys):
            def value(k):return D(str(NUMBERS.get(k,{}).get(m,[0]*3)[j]))
            core=sum(value(k) for k in ni)
            choices=[core+sum(value(k) for k in c) for c in combos]
            totals=[f(choices)+base(ref,t,m,side) for t in ['permanent','all'] for side,f in [('min',min),('max',max)]]
            if m.endswith('_cost') or m.endswith('_cost_modifier'):assert totals[2]>D('-.60')
            rows.append([v,LEVELS[j],m,core,min(choices),max(choices),*totals,ref.get(('all',m),{}).get('sources_v23','').split(',optional_tier2')[0]])
    table(HERE/'stack.csv',['set','level','key','ideas','G11_min','G11_max','with_AD_permanent_min','with_AD_permanent_max','incl_timed_min','incl_timed_max','AD_reference_sources'],rows)
    print(len(combos),'institutional combinations per set and level /',len(rows),'stack rows')
def base(ref,t,m,side):
    # Remove optional dev1 tier 2. It cannot be installed alongside G11.
    v=D(ref.get((t,m),{}).get('v23_'+side,'0'))
    return v-({('improve_relation_modifier','max'):D('.10'),('stability_cost_modifier','max'):D('.05')}.get((m,side),0))
def export():
    folder=HERE/'review';folder.mkdir(exist_ok=True)
    gui,rules,gfx,labels,_=panel()
    rows={'congress.gui.inc':gui,'congress.txt':rules,'congress.gfx':gfx}
    for v in ('civic','ports'):
        body,terms=idea_body(v)
        rows[v+'.txt']='USA_ideas = {'+body.decode()+'}\n';labels.update(terms)
    rows['split.txt'],terms=scripts();labels.update(terms)
    rows['events.txt'],rows['modifiers.txt'],terms=content();labels.update(terms)
    for t,key,gate,mod,title,desc in institution_data():
        if title:labels[key]=title
        labels[key+'_desc']=desc
    for _,key,_,_,_,_,en,ru,d,u in PRIVS:
        labels['ad_g10_'+key]=en,ru
        labels['ad_g10_'+key+'_desc']=d,u
    rows['labels.json']=json.dumps(labels,ensure_ascii=False,indent=1,sort_keys=True)+'\n'
    for k,v in rows.items():(folder/k).write_bytes(v.encode())
if __name__=='__main__':catalog();stack();export()
