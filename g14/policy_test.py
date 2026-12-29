"""Additional transaction tests. No simulated clock is reported as engine time."""
from build import *
from simulate import Notes
from verify13 import synthetic
from static import parse
from contextlib import redirect_stdout
import io

class Committee(Notes):
    def __init__(self,root):
        super().__init__(root)
        self.states['USA'].update(house=2,rift=1,loans=3,opinion=80,control=True,owner=True)
        self.states['USA']['flags'].update(('ad_public_credit_rewarded','ad_recognition_rewarded','ad_g10_departed','ad_g11_admin','ad_g11_roll_932'))
    def match(self,t,n):
        k,v=n.key,n.value
        p=self.states['USA']
        if k=='check_variable':return p[n.scalar('which').split('_')[-1]]>=int(n.scalar('value'))
        if k=='has_opinion':return p['opinion']>=int(n.scalar('value'))
        if k=='num_of_loans':return p['loans']>=int(v)
        if k=='inflation':return False
        if k=='932':return all(self.match(t,x) for x in n.children())
        if k=='owns':return p['owner'] and v=='932'
        if k=='controls':return p['control'] and v=='932'
        if k in ('is_city','is_core'):return True
        return super().match(t,n)
    def apply(self,t,n):
        for x in n.children():
            if x.key=='change_variable':
                self.states[t][x.scalar('which').split('_')[-1]]+=int(x.scalar('value'))
            elif x.key=='932':self.apply(t,x)
            elif x.key=='add_province_modifier':
                self.states[t]['district']=x.scalar('name')
            elif x.key=='random':
                assert int(x.scalar('chance'))==30
                for sub in x.children():
                    if sub.key!='chance':super().apply(t,type(x)(None,[sub],0))
            else:super().apply(t,type(x)(None,[x],0))
    def action(self,key):self.apply('USA',self.defs.first('ad_14_do_'+key))
    def clause(self,term):
        return next(c for c in self.defs.first('ad_14_session').first('if').children('if') if term in str(c))

def checks(root):
    for cash,control,owner in [(34,True,True),(35,False,True),(35,True,False),(35,True,True)]:
        w=Committee(root)
        s=w.states['USA']
        s.update(cash=cash,control=control,owner=owner)
        w.action('school_932')
        w.action('school_932')
        valid=cash>=35 and control and owner
        assert s['cash']==cash-35*valid and bool(s.get('district'))==valid
    for kind in ('protected','reserve','works','natural','healthy'):
        w=Committee(root)
        s=w.states['USA']
        if kind in ('protected','reserve'):w.action('reserve')
        if kind=='protected':w.action('audit')
        if kind=='healthy':s['loans']=0
        # Isolate the panic rule and force its random roll to succeed.
        crisis=w.clause('ad_14_panic')
        if w.match('USA',crisis.first('limit')):w.apply('USA',crisis)
        if kind in ('protected','healthy'):
            assert 'ad_14_panic' not in s['flags']
            continue
        w.fire('USA',5410,int(kind!='reserve'))
        w.fire('USA',5410,int(kind!='reserve'))
        if kind=='reserve':
            assert s['cash']==440 and 'ad_14_slump' not in s['flags']
            continue
        assert 'ad_14_m_slump' in s['mods']
        if kind=='works':
            w.action('works')
            w.action('works')
            assert s['cash']==520 and s['house']==0
        else:
            s['mods'].discard('ad_14_m_slump')
            expiry=w.clause('ad_14_m_recovery')
            assert w.match('USA',expiry.first('limit'))
            w.apply('USA',expiry)
            assert s['cash']==650
        assert 'ad_14_m_recovery' in s['mods'] and 'ad_14_slump' not in s['flags']
    for mode in ('refuse','timeout','war','opinion','end','expiry'):
        w=Committee(root)
        us,gb=w.states.values()
        gb['ally']=False
        w.action('invite_GBR')
        if mode=='timeout':w.fire('USA',5530)
        if mode=='opinion':us['opinion']=0
        w.fire('GBR',5520,int(mode=='refuse'))
        w.fire('GBR',5520)
        if mode in ('timeout','opinion','refuse'):
            assert w.cash()==(650,650)
            continue
        assert w.cash()==(580,650) and all('ad_14_m_pact' in s['mods'] for s in (us,gb))
        if mode=='expiry':w.fire('USA',5540)
        if mode=='end':w.action('end_GBR')
        if mode=='war':
            us['war']=True
            war=w.clause('ad_14_partner_GBR')
            assert w.match('USA',war.first('limit'))
            w.apply('USA',war)
        assert all('ad_14_m_pact' not in s['mods'] for s in (us,gb))
    w=Committee(root)
    s=w.states['USA']
    s['flags'].update(('ad_constitution_rewarded','ad_14_confirmed'))
    w.apply('USA',w.defs.first('ad_14_honours'))
    assert 'ad_14_award_charter' in s['flags']
    s['flags'].remove('ad_constitution_rewarded')
    w.apply('USA',w.defs.first('ad_14_honours'))
    assert 'ad_14_award_charter' in s['flags'] and s['cash']==650

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder:
        tmp=Path(folder)
        game=synthetic(tmp)
        for profile in sorted(base.PROFILES):
            if not profile.endswith('Experimental'):continue
            target=tmp/profile
            with redirect_stdout(io.StringIO()):build(profile,game,target,COMBINED,fixture=True)
            checks(target/MOD)
            print(profile,'SIMULATION PASS: district, crisis, pact, honours')
