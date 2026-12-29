"""Export script addresses from the actual combined fixture; no licensed files."""
import csv,re,collections
from pathlib import Path
from static import parse
from territory import REG,NAMES
from registry import flatten
import registry

DOC=Path(__file__).resolve().parents[1]/'docs/g14'
def table(file,head,rows):
    with (DOC/file).open('w',encoding='utf8',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(head.split('|'))
        w.writerows(rows)
def load(root,kind):
    for p in sorted((root/kind).glob('*.txt')):
        yield from parse(p.read_text(encoding='utf-8-sig')).children()
def cost(n):
    return sorted(set(re.findall(r'\badd_treasury = -(\d+)',flatten(n))))
def export(root):
    rows=[]
    fx={n.key:n for n in load(root,'common/scripted_effects')}
    gates={n.key:n for n in load(root,'common/scripted_triggers')}
    events={e.scalar('id'):e for e in load(root,'events') if e.key in ('country_event','province_event')}
    def add(k,host,scope,node,loc,visible,test,back,asset):
        handler=next((x.key for x in node.children() if x.key in fx),'')
        if not handler and node.first('country_event'):handler=node.first('country_event').scalar('id')
        target=fx.get(handler,node)
        if not handler:handler=k+'.body'
        key=handler.replace('_do_','_can_')
        if key in gates:test=key
        checks=key if key in gates else ('limit' if 'limit = {' in flatten(node) else 'read' if handler in events else 'inline')
        rows.append([k,host,scope,loc,visible,test,handler,'/'.join(cost(target)) or '0',checks,back,asset])
    for block in load(root,'decisions'):
        if block.key!='country_decisions':continue
        for d in block.children():
            add(d.key,'decision','country',d.first('effect'),d.key+'_title','potential','allow',d.key,'native')
    for event,e in events.items():
        for i,op in enumerate(e.children('option')):
            add(event+'.'+str(i),event,e.key.split('_')[0],op,op.scalar('name'),'event.trigger','option.trigger' if op.first('trigger') else 'yes',event,'native')
    for n in load(root,'common/custom_gui'):
        k=n.scalar('name')
        host='province_window' if '_school_' in k else 'countrygovernmentview'
        own=host=='province_window'
        if n.key=='custom_button':
            effect=n.first('effect').first('if')
            if own:effect=effect.first('owner')
            add(k,host,'province>owner' if own else 'country',effect,k+'_label','potential','trigger','6000' if own or k.endswith('business') else '4000','GFX_button_150_24')
        else:
            rows.append([k,host,'country',k+'_label' if n.key=='custom_text_box' else '-', 'potential','read','-','0','read','4000','vic_18'])
    assert len(set(x[0] for x in rows))==len(rows)
    table('UI_ACTION_REGISTRY.csv','ID|host|scope|label|visible|enabled|handler|debits|recheck|fallback|asset',rows)
    contracts=[]
    for key,node in sorted(fx.items()):
        gate=key.replace('_do_','_can_')
        if gate not in gates:continue
        cond=' '.join(map(flatten,gates[gate].children()))
        contracts.append([key,gate,cond,'/'.join(cost(node)) or '0',' '.join(sorted(set(re.findall(r'(?:set_country_flag|name) = (ad_\w+)',flatten(node)))))])
    table('TRANSACTIONS.csv','handler|guard|requirements|debits|outputs',contracts)
    table('DISTRICTS.csv','state|name|district|owner|control|participation|damage|works|school|route',
        [[s,NAMES[s],p,f'{p}.owner',f'{p}.controller',f'ad_14_join_{p}',f'ad_g11_roll_{p}',f'ad_13_works_{p}',f'ad_14_school_{p}',f'ad_12_do_works_{s}'] for s,ids in REG.items() for p in ids])
    registry.DOC=DOC
    effects=registry.assignments(root)
    # Raw country ceilings for the new programmes, excluding repeated sources and local effects.
    rows=[]
    with (DOC/'sources.csv').open() as f:
        for r in list(csv.reader(f))[1:]:
            if r[0].startswith('ad_14_') and r[3]=='страна':rows.append(r)
    stats=collections.defaultdict(dict)
    for r in rows:stats[r[1]][r[0]]=float(r[2])
    table('BALANCE.csv','stat|negative_floor|positive_ceiling|unique_sources',
        [[key,round(sum(v for v in values.values() if v<0),5),round(sum(v for v in values.values() if v>0),5),' '.join(values)] for key,values in sorted(stats.items())])
