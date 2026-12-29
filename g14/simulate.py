"""Execute subsets of the generated script using the G12 world and a two-country model."""
import copy
from check12 import World
from static import parse
from territory import REG,IDS

class South(World):
    def match(self,n):
        if n.key=='always':return n.value=='yes'
        if n.key=='capital_scope':
            return self.at(self.s['capitals'][self.scope],n)
        if n.key=='num_of_owned_provinces_with':
            return sum(self.at(p,n) for p in self.s[self.scope.lower()])>=int(n.scalar('value'))
        if n.key=='controlled_by' and 'control' in self.s:
            return self.s['control'].get(self.scope)==n.value
        if n.key=='FROM' and 'control' in self.s:
            return self.at('USA' if self.s['tag']=='ADS' else 'ADS',n)
        return super().match(n)
    def at(self,target,n):
        old=self.scope
        try:
            self.scope=target
            return all(self.match(c) for c in n.children() if c.key!='value')
        finally:self.scope=old

def split(root):
    world=South(root)
    world.s['flags'].update('ad_v09_anchor_'+k for k in REG)
    world.s.update(usa=set(IDS),cores=set(IDS))
    for missing in [None,*IDS]:
        w=world.fork()
        s=w.s
        s['usa'].discard(missing)
        w.run('tick')
        if missing==932:
            assert 'event' not in s
            continue
        w.option('ad_lab_v04.3',1)
        w.option('american_destiny.5201',1)
        expected=set(IDS)-{missing}
        assert s['ads']==expected==s['enemy']<=s['cores'] and s['player']=='ADS'
        assert 'ad_12_fought' in s['flags']
        s['is_at_war']='no'
        s['flags'].add('ad_g11_admin')
        if missing:
            s['usa'].add(missing)
            w.run('recover')
            assert not s['autonomy']
        for state,ids in REG.items():
            for p in ids:
                if p==missing:continue
                s['ads'].remove(p)
                s['usa'].add(p)
                w.run('recover')
                w.run('recover')
                assert s['autonomy'][p]==15
                s['treasury']=49
                w.act('works_'+state,False)
                s['treasury']=100
                w.act('works_'+state)
                assert s['treasury']==50
                w.act('works_'+state,False)
    for cause in ('cores','occupied','capital','subject','unregistered'):
        w=world.fork()
        s=w.s
        if cause=='cores':s['cores'].remove(884)
        if cause=='occupied':s['occupied'].add(884)
        if cause=='capital':s['capital']=884
        if cause=='subject':s['subject']=True
        if cause=='unregistered':s['flags'].remove('ad_v09_anchor_tx')
        w.run('tick')
        w.option('ad_lab_v04.3',1)
        w.option('american_destiny.5201',0)
        if cause=='subject':
            assert 'ad_12_quarantine' in s['flags'] and not s.get('goal')
        else:assert 884 in s['usa'] and 884 not in s['enemy']
    for win,lose,key in [('USA','ADS','union'),('ADS','USA','consolidate')]:
        w=world.fork()
        s=w.s
        s.update(tag=win,usa={101,102,103},ads={201,202,203},capitals={'USA':101,'ADS':201})
        s['flags'].add('ad_g10_departed')
        s['south'].add('ad_12_constituted')
        gate=w.terms.first('ad_12_'+key).first('is_allowed')
        cap=s['capitals'][lose]
        for score in (84,85):
            for owners in [(win,win,lose),(lose,win,win),(win,lose,lose),(win,win,'FRA')]:
                s.update(score=score,control=dict(enumerate(owners,cap)))
                assert w.match(gate)==(score==85 and owners==(win,win,lose)),(win,score,owners)

class Notes:
    """No scheduler emulation. Drive the actual reply, renewal and expiry bodies explicitly."""
    def __init__(self,root):
        self.defs=parse((root/'common/scripted_effects/ad_14.txt').read_text())
        self.gates=parse((root/'common/scripted_triggers/ad_14.txt').read_text())
        self.events={n.scalar('id'):n for n in parse((root/'events/ad_14.txt').read_text()).children('country_event')}
        self.states={t:dict(flags=set(),cash=650,war=False,bankrupt=False,ally=True,mods=set()) for t in ('USA','GBR')}
        self.states['USA']['flags'].add('ad_g2_federal_act_done')
    def match(self,t,n):
        k,v=n.key,n.value
        s=self.states[t]
        if k=='NOT':return not any(self.match(t,c) for c in n.children())
        if k=='OR':return any(self.match(t,c) for c in n.children())
        if k in ('USA','GBR'):return all(self.match(k,c) for c in n.children())
        if k=='exists':return v in self.states
        if k=='has_country_flag':return v in s['flags']
        if k=='has_country_modifier':return v in s['mods']
        if k=='tag':return v==t
        if k=='treasury':return s['cash']>=int(v)
        if k=='is_at_war':return s['war']==(v=='yes')
        if k=='war_with':return s['war']
        if k=='alliance_with':return s['ally']
        if k=='is_bankrupt':return s['bankrupt']==(v=='yes')
        if k=='num_of_loans':return False
        if k in ('is_subject','ai'):return v=='no'
        if k=='always':return v=='yes'
        if k=='ad_13_can_export_credit':return 'ad_v2_export_asked' not in s['flags'] and s['cash']>=600
        if k.startswith('ad_14_can_') and not n.group:return self.match(t,self.gates.first(k))
        if n.group and (k in ('limit','AND','trigger') or k.startswith('ad_14_can_')):return all(self.match(t,c) for c in n.children())
        raise AssertionError(k)
    def apply(self,t,items):
        s=self.states[t]
        for c in items.children():
            k,v=c.key,c.value
            if k=='if':
                if self.match(t,c.first('limit')):self.apply(t,c)
            elif k in ('USA','GBR'):self.apply(k,c)
            elif k=='set_country_flag':s['flags'].add(v)
            elif k=='clr_country_flag':s['flags'].discard(v)
            elif k=='add_treasury':s['cash']+=int(v)
            elif k=='add_country_modifier':s['mods'].add(c.scalar('name'))
            elif k=='remove_country_modifier':s['mods'].discard(v)
            elif k in ('limit','name','trigger','ai_chance','add_prestige','country_event'):continue
            else:raise AssertionError(k)
    def fire(self,t,n,i=0):
        ev=self.events['american_destiny.'+str(n)]
        self.apply(t,ev.first('immediate') or ev.children('option')[i])
    def cash(self):return tuple(x['cash'] for x in self.states.values())

def notes(root):
    template=Notes(root)
    for case in ('pay','late','refuse','war','bankrupt','annex','broken','timeout','default','tag','poor','forgive'):
        w=copy.copy(template)
        w.states=copy.deepcopy(template.states)
        us,gb=w.states.values()
        offer=w.defs.first('ad_14_do_offer_GBR')
        w.apply('USA',offer)
        if case=='poor':us['cash']=599
        if case=='tag':
            w.states['SPA']=w.states.pop('GBR')
            w.fire('SPA',5600)
            assert w.cash()==(650,650)
            continue
        if case=='timeout':w.fire('USA',5601)
        w.fire('GBR',5600,int(case=='refuse'))
        w.apply('USA',offer)
        w.fire('GBR',5600)
        if case in ('refuse','timeout','poor'):
            assert w.cash()==(599 if case=='poor' else 650,650)
            continue
        assert w.cash()==(450,850)
        if case=='annex':
            del w.states['GBR']
            w.fire('USA',5604)
            assert w.cash()==(450,) and 'ad_v2_export_loss' in us['flags']
            continue
        if case=='forgive':w.apply('USA',w.defs.first('ad_14_do_forgive_GBR'))
        if case=='war':gb['war']=True
        if case=='bankrupt':gb['bankrupt']=True
        if case=='broken':gb['ally']=False
        if case in ('late','broken'):
            w.fire('GBR',5602,1)
            assert ('ad_14_note_GBR_late' in us['flags'])==(case=='late')
        if case=='default':w.fire('GBR',5602,2)
        w.fire('GBR',5602)
        if case=='late':assert w.cash()==(450,850)
        w.fire('GBR',5603)
        w.fire('GBR',5603)
        w.fire('USA',5604)
        assert w.cash()==((660,640) if case in ('pay','late','broken') else (450,850)),case
        assert sum(w.cash())==1300 and 'ad_14_note_GBR_due' not in us['flags']
