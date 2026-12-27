"""Audit actual installed payloads inside a candidate ZIP. AST and bytes, not EU4."""
from pathlib import Path
import argparse, json, re, sys, zipfile
from collections import Counter
REPO=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(REPO/'tests/autonomous/script'))
sys.path.insert(0,str(REPO/'v23'))
from static import parse
from technical import TARGETS

def expect(v,msg):
    if not v: raise ValueError(msg)
def load(zpath):
    with zipfile.ZipFile(zpath) as z:
        return {'/'.join(k.split('/')[2:]): z.read(k) for k in z.namelist()
                if len(k.split('/'))>=3 and k.split('/')[1].startswith('american_destiny_v')}
def walk(node):
    for child in node.children():
        yield node,child
        yield from walk(child)
def verify(files,exp):
    alltxt={k:parse(d.decode('utf-8-sig')) for k,d in files.items() if k.endswith('.txt')}
    ms=alltxt['missions/ad_v2.txt']
    missions={m.key:m for s in ms.children() for m in s.children() if m.first('required_missions')}
    def deps(m):
        return [n.value for n in missions[m].first('required_missions').children()]
    expect('ad_articles' in deps('ad_constitution') and 'ad_declaration' in deps('ad_articles'),'constitution prerequisites lost')
    m=missions['ad_constitution'];tr=m.first('trigger')
    expect(tr.scalar('is_at_war')=='no' and tr.scalar('stability')=='1' and tr.first('NOT').scalar('war_exhaustion')=='3','constitution actual gates mismatch')
    branches=[n for n in m.first('effect').children('if') if any(x.scalar('has_country_flag')=='ad_constitution_rewarded' for x in n.first('limit').children('NOT'))]
    expect(len(branches)==1,'missing guard or multiple claim paths')
    b=branches[0]
    expect(b.scalar('set_country_flag')=='ad_constitution_rewarded' and
           len([n for n in b.children('country_event') if n.scalar('id')=='american_destiny.1'])==1,'constitution event binding')
    e=[ev for p,n in alltxt.items() if p.startswith('events/') for ev in n.children('country_event') if ev.scalar('id')=='american_destiny.1']
    expect(len(e)==1 and e[0].scalar('is_triggered_only')=='yes' and len(e[0].children('option'))==2,'event declaration and choices')
    expect(all(o.scalar('set_country_flag')=='ad_g2_constitution_event_seen' for o in e[0].children('option')),'option does not mark seen')
    expect('ad_ext_open_door' in missions,'Open Door mission missing')
    calls=[(p,n.line) for p,tree in alltxt.items() for parent,n in walk(tree) if n.key=='ad_ext_open_door' and n is not missions['ad_ext_open_door']]
    expect(not calls,'Unexpected additional ad_ext_open_door command or declaration')
    transfers={}
    for p,tree in alltxt.items():
        for parent,n in walk(tree):
            expect(n.key!='secede_province', 'old transfer spelling in '+p)
            if n.key=='cede_province':
                expect(exp and p in TARGETS and parent.key.isdigit() and n.value=='USA','out-of-scope territorial transfer')
        if p not in TARGETS:continue
        for ev in tree.children('country_event'):
            eid=ev.scalar('id','').split('.')[-1]
            nodes=[(par,n) for par,n in walk(ev) if n.key=='cede_province']
            if not nodes:continue
            expect(eid in TARGETS[p], 'unapproved cession event')
            expect(tuple(par.key for par,n in nodes)==TARGETS[p][eid], 'cession province IDs')
            # In existing seller-side accept option, a guarded block must contain
            # both treasury sides and the transfers. Reject misplaced/unconditional cessions.
            guarded=[n for opt in ev.children('option') for n in opt.children('if') if n.first('limit') and any(c.key=='cede_province' for par,c in walk(n))]
            expect(len(guarded)==1,'transfer outside guarded option')
            with_cost=guarded[0];accept_limit=with_cost.first('limit')
            expect(with_cost.first('USA') and with_cost.first('USA').first('add_treasury') and
                   with_cost.first('add_treasury') and int(with_cost.first('USA').scalar('add_treasury'))==-int(with_cost.scalar('add_treasury'))<0, 'unbalanced cash')
            expect(set(TARGETS[p][eid])<={n.value for par,n in walk(accept_limit) if n.key=='owns'},'seller ownership not rechecked')
            expect(sum(1 for par,n in walk(with_cost) if n.key=='cede_province')==len(nodes),'unguarded cession')
            transfers[eid]=len(nodes)
    expected=({k:len(v) for events in TARGETS.values() for k,v in events.items()} if exp else {})
    expect(transfers==expected,'unexpected/missing cessions')
    return {'mission_count':len(missions),'convention':{'event':'american_destiny.1','choices':2,
           'triggered_only':True,'start':'user completes mission; not an automatic date event'},
           'open_door_other_commands':calls,'guarded_transfers_by_event':transfers,'status':'STATIC PASS'}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('archives',nargs='+',type=Path);args=ap.parse_args()
    print(json.dumps({p.name:verify(load(p),'Experimental' in p.stem) for p in args.archives},
                     ensure_ascii=False,indent=2))
