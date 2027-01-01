"""Interpret the generated subset only. Transfer timing and AI are engine assumptions."""
import copy,io,contextlib,itertools,tempfile,pickle,re
from common12 import *
from stage12 import build
from test import Districts,synthetic,snapshot,rejected,convert,mapping,txt
from static import Node
from stage import digest
import conflict

class World(Districts):
    def __init__(self,root):
        super().__init__(root)
        self.s['flags'].difference_update('ad_v04_union_convention ad_v04_union_crisis ad_21_break'.split())
        self.s.update(south=set(),roll=0,score=0,capital=9320,invader='USA',budget=0,troops=[],siege=set())
        self.fx=self.ast('common/scripted_effects/ad_12.txt')
        self.gates=self.ast('common/scripted_triggers/ad_12.txt')
        # G15.2 splits the same term bodies into single-definition engine files.
        # Older G12–G15.1 test payloads retain the aggregate.
        folder=root/'common/peace_treaties'
        if (folder/'ad_12.txt').is_file():
            self.terms=self.ast('common/peace_treaties/ad_12.txt')
        else:
            paths=sorted(folder.glob('ad_12_*.txt'))
            assert {p.stem for p in paths} in ({'ad_12_union','ad_12_independence'},{'ad_12_union','ad_12_independence','ad_12_consolidate'})
            self.terms=parse('\n'.join(p.read_text(encoding='utf-8-sig') for p in paths))
        self.hooks=self.ast('common/on_actions/ad_12.txt')
        for file in ('ad_12','ad_v04_events','ad_21'):
            self.events.update({e.scalar('id'):e for e in self.ast('events/'+file+'.txt').children('country_event')})
    def match(self,n):
        k,v=n.key,n.value
        s=self.s
        if k=='is_allowed' or k.startswith('ad_12_can_'):
            return all(self.match(c) for c in (n if n.group else self.gates.first(k)).children())
        if k=='any_owned_province':
            old=self.scope
            for p in s['ads' if old=='ADS' else 'usa']:
                self.scope=p
                ok=all(self.match(c) for c in n.children())
                self.scope=old
                if ok:return True
            return False
        if k in ('USA','FROM'):
            old=self.scope
            self.scope='USA' if k=='USA' or old=='ADS' else 'ADS'
            ok=all(self.match(c) for c in n.children())
            self.scope=old
            return ok
        if k=='tag':return (self.scope or s['tag'])==v
        if k=='war_score_against':return s['score']>=int(n.scalar('value'))
        if k=='war_with':return s['is_at_war']=='yes'
        if k=='owns' and self.scope=='ADS':return int(v) in s['ads']
        if k=='is_capital':return (self.scope==s['capital'])==(v=='yes')
        if k=='has_province_modifier':return (self.scope,v) in s['damage']
        if k=='province_id':return self.scope==int(v)
        if k=='has_country_flag' and self.scope=='ADS':return v in s['south']
        if k=='owned_by':return self.scope in s[v.lower()]
        if k=='controlled_by':return self.scope in ((s['usa']|s['siege']) if v=='USA' else (s['ads']-s['siege']))
        return super().match(n)
    def apply(self,n):
        s=self.s
        for ch in n.children():
            k,v=ch.key,ch.value
            if k in ('if','else_if','else'):
                if k=='if':taken=False
                if not taken and (k=='else' or self.match(ch.first('limit'))):
                    taken=True
                    self.apply(ch)
            elif k in ('USA','ADS') or k.isdigit():
                old=self.scope
                self.scope=int(k) if k.isdigit() else k
                self.apply(ch)
                self.scope=old
            elif k.startswith('ad_12_'):self.apply(self.fx.first(k))
            elif k=='random':
                if s['roll']<int(ch.scalar('chance')):self.apply(ch)
            elif k in ('chance','limit','name','trigger'):continue
            elif k=='set_country_flag' and self.scope=='ADS':s['south'].add(v)
            elif k=='add_treasury' and self.scope=='ADS':s['budget']+=int(v)
            elif k=='change_government':s['regime']=v
            elif k=='infantry':s['troops'].append(int(v))
            elif k=='remove_country_modifier':s['mods'].pop(v,None)
            elif k=='add_adm_power':s['adm']=s.get('adm',0)+int(v)
            elif k=='switch_tag':s['player']=v
            elif k=='add_casus_belli':s['cb']=ch.scalar('type')
            elif k=='declare_war_with_cb':
                assert s['cb']==ch.scalar('casus_belli')=='ad_12_restore'
                s.update(is_at_war='yes',goal=int(ch.scalar('war_goal_province')))
            elif k=='cede_province':
                assert v=='USA'
                s['ads'].remove(self.scope);s['usa'].add(self.scope)
            elif k=='change_variable':s[ch.scalar('which')]+=int(ch.scalar('value'))
            elif k in ('add_stability','add_war_exhaustion'):s[k]=s.get(k,0)+int(v)
            else:super().apply(Node(None,[ch],0))
    def fork(self):
        w=copy.copy(self)
        w.s=pickle.loads(pickle.dumps(self.s)) # model checkpoint, never external files
        return w
    def run(self,k):self.apply(self.fx.first('ad_12_'+k))
    def act(self,k,valid=True):
        assert self.match(self.gates.first('ad_12_can_'+k))==valid,k
        before=copy.deepcopy(self.s)
        self.run('do_'+k)
        if not valid:assert self.s==before
    def option(self,k,i):
        e=self.events[k]
        op=e.children('option')[i]
        assert self.match(e.first('trigger')) and (not op.first('trigger') or self.match(op.first('trigger')))
        self.apply(op)

def scenarios(root):
    f=World(root)
    for i in range(3):
        assert len(f.events['american_destiny.'+str(2100+i)].first('immediate').children('ad_12_tick'))==1
    for h,roll in itertools.product(range(5),[0,30]):
        w=f.fork();s=w.s;s.update(ad_21_rift=h,roll=roll);w.run('tick')
        assert (s.get('event')=='ad_lab_v04.3')==(h>=3)
        if h==2 and roll==0:
            w.option('american_destiny.5200',0);w.run('tick')
            assert s['treasury']==1940 and s['ad_21_rift']==1
        if h>=3:
            assert w.match(w.events['ad_lab_v04.3'].children('option')[2].first('trigger'))==(h==3)
            if h==3:
                w.option('ad_lab_v04.3',2);w.run('tick')
                assert not s['ads'] and s['mods']['ad_12_concession']==3650 and s['add_stability']==-1
    for k,v in [('capital',932),('cores',set()),('occupied',{932}),('enemy',{932}),('tag','FRA'),('ai','yes')]:
        w=f.fork();w.s[k]=v;w.run('tick');assert 'event' not in w.s
    terminal=f.fork()
    terminal.s['ad_21_rift']=4
    terminal.run('tick')
    conv=terminal.events['ad_lab_v04.3']
    terminal.apply(conv.first('immediate'))
    terminal.s['ad_21_rift']=3
    assert not terminal.match(conv.children('option')[2].first('trigger'))
    f.run('tick');f.option('ad_lab_v04.3',1)
    f.blocked('union_settlement')
    for i in (0,1):
        w=f.fork();w.option('american_destiny.5201',i)
        s=w.s
        assert s['ads']==set(IDS)==s['enemy']==s['cores'] and not s['usa']
        assert s['budget']==80 and len(s['troops'])==3 and s['regime']=='republic'
        assert s['goal']==932 and 'ad_12_fought' in s['flags'] and (s.get('player')=='ADS')==bool(i)
        before=copy.deepcopy(s);w.run('depart');w.run('tick');assert s==before
    delayed=f.fork();delayed.s['truce']=True
    delayed.option('american_destiny.5201',0)
    assert 'goal' not in delayed.s
    delayed.s['truce']=False;delayed.run('tick')
    assert delayed.s['goal']==932
    f.option('american_destiny.5201',0)
    for who,key,threshold in [('USA','union',70),('ADS','independence',60)]:
        t=f.terms.first('ad_12_'+key)
        for score,subject in itertools.product([threshold-1,threshold,100],[False,True]):
            w=f.fork();s=w.s;w.scope=who
            s.update(score=score,subject=subject,capital=932,siege=set(IDS) if who=='USA' else set())
            assert w.match(t.first('is_allowed'))==(score>=threshold and not subject)
            if not subject and score>=threshold:
                if who=='USA':
                    s['ads'].add(1);assert not w.match(t.first('is_allowed'));s['ads'].remove(1)
                    s['siege'].remove(932);assert not w.match(t.first('is_allowed'));s['siege'].add(932)
                w.apply(t.first('effect'))
                if who=='USA':assert s['usa']==set(IDS)==set(s['autonomy']) and not s['ads']
                else:assert 'ad_g10_partition' in s['flags'] and 'ad_12_recognised' in s['south']
    f.s.update(is_at_war='no')
    f.blocked('union_settlement')
    del f.s['mods']['ad_v04_union_pressure']
    for retained,roll in itertools.product([True,False],[0,40]):
        w=f.fork();s=w.s;s.update(usa={932},ads=set(IDS)-{932},roll=roll)
        if not retained:s['enemy'].discard(932)
        w.run('tick')
        assert (s['event']=='american_destiny.5203')==(retained and roll==0)
        if retained and roll==0:
            w.option(s['event'],0);money=s['treasury'];w.run('tick')
            assert money==1970 and s['treasury']==money and s['autonomy']=={932:15}
    for owners in itertools.product('UAT',repeat=5):
        w=f.fork();s=w.s
        u,a=[{p for p,o in zip(IDS,owners) if o==tag} for tag in 'UA']
        s.update(usa=u,ads=a)
        for p in (*IDS,1):
            w.scope=p;w.apply(w.hooks.first('on_province_owner_change'))
        w.scope=None
        assert s['autonomy']==dict.fromkeys(u,15)
        for k in ['on_peace_actor','on_peace_recipient']:w.apply(w.hooks.first(k))
        w.run('tick')
        assert {p for p,m in s['damage']}==u and set(s['enemy'])==set(IDS)
        if u:
            p=min(u);u.remove(p);w.run('recover');u.add(p);w.run('recover')
            assert s['autonomy'][p]==15
        for attr in ('truce','subject'):
            s[attr]=True;w.act('reconquest',False);s[attr]=False
        trial=w.fork();trial.act('reconquest',bool(a))
        if a:assert trial.s['goal']==next(i for i in IDS if i in a)
        w.act('recognise',len(u)<5);w.act('recognise',False)
        assert w.match(w.t.first('ad_24_can_union_settlement')),s
        for p in set(IDS)-u:
            u.add(p);a.discard(p);w.run('recover')
            assert s['autonomy'][p]==15
    for path,i,j in itertools.product(['state_courts','district_command','exile'],range(3),range(3)):
        w=f.fork();s=w.s
        if path!='exile':s.update(usa=set(IDS),ads=set());w.run('tick')
        else:w.act('recognise')
        w.fire('union_settlement');w.blocked('union_settlement');w.fire('emancipation')
        del s['mods']['ad_v04_emancipation_transition']
        w.blocked('reconstruction')
        w.act(path);w.act(path,False)
        if path=='state_courts':
            before=s['treasury'];w.act('works_sc');w.act('works_sc',False)
            assert before-s['treasury']==50 and s['damage'][932,'ad_g11_garrison']==365 and (2537,'ad_g11_devolution') in s['damage']
        w.fire('reconstruction');w.blocked('reconstruction')
        assert 'ad_v04_reconstruction_started' in s['flags']
        w.option('ad_lab_v04.4',i%2)
        w.option('american_destiny.2111',i%2)
        s['flags'].update(['ad_freedmen_done','ad_schools_done'])
        w.blocked('rights');w.act('petition');w.choose(i);w.act('petition',False)
        assert w.match(w.t.first('ad_24_can_rights'))
        w.fire('rights');w.blocked('rights');assert s['mods']['ad_v04_rights']==730
        w.act('withdraw',False);s['mods'].clear()
        if s['damage']:w.act('withdraw',False)
        s['damage'].clear();w.act('withdraw');w.choose(j if i<2 or j else 1);w.act('withdraw',False)
        assert 'ad_g11_e5111_done' in s['flags']

def check(modes=('war',)):
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d);game=synthetic(tmp);before=snapshot(game)
        for profile,sha in PINS.items():
            assert digest((ROOT/'dist'/(profile+'.zip')).read_bytes())==sha
            for mode in modes:
                out=tmp/(profile+mode)
                if 'Safe' in profile:
                    rejected(build,profile,game,out,mode)
                    continue
                with contextlib.redirect_stdout(io.StringIO()):build(profile,game,out,mode)
                rejected(build,profile,game,out,mode)
                root=out/MOD
                for p in root.rglob('*.txt'):
                    if 'ad_12' in p.name or p.name in ['ad_g10.txt','ad_21.txt','ad_v04_events.txt']:parse(p.read_text())
                data=txt(root,'localisation/ad_12_l_english.yml')
                if 'GEKS' in profile:
                    plain=convert(data,mapping(),'decode')
                    assert re.search('[а-я]',plain) and convert(plain,mapping(),'encode')==data
                if mode=='war':
                    assert 'ad_g10_districts' not in txt(root,'decisions/ad_g10.txt')
                    assert len(parse(txt(root,'common/ideas/00_ad_12.txt')).first('ADS_ideas').children())==11
                    scenarios(root)
                else:
                    from domestic import verify
                    verify(root,mode)
                print(profile,mode,'offline OK')
        assert before==snapshot(game)
if __name__=='__main__':check(('war','law','estate'))
