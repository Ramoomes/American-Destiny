from main import *
from install import install
import tempfile
from collections import Counter
joined='\n'.join(files.values())
def scan(pattern,s=joined):return re.findall(pattern,s,re.M)
def unique(xs):
    repeats=[x for x,n in Counter(xs).items() if n>1]
    assert not repeats,repeats
    return set(xs)
events=unique(scan(r'^    id = ([\w.]+)'))
decisions=unique([k for p,s in files.items() if p.startswith('decisions/') for k in scan(r'^    (ad_\w+) = \{',s)])
modifiers=unique([k for p,s in files.items() if 'event_modifiers' in p for k in scan(r'^(ad_\w+) = \{',s)])
assert not set(scan(r'country_event = \{\s*id = ([\w.]+)'))-events
refs=set(scan(r'\b(?:name|title|desc|custom_tooltip|tooltip) = (ad_[\w.]+)'))
for k in decisions|set(names[1:]):refs.update([k+'_title',k+'_desc'])
assert not refs-en.keys(),refs-en.keys()
assert not set(scan(r'add_(?:country|province)_modifier = \{\s*name = (ad_\w+)'))-modifiers
missing=set(scan(r'has_country_flag = (ad_\w+)'))-set(scan(r'set_country_flag = (ad_\w+)'))
assert not missing,missing
for path,s in files.items():
    depth=0
    for c in re.sub('#[^\n]*','',s):
        depth+=(c=='{')-(c=='}')
        assert depth>=0,path
    assert depth==0,path
print(len(events),'events',len(decisions),'decisions',len(modifiers),'modifiers')
for lang,strings in [('EN',en),('RU',ru)]:
    package(lang,strings)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        archive=next((HERE.parent/'dist').glob('American_Destiny_2.1_'+lang+'*'+('Safe' if SAFE else 'Experimental')+'.zip'))
        with zipfile.ZipFile(archive) as z:
            assert not z.testzip()
            z.extractall(root)
        package_dir,=root.iterdir()
        game=root/'game'
        p=game/'missions/USA_Missions.txt'
        p.parent.mkdir(parents=True)
        raw=b'usa_missions_main = { potential = { tag = USA } }'
        p.write_bytes(raw)
        (game/'interface').mkdir()
        (game/'interface/icons.gfx').write_bytes(b'name = "GFX_mission_trade"')
        install(package_dir,game,root/'mod')
        assert p.read_bytes()==raw
        installed=(root/'mod/american_destiny_v21/missions/ad_v2.txt').read_text()
        if not assets:assert 'icon = mission_trade' in installed
        assert installed.count('required_missions')==78
        assert (root/'mod/american_destiny_v21/missions/USA_Missions.txt').read_bytes()==b'# American Destiny v2'
        try:install(package_dir,game,root/'mod')
        except FileExistsError:pass
        else:raise AssertionError('overwrite')
from foreign import DEALS
# Each event that can credit cash must contain the matching debit in the same option.
cash={}
for path,script in files.items():
    if not path.startswith('events/'):continue
    for block in script.split('country_event = {\n    id = ')[1:]:
        event=block.split()[0]
        for option in block.split('option = {')[1:]:
            values=list(map(int,scan(r'add_treasury = (-?\d+)',option)))
            if any(v>0 for v in values):
                assert len(values)==2 and sum(values)==0 and 'limit = {' in option,(event,values)
                cash[event]=max(values)
assert cash['american_destiny.24']==cash['american_destiny.25']==100
assert cash['ad_lab_v09.1']==cash['american_destiny.2020']==250
for i,(region,p,price,*_) in enumerate(DEALS,2010):
    k='ad_v2_purchase_'+region
    if SAFE: assert k not in joined
    else:
        block=joined.split('    id = american_destiny.'+str(i)+'\n')[1].split('\n}')[0]
        assert cash['american_destiny.'+str(i)]==price
        for guard in (f'owns = {p}',f' treasury = {price}',f'has_country_flag = {k}_pending','is_capital = no'):
            assert block.split('add_treasury')[0].count(guard)==2,(k,guard)
        assert block.count('secede_province = USA')==1
assert len(set(scan(r'set_country_flag = ad_v2_integrated_(\w+)')))==50
assert len(scan(r'has_country_flag = ad_v2_integrated_\w+',files['decisions/ad_v2_domestic.txt']))==50
print('balanced transfer paths',cash)
from decimal import Decimal
caps={'global_trade_power':.075,'global_trade_goods_size_modifier':.20,'trade_efficiency':.1,'production_efficiency':.05,'manpower_recovery_speed':.25,'diplomatic_reputation':2,'global_tax_modifier':.18,'governing_capacity':25}
floors={'build_cost':-.175,'advisor_cost':-.1,'development_cost':-.05,'technology_cost':-.025,'global_unrest':-4,'stability_cost_modifier':-.20}
for scope,key,_,_,low,high,*rest in budget.calculate(files):
    if scope!='country':continue
    if key in caps:assert high<=Decimal(str(caps[key])),(key,high)
    if key in floors:assert low>=Decimal(str(floors[key])),(key,low)
    assert key not in ('administrative_efficiency','core_creation')
import routes
routes.proof(files,names)
if SAFE:
    assert 'ad_v2_export_asked' not in joined
else:
    issue,repay=(cash[f'american_destiny.{n}'] for n in (2030,2031))
    assert (issue,repay)==(200,210)
    contract=files['events/ad_v2_credit.txt']
    assert contract.count('set_country_flag = ad_v2_export_advanced')==1
    assert contract.count('NOT = { has_country_flag = ad_v2_export_advanced }')==2
    assert 'clr_country_flag = ad_v2_export_asked' not in joined
    assert contract.count('treasury = 210 has_country_flag = ad_v2_import_due USA = { has_country_flag = ad_v2_export_due }')==2
    assert 'days = 1185' in contract and 'days = 1095' in contract
    assert 'add_treasury' not in contract.split('    id = american_destiny.2032\n')[1]
if 'states' not in off:
    regional=files['common/scripted_triggers/ad_21_states.txt']
    assert len(set(scan(r'has_country_flag = ad_v2_integrated_(\w+)',regional)))==50
    for state,cores in scan(r'AND = \{ has_country_flag = ad_v09_anchor_(\w+) (owns_core_province = [^}]+)\}',files['common/scripted_triggers/ad_v09_state_triggers.txt']):
        assert 'ad_21_member_'+state+' = { has_country_flag = ad_v2_integrated_'+state+' '+cores in regional
    assert regional.count('any_owned_province = { is_core = ROOT has_province_flag = ad_21_hub_')==12
if 'communities' not in off:
    assert len([x for x in decisions if 'ad_21_petition_' in x])==16
    for k in [x for x in decisions if 'ad_21_petition_' in x]:
        assert joined.count('set_country_flag = '+k+'_done ')==1
        assert 'NOT = { has_country_flag = '+k+'_done }' in joined
    assert 'clr_province_flag = ad_21_centre' not in joined
if 'west' not in off and 'treaties' not in off and not SAFE:
    from west import regions
    for i,(provs,amount) in enumerate(regions):
        event='american_destiny.'+str(2500+i)
        assert cash[event]==amount
        block=joined.split('    id = '+event+'\n')[1].split('\n}')[0]
        assert 'trigger = { exists = USA  }' in block
        assert block.count('alliance_with = USA')==2
        for prov in provs:
            assert block.count('owns = '+str(prov)+' ')==2
            assert block.count(str(prov)+' = { secede_province = USA }')==1
        assert block.count('is_capital = no')==2*len(provs)
else:assert 'ad_21_treaty_' not in joined
if 'enterprise' not in off:
    for i,firm in enumerate(('fur','steel','ford','standard')):
        assert joined.count('id = american_destiny.'+str(2400+i)+' days = 270')==1
        assert 'remove_country_modifier = ad_21_works_'+firm in files['decisions/ad_institutions.txt']
