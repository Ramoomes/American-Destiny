"""Report raw EU4 units and separate conservative ceilings, never a predicted campaign."""
from decimal import Decimal as D
from zipfile import ZipFile
import csv,json
from panel import HERE,ROOT
from native import ideas,institution_data,PRIVS
from stage import PINS
from verify import parse

def main():
    known=set(json.loads((ROOT/'tests/autonomous/script/cwt_literals.json').read_text())['modifier'])
    with (ROOT/'docs/v23/gameplay/stack_all.tsv').open(encoding='utf8') as f:
        ref={(r['edition'],r['key']):r for r in csv.DictReader(f,delimiter='\t') if r['period']=='all' and r['scope']=='country'}
    variants={'USA public reference':dict(merchants=1,allowed_marine_fraction=0.5,tolerance_heretic=5,global_unrest=-2,colonists=1,land_morale=0.10,global_trade_goods_size_modifier=0.15,prestige=1,min_autonomy_in_territories=-0.1,global_autonomy=-0.025,republican_tradition=0.3)}
    for v in ('civic','ports'):
        variants[v]={k:n for _,stats,*_ in ideas(v) for k,n in stats.items()}
    for tier,key,_,stats,*_ in institution_data():
        variants[key]={n.key:n.value for n in parse(stats).children()}
    for _,key,_,gain,cost,*_ in PRIVS:
        variants['ad_g10_'+key]={n.key:n.value for n in parse(gain+' '+cost).children()}
    keys=sorted(set.union(*(set(row) for row in variants.values())))
    assert set(keys)<=known,set(keys)-known
    # G09 introduced no new modifiers. Verify key economic totals against actual ZIPs.
    for profile in PINS:
        ed=profile.split('_')[-1]
        with ZipFile(ROOT/'dist'/(profile+'.zip')) as z:
            defs=[d for p in z.namelist() if '/common/event_modifiers/' in p for d in parse(z.read(p).decode()).children()]
        for key in ('land_morale','global_trade_goods_size_modifier','production_efficiency','trade_efficiency','num_accepted_cultures'):
            vals=[D(d.scalar(key)) for d in defs if d.scalar(key)]
            assert sum(vals)==D(ref[ed,key]['v23_max']),(profile,key,vals)
    with (HERE/'balance.csv').open('w',encoding='utf8',newline='') as f:
        table=csv.writer(f,lineterminator='\n')
        table.writerow(['modifier',*variants,'EXP floor incl temporary','EXP ceiling incl temporary','civic floor','civic ceiling','ports floor','ports ceiling','AD sources (envelope)'])
        for k in keys:
            row=ref.get(('Experimental',k),{})
            lo,hi=[D(row.get('v23_'+q,'0')) for q in ('min','max')]
            table.writerow([k,*(v.get(k,0) for v in variants.values()),lo,hi,
                            *(D(str(variants[v].get(k,0)))+bound for v in ('civic','ports') for bound in (lo,hi)),row.get('sources_v23','')])
    print('Balance:',len(keys),'registered keys, 4 packages x 5 economic/defence/cultural totals verified.')
if __name__=='__main__':main()
