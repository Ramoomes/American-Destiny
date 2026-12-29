"""Run from repository root. Synthetic hosts only. Emit receipts, never game content."""
from build import *
import contextlib,csv,io,re,collections
from verify13 import synthetic,snapshot,tree_check,partial,legacy_model,charter_test
from check12 import scenarios
from static import parse,audit
from tools.ad_geks_codec import convert,mapping
from controls import attach
from simulate import split,notes
from territory import IDS
import registry
DOC=ROOT/'docs/g14'

def put(name,head,rows):
    with (DOC/name).open('w',encoding='utf8',newline='') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow(head.split('|'))
        w.writerows(rows)
def tree(root,name):return parse((root/name).read_text(encoding='utf-8-sig'))
def files(root,folder):
    for path in sorted((root/folder).glob('*.txt')):
        for node in tree(root,path).children():
            yield node
def walk(n):
    yield n
    for child in n.children():yield from walk(child)

def exercise(root,lang,layers):
    loc={}
    for path in sorted((root/'localisation').glob('*.yml')):
        raw=path.read_text(encoding='utf-8-sig')
        if lang=='RU' and path.name.startswith('ad_14'):
            decoded=convert(raw,mapping(),'decode')
            assert convert(decoded,mapping(),'encode')==raw and re.search('[а-я]',decoded)
        for k,v in re.findall(r'(?m)^\s*([\w.\-]+):\d*\s*"([^"]*)"',raw):
            assert k not in loc,k
            loc[k]=v
    events={}
    for n in files(root,'events'):
        if n.key in ('country_event','province_event'):
            k=n.scalar('id')
            assert k not in events,k
            events[k]=n
    defs={}
    for kind in ('scripted_triggers','scripted_effects','event_modifiers'):
        for n in files(root,'common/'+kind):
            assert n.key not in defs,n.key
            defs[n.key]=n
    forms=list(files(root,'common/custom_gui'))
    if layers&{'gui','province'}:
        widgets=[]
        for path in (root/'interface').glob('*.gui'):
            for n in walk(tree(root,path)):
                if n.scalar('scripted')=='yes':widgets.append(n.scalar('name'))
        assert len(widgets)==len(set(widgets))==len(forms) and set(widgets)=={n.scalar('name') for n in forms}
        for n in forms:
            if n.key!='custom_button':continue
            assert n.scalar('tooltip') in loc
            effect=n.first('effect').first('if')
            assert registry.flatten(effect.first('limit')).split('{ ',1)[1]==(' '.join(registry.flatten(c) for p in ['potential','trigger'] for c in n.first(p).children())+' }')
            assert 'add_treasury' not in registry.flatten(n)
            if 'school_' in n.scalar('name'):
                district=n.scalar('name').split('_')[-1]
                assert n.first('potential').scalar('province_id')==district and effect.first('owner').scalar('ad_14_do_school_'+district)=='yes'
    else:assert not forms
    for folder in ('events','common/scripted_effects','common/scripted_triggers','common/custom_gui'):
        p=root/folder/'ad_14.txt'
        if not p.exists():continue
        for n in walk(tree(root,p)):
            if n.key=='country_event' and n.scalar('id'):
                assert n.scalar('id') in events,n.scalar('id')
                if n.first('option'):
                    assert n.scalar('title') in loc and n.scalar('desc') in loc
            if n.key=='option':assert n.scalar('name') in loc,n.scalar('name')
            if n.key and n.key.startswith('ad_') and not n.group:assert n.key in defs,n.key
            if n.key in ('add_country_modifier','add_province_modifier'):
                assert n.scalar('name') in defs and n.scalar('name') in loc
    calls=set()
    for n in events.values():
        for opt in n.children('option'):
            for child in opt.children():
                if child.key.startswith('ad_14_do_'):
                    assert opt.first('trigger').scalar(child.key.replace('_do_','_can_'))=='yes'
                    calls.add(child.key)
    assert calls=={k for k in defs if k.startswith('ad_14_do_')}
    for k in calls:
        key=k.replace('_do_','_blocked_')
        opts=[opt for e in events.values() for opt in e.children('option') if opt.scalar('name')==key]
        assert len(opts)==1 and opts[0].first('trigger').first('NOT').scalar(k.replace('_do_','_can_'))=='yes'
        why=events[opts[0].first('country_event').scalar('id')]
        assert not why.first('immediate') and all({x.key for x in opt.children()}<={'name','trigger','country_event'} for opt in why.children('option'))
        assert len(why.children('option'))>=2
        fx=defs[k]
        assert len(fx.children())==1 and fx.first('if').first('limit').scalar(k.replace('_do_','_can_'))=='yes'
        assert defs[k.replace('_do_','_can_')].scalar('tag')=='USA'
    for i in range(2100,2103):
        imm=events[f'american_destiny.{i}'].first('immediate')
        assert len(imm.children('ad_14_session'))==int(bool(layers&{'civic','foreign'}))
        assert len(imm.children('ad_12_tick'))==int(bool(layers&{'war','south'}))
    if 'civic' in layers:
        for i in range(5440,5447):
            accept=events['american_destiny.'+str(i)].first('option')
            assert len([c for c in accept.first('if').children() if c.key.startswith('ad_13_do_petition_')])==1
            assert 'add_treasury' not in registry.flatten(accept)
    if 'foreign' in layers:
        for i in [*range(2010,2014),*range(2500,2504)]:
            assert 'continent = europe' in registry.flatten(events['american_destiny.'+str(i)].first('option').first('if').first('limit'))
    report=audit(root)
    failures=[f for f in report['findings'] if f['status']=='FAIL']
    assert not failures,failures[:4]
    assert report['definitions']['mission']==78
    return dict(events=len(events),actions=len(calls),bindings=len(forms),static=report['counts'],unsupported=dict(collections.Counter(f['check'] for f in report['findings'] if f['status']=='UNSUPPORTED')))

def reject(fn,*args):
    try:fn(*args)
    except ValueError:return
    raise AssertionError('expected rejection')

def main():
    results=[]
    with tempfile.TemporaryDirectory() as directory:
        tmp=Path(directory)
        game=synthetic(tmp)
        (game/'interface/provinceview.gui').write_text('guiTypes = { windowType = { name = "province_window" } }')
        (game/'interface/core.gfx').write_text('spriteTypes = { spriteType = { name = "GFX_button_150_24" } }')
        before=snapshot(game)
        for prof in sorted(base.PROFILES):
            lang=base.lang(prof)
            combos=[[]] if prof.endswith('_Safe') else [[],['war'],['south'],['civic'],['foreign'],['civic','gui'],['civic','war','province'],COMBINED,COMBINED+['gui','province']]
            for combo in combos:
                output=tmp/str(len(results))
                with contextlib.redirect_stdout(io.StringIO()):
                    receipt=build(prof,game,output,combo,fixture=True)
                root=output/MOD
                assert snapshot(root)==receipt['files']
                stats=exercise(root,lang,set(combo))
                if not combo or combo==['war']:
                    tree_check(root,prof,combo)
                    if not combo:
                        legacy_model(root)
                        if prof.endswith('_Experimental'):charter_test(root)
                    else:scenarios(root);partial(root)
                if combo==COMBINED:
                    split(root)
                    notes(root)
                if combo==COMBINED+['gui','province'] and lang=='EN':
                    from catalogue import export
                    export(root)
                results.append(dict(profile=prof,layers=combo,**stats))
                print(lang,prof.split('_')[-1],combo,stats['events'],flush=True)
        assert before==snapshot(game)
        for layers in [['south','war'],['province'],['gui'],['civic','civic'],['unknown']]:
            reject(build,next(p for p in base.PROFILES if p.endswith('Experimental')),game,tmp/'bad',layers)
        reject(build,next(p for p in base.PROFILES if p.endswith('_Safe')),game,tmp/'bad',['civic'])
        for raw in [b'guiTypes = {}',b'guiTypes = { windowType = { name = "x" } windowType = { name = "x" } }',b'guiTypes = { windowType = { name = "x" } } # ad_14_conflict']:
            reject(attach,raw,b'x','')
        for line in (ROOT/'g13/dist/SHA256SUMS').read_text().splitlines():
            sha,file=line.split()
            assert base.sha((ROOT/'g13/dist'/file).read_bytes())==sha
    data=dict(status=['STATIC PASS','SIMULATION PASS'],engine='NOT TESTED',visual='NOT TESTED',fixtures=results,
              scenarios=['G13 controls and late payments','33 districts plus omission of each, quarantine, capital, occupation, registration, cores','two peace gates x 8 cases','12 bilateral loan paths','9 negative builds/hosts'])
    (DOC/'tests.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':main()
