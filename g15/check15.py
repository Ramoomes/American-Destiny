"""Synthetic hosts only. Offline regression from repository root."""
from helper15 import *
from check14 import synthetic,exercise,snapshot,split,legacy_model,charter_test,partial,scenarios,tree_check,walk,tree,files,attach
from finance_test import test as loans
from policy_test import checks
from tools.ad_geks_codec import convert,mapping
from graphlib import TopologicalSorter
from collections import Counter
import contextlib,io
def reject(fn,*args,**kwargs):
    try:fn(*args,**kwargs)
    except (OSError,ValueError):return
    raise AssertionError('accepted '+fn.__name__)
def missions(root):
    board=tree(root,'missions/ad_v2.txt')
    edges={};cols=set()
    for series in board.children():
        cols.add(series.scalar('slot'))
        for m in series.children():
            r=m.first('required_missions')
            if r:edges[m.key]=[c.value for c in r.children()]
    assert len(edges)==78 and cols==set('12345') and len(list(TopologicalSorter(edges).static_order()))==78
    return sum(map(len,edges.values()))
def bindings(root,layers,lang):
    if 'gui' not in layers:
        assert not (root/'common/custom_gui/ad_15.txt').exists()
        return 0
    panel=Panel(layers)
    loc=(root/'localisation/ad_15_l_english.yml').read_bytes()
    assert loc==__import__('deck').loc(panel.labels,lang)
    if lang=='RU':
        s=loc.decode('utf-8-sig')
        assert convert(convert(s,mapping(),'decode'),mapping(),'encode')==s
    defs={n.key for d in ['scripted_effects','scripted_triggers'] for n in files(root,'common/'+d)}
    events={n.scalar('id') for n in files(root,'events') if n.key=='country_event'}
    gfx=set(USED)
    assert not (root/'interface/ad_15.gfx').exists()
    for path in (root/'interface').glob('*.gui'):
        for obj in walk(tree(root,path)):
            if obj.scalar('scripted')!='yes':continue
            for x in ('text','buttonText'):
                if obj.scalar(x):assert obj.scalar(x) in panel.labels
            for x in ('spriteType','quadTextureSprite'):
                if obj.scalar(x):assert obj.scalar(x) in gfx|set(USED)
    for n in files(root,'common/custom_gui'):
        for c in walk(n):
            if c.key=='country_event':assert c.scalar('id') in events,c.scalar('id')
            if c.key and c.key.startswith('ad_') and not c.group:assert c.key in defs,c.key
    assert len(panel.matrix)==len(set(r[0] for r in panel.matrix))
    for k,host,page,x,y,vis,gate,act,cost,tip,label,fallback in panel.matrix:
        assert 'american_destiny.'+str(fallback) in events,(k,fallback)
        assert 'FROM = {' in vis and 'tag = USA' in vis
        if host=='province_window':assert 'controlled_by = USA' in vis and 'owned_by = USA' in vis and 'owner = {' in gate and 'province_id =' in vis
        elif page!='*':assert 'ad_15_view' in vis
    for p in panel.book:
        assert 'ad_15_go_'+p in panel.effects
    for p in set(b[0] for b in panel.boxes):
        seen=[]
        for page,key,kind,x,y,w,h,*_ in panel.boxes:
            if kind!='button' or page not in ('*',p) or (p=='province' and not key.endswith('_932')):continue
            assert all(x+w<=a or a+c<=x or y+h<=b or b+d<=y for a,b,c,d in seen),(p,key)
            seen.append((x,y,w,h))
    assert all((row[2]=='province') == (row[1]=='province_window') for row in panel.matrix)
    # Every nonempty navigation path must be reachable from a top-level tab.
    reachable={'*'}
    for _ in range(len(panel.book)):
        reachable.update(row[7][9:-6] for row in panel.matrix if row[2] in reachable and row[7].startswith('ad_15_go_'))
    assert set(panel.book)<=reachable,set(panel.book)-reachable
    for k in panel.book:
        for i in range(4):
            for kind in ('_title','_desc_0'):
                key=k+'_r'+str(i)+kind
                if i<len(panel.book[k][2]):assert 'ad_15_'+key in panel.labels
    for scale in [100,125,150]:
        assert fits(1920,1080,scale)
        assert fits(1280,720,scale)==(scale==100)
    return len(panel.matrix)
def installs(tmp,game):
    mods=tmp/'tests/mod'
    safe,other=[n for n in sorted(base.PROFILES) if n.endswith('Safe')]
    install_profile(safe,game,mods,fixture=True)
    first=snapshot(mods)
    reject(install_profile,other,game,mods,fixture=True)
    backup=install_profile(other,game,mods,replace=True,fixture=True)['backup']
    assert snapshot(mods)!=first
    folder=mods.parent/BACKUP/backup
    receipt=folder/'receipt.json'
    p=folder/(MOD+'.mod')
    saved=p.read_bytes()
    p.write_bytes(b'corrupt')
    before=snapshot(mods)
    reject(rollback,mods,backup)
    assert before==snapshot(mods)
    p.write_bytes(saved)
    rollback(mods,backup)
    assert first==snapshot(mods) and diagnostic(game,mods)['integrity']=='STATIC PASS'
    reject(guard_mods,game/'mod',game)
    reject(rollback,mods,'../escape')
    invalid=tmp/'bad.zip';invalid.write_bytes(b'bad')
    reject(base.readzip,invalid,'0'*64)
def main():
    results=[]
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        game=synthetic(tmp)
        (game/'interface/provinceview.gui').write_text('guiTypes = { windowType = { name = "provinceview" windowType = { name = "province_window" } } }')
        before=snapshot(game)
        exp=sorted(base.PROFILES)[0]
        for layers in [['war','south'],['province'],['gui'],['civic','civic'],['unknown'],['gui','foreign']]:
            reject(selection,exp,layers,(1920,1080,100))
        reject(selection,exp,FULL,(1280,720,150))
        for layer in OPTIONS:reject(selection,next(p for p in base.PROFILES if p.endswith('Safe')),[layer],(1920,1080,100))
        for raw in [b'guiTypes = {}',b'guiTypes = { windowType = { name = "x" } windowType = { name = "x" } }',b'guiTypes = { windowType = { name = "x" } } # ad_14_conflict']:reject(attach,raw,b'x','')
        reject(native,game)
        for profile in sorted(base.PROFILES):
            lang=base.lang(profile)
            combos=[[]] if profile.endswith('_Safe') else [[],['war'],['civic','foreign','war','gui','province'],prior.COMBINED,FULL]
            for combo in combos:
                output=tmp/str(len(results));layers=set(combo)
                with contextlib.redirect_stdout(io.StringIO()):receipt=stage(profile,game,output,combo,fixture=True)
                root=output/MOD
                assert snapshot(root)==receipt['files']
                stats=exercise(root,lang,layers)
                stats.update(buttons=bindings(root,layers,lang),mission_edges=missions(root),columns=5,missions=78)
                if not combo or combo==['war']:
                    tree_check(root,profile,combo)
                    if not combo:
                        legacy_model(root)
                        if profile.endswith('_Experimental'):charter_test(root)
                    else:scenarios(root);partial(root)
                if combo==FULL:
                    loans(root);split(root);checks(root)
                results.append(dict(profile=profile,layers=combo,**stats))
                print(len(results),profile,combo,stats['buttons'],flush=True)
        installs(tmp,game)
        assert before==snapshot(game)
        subprocess.run(['node',str(ROOT/'tools/patch_trade_t1.mjs'),'--self-test'],check=True)
    report=dict(static='STATIC PASS',simulation='SIMULATION PASS',engine='NOT TESTED',visual='NOT TESTED',fixtures=results)
    (DOC/'tests.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
