"""Offline regression. The territorial fixture interprets a deliberately small subset."""
import sys, tempfile, itertools, re, copy, json
from pathlib import Path
from zipfile import ZipFile
import panel
from panel import ROOT, HERE
sys.path.append(str(ROOT/'g10'))
import check, check_native as base
from check_native import synthetic, snapshot, State, txt, rejected
from verify import parse,shape,T,E
from stage import stage,MOD,PINS
from native import institution_data, PRIVS, ideas, LOC
from options import stats
from union import IDS, GUARDS
from tools.ad_geks_codec import convert,mapping

class Districts(State):
    def __init__(self,root):
        self.ast=lambda p:parse(txt(root,p))
        super().__init__((self.ast(T),self.ast(E),{}),3,3)
        self.actions=self.ast('decisions/ad_g10.txt').first('country_decisions')
        self.events={e.scalar('id'):e for e in self.ast('events/ad_g11.txt').children('country_event')}
        self.s['flags'].update('ad_v04_union_convention ad_v04_union_crisis ad_21_break ad_v09_anchor_sc ad_v09_anchor_ga'.split())
        self.s.update(usa=set(IDS),ads=set(),cores=set(IDS),enemy=set(),occupied=set(),capital=None,subject=False,truce=False,damage={},autonomy={},treasury=2000)
        self.scope=None
    def match(self,n):
        s=self.s
        k,v=n.key,n.value
        if k=='exists':return bool(s['ads'])
        if k=='is_subject':return not s['subject'] if self.scope=='ADS' else True
        if k=='alliance_with':return False
        if k=='truce_with':return s['truce']
        if k=='owns_core_province':return int(v) in s['usa'] & s['cores']
        if k=='owns':return int(v) in s['usa']
        if k=='controls':return int(v) in s['usa']-s['occupied']
        if k=='any_owned_province':return bool(s['enemy']&s['usa'])
        if k=='is_capital':return self.scope!=s['capital']
        if k=='is_city':return True
        if k in ('owned_by','controlled_by'):return self.scope in s['ads'] and (k=='owned_by' or self.scope not in s['occupied'])
        if k=='is_core':return self.scope in s['cores' if v=='USA' else 'enemy']
        if k=='ADS' or k.isdigit():
            saved=self.scope
            self.scope=k if k=='ADS' else int(k)
            ok=all(self.match(ch) for ch in n.children())
            self.scope=saved
            return ok
        return super().match(n)
    def apply(self,n):
        s=self.s
        taken=False
        for ch in n.children():
            k,v=ch.key,ch.value
            if k in ('limit','name','trigger'):continue
            if k.isdigit():
                self.scope=int(k)
                self.apply(ch)
                self.scope=None
            elif k in ('if','else_if','else'):
                if k=='if':taken=False
                if not taken and (k=='else' or self.match(ch.first('limit'))):
                    self.apply(ch)
                    taken=True
            elif k=='release':
                # Adverse fixture drops every USA core. The script must repair them.
                s['ads']=s['enemy'].copy()
                s['usa']-=s['ads']
                s['cores']-=s['ads']
            elif k=='declare_war_with_cb':s['goal']=int(ch.scalar('war_goal_province'))
            elif k=='country_event':s['event']=ch.scalar('id')
            elif k=='add_core':s['enemy' if v=='ADS' else 'cores'].add(self.scope)
            elif k=='remove_core':
                assert v=='ADS'
                s['enemy'].discard(self.scope)
            elif k=='add_local_autonomy':s['autonomy'][self.scope]=s['autonomy'].get(self.scope,0)+int(v)
            elif k=='add_province_modifier':s['damage'][self.scope,ch.scalar('name')]=int(ch.scalar('duration'))
            elif k=='remove_province_modifier':s['damage'].pop((self.scope,v),None)
            elif k=='set_country_flag':s['flags'].add(v)
            elif k=='clr_country_flag':s['flags'].discard(v)
            elif k=='add_country_modifier':s['mods'][ch.scalar('name')]=int(ch.scalar('duration'))
            elif k=='set_variable':s[ch.scalar('which')]=int(ch.scalar('value'))
            elif k=='custom_tooltip':continue
            elif k=='add_treasury':s['treasury']+=int(v)
            elif k=='add_prestige':s['prestige']=s.get('prestige',0)+int(v)
            else:raise AssertionError(k)
    def fire(self,k):self.apply(self.e.first('ad_24_do_'+k))
    def act(self,key,valid=True):
        d=self.actions.first('ad_g10_'+key)
        assert (self.match(d.first('potential')) and self.match(d.first('allow')))==valid,key
        before=copy.deepcopy(self.s)
        self.apply(d.first('effect'))
        if not valid:assert before==self.s
    def choose(self,index):
        ev=self.events[self.s['event']]
        assert self.match(ev.first('trigger'))
        op=ev.children('option')[index]
        assert self.match(op.first('trigger'))
        self.apply(op)
        assert not self.match(ev.first('trigger'))
        before=copy.deepcopy(self.s)
        self.apply(op)
        assert before==self.s

def war(root):
    f=Districts(root)
    for d in f.actions.children():
        assert shape(d.first('effect').first('if').first('limit'))[1]==shape(d.first('potential'))[1]+shape(d.first('allow'))[1]
    for k,guard in GUARDS.items():
        old=f.ast('decisions/ad_v04_crisis.txt').first('country_decisions').first('ad_v04_'+k)
        new=f.t.first('ad_24_can_'+k)
        assert shape(old.first('allow').first('OR'))==shape(new.first('OR'))==shape(parse(guard).first('OR'))
        assert f.match(parse(guard).first('OR')) # peace
    for k,value in [('capital',932),('cores',set()),('occupied',{2542}),('enemy',{932}),('tag','FRA'),('ai','yes')]:
        prev=f.s[k]; f.s[k]=value; f.act('secede',False); f.s[k]=prev
    f.act('secede'); f.act('secede',False)
    assert f.s['cores']==set(IDS)==f.s['ads']==f.s['enemy']
    f.blocked('union_settlement')
    # All partitions of the five anchors between three owners.
    for owners in itertools.product('UAT',repeat=5):
        w=copy.copy(f); s=w.s=copy.deepcopy(f.s)
        u,a=[{p for p,o in zip(IDS,owners) if o==tag} for tag in 'UA']
        s.update(usa=u,ads=a)
        w.act('districts',bool(u));w.act('districts',False)
        assert s['autonomy']==dict.fromkeys(u,15)
        assert {p for p,m in s['damage']}==u
        if u:
            p=min(u);s['usa'].remove(p);w.act('districts',False);s['usa'].add(p);w.act('districts',False)
        for attr in ['truce','subject']:
            s[attr]=True;w.act('reconquest',False);s[attr]=False
        w.act('reconquest',bool(a))
        if a:assert s['goal']==next(i for i in IDS if i in a)
        full=len(u)==5
        w.act('courts',full)
        w.act('recognise',not full)
        w.act('recognise',False);w.act('reconquest',False)
        assert s.get('prestige',0)==(0 if full else -10)
        assert w.match(w.t.first('ad_24_can_union_settlement'))
        if not full:
            p=min(set(IDS)-u);s['usa'].add(p);s['ads'].discard(p)
            s['occupied'].add(p);w.act('districts',False);s['occupied'].clear()
            w.act('districts');assert s['autonomy'][p]==15
    for path,i,j in itertools.product(['state_courts','district_command','exile'],range(3),range(3)):
        w=copy.copy(f);s=w.s=copy.deepcopy(f.s)
        if path!='exile':s.update(usa=set(IDS),ads=set());w.act('districts');w.act('courts')
        else:w.act('recognise')
        w.fire('union_settlement');w.blocked('union_settlement')
        w.fire('emancipation');w.blocked('reconstruction')
        del s['mods']['ad_v04_emancipation_transition']
        w.blocked('reconstruction')
        funds=s['treasury']
        if path!='exile':
            s['treasury']=0;w.act(path,False);s['treasury']=funds
        w.act(path);w.act(path,False)
        assert funds-s['treasury']=={'exile':0,'state_courts':40,'district_command':120}[path]
        assert w.match(w.t.first('ad_24_can_reconstruction'))
        s['flags'].update(['ad_v04_reconstruction_started','ad_v04_reconstruction_completed','ad_21_rolls','ad_freedmen_done','ad_schools_done'])
        w.blocked('rights');w.act('petition');w.choose(i);w.act('petition',False)
        assert w.match(w.t.first('ad_24_can_rights'))
        s['flags'].add('ad_v04_rights_act');s['mods']['ad_v04_rights']=730
        w.act('withdraw',False);s['mods'].clear();w.act('withdraw');w.choose(j if i<2 or j else 1);w.act('withdraw',False)
        assert all(0<days<=3650 and p in s['usa'] for (p,k),days in s['damage'].items())
        s['damage']={k:d-3650 for k,d in s['damage'].items() if d>3650}
        assert not s['damage']
    # Declining protection, without Bureau or schools, must never require money.
    s['flags'].difference_update(['ad_g11_e5110_done','ad_g11_hearing','ad_freedmen_done','ad_schools_done'])
    s['flags'].add('ad_g11_pending')
    s['treasury']=0
    ev=w.events['american_destiny.5110']
    assert [w.match(op.first('trigger')) for op in ev.children('option')]==[False,False,True]
    print('Territorial fixture: 243 partitions, 27 recovery runs (including repeated routes), dual guards OK')

def layers(root,variant,lang):
    data=txt(root,'localisation/ad_g10_native_l_english.yml')
    if lang=='RU':
        plain=convert(data,mapping(),'decode')
        assert convert(plain,mapping(),'encode')==data and re.search('[а-я]',plain)
    keys=re.findall(r'^ (\w+):0 "',data,re.M)
    assert len(keys)==len(set(keys))
    def ast(p):return parse(txt(root,p))
    if variant=='scaled':
        defs=ast('common/estate_privileges/ad_g10.txt')
        for est,k,*_ in PRIVS:
            d=defs.first('ad_g10_'+k)
            axis='loyalty' if k=='schools' else 'influence'
            m,=d.first(axis+'_scaled_conditional_modifier').first('modifier').children()
            assert not d.first('benefits').first(m.key)
            assert float(m.value)==stats(k,2)[m.key]
            for influence in [0,.25,.5,.75,1]:
                assert abs(influence*float(m.value))<=abs(stats(k,2)[m.key])
        return
    if variant=='split':
        assert len(keys)==2+20+7+10,len(keys)
        events=[m for path in (root/'events').glob('*.txt') for m in re.findall(r'(?m)^\s*(?:country_event\s*=\s*\{\s*)?id\s*=\s*(american_destiny\.511[01])\b',txt(root,path.relative_to(root)))]
        assert sorted(events)==['american_destiny.5110','american_destiny.5111'],events
        war(root)
        return
    combined=variant in ('federal','mercantile')
    if combined or variant in ('ports','civic'):
        group=ast('common/ideas/fixture.txt').first('USA_ideas')
        assert len(group.children())==11 and group.first('trigger').scalar('tag')=='USA'
        for key,mod,*_ in ideas({'federal':'civic','mercantile':'ports'}.get(variant,variant)):
            label=key if key in ('start','bonus') else 'ad_g10_'+key
            assert {n.key:float(n.value) for n in group.first(label).children()}==mod
    if combined or variant=='institutions':
        tree=ast('common/government_reforms/ad_v2.txt')
        tiers=ast('common/governments/fixture.txt').first('republic').first('reform_levels').children()
        assert [len(t.first('reforms').children()) for t in tiers]==[1,8,3]
        for t,k,*_ in institution_data():
            assert k in [n.value for n in tiers[t-1].first('reforms').children()]
            assert {n.key:float(n.value) for n in tree.first(k).first('modifiers').children()}==stats(k)
            assert txt(root,LOC).count(' '+k+'_desc:')+data.count(' '+k+'_desc:')==1
        for h,r,p in itertools.product(range(5),range(5),['federalist','republican','none']):
            f=State((None,None,None),h,r)
            f.s['flags'].update(['ad_ext_federalist_debate_rewarded','ad_v12_'+p+'_program'])
            assert [f.match(c.first('trigger')) for c in tree.children()]==[h>2 or h==2 and p=='federalist',h<2 or h==2 and p=='republican',h==2,r<3,True,True,False,True,True]
    if combined or variant=='privileges':
        defs=ast('common/estate_privileges/ad_g10.txt')
        for est,k,*_ in PRIVS:
            d=defs.first('ad_g10_'+k)
            assert {n.key:float(n.value) for n in d.first('benefits').children()}==stats(k)
            assert not d.first('on_granted') and d.scalar('can_revoke')=='yes'
            f=State((None,None,None),2,1)
            f.s.update(gov='republic',estate='estate_'+est)
            f.s['flags'].add('ad_patent_system_rewarded')
            assert f.match(d.first('is_valid'))
            for e,other,*_ in PRIVS:
                f.s.update(priv='ad_g10_'+other)
                assert f.match(d.first('can_select'))==(other==k or e!=est)
            f.s['estate']='none'
            assert not f.match(d.first('is_valid'))
    print(lang,variant,len(keys),'keys')

def main():
    assert __debug__
    check.main()
    for mode in ['civic','ports']:
        assert sum(len(s) for _,s,*_ in ideas(mode))==10
        assert len(ideas(mode))==9
    from PIL import ImageFont
    from inventory import inventory
    fonts=sorted(Path('/usr/share/fonts').rglob('LiberationSerif-Regular.ttf'))
    if fonts:
        _,_,_,labels,layout=panel.panel()
        for scale in (1,1.25,1.5):
            slack=[]
            for name,kind,x,y,w,h,tex in layout:
                if kind=='icon':continue
                size=16 if kind=='button' else 19 if 'title' in name else 15
                font=ImageFont.truetype(str(fonts[0]),round(size*scale))
                for line in labels[name+'_label']:
                    a,b,c,d=font.getbbox(line)
                    assert d-b<=h*scale and c-a<=(w-(20 if kind=='button' else 0))*scale,(name,line)
                    slack.append(w*scale-c+a)
            print('Preview proxy',scale,'minimum horizontal slack',min(slack))
    else: print('SKIP preview metrics: Liberation Serif unavailable')

    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d);game=synthetic(tmp);before=snapshot(game)
        inv=inventory(game)
        assert not inv['missing'] and {inv['reforms'][k]['tier'] for k in ['bb','cc']}=={2,3}
        assert 'USA_ideas' in inv['ideas'] and 'old_church' in inv['privileges']
        for profile in PINS:
            for variant in ['civic','ports','institutions','privileges','scaled','federal','mercantile','split']:
                out=tmp/(profile+variant)
                if 'Safe' in profile:
                    rejected(stage,profile,game,out,extra=variant)
                    continue
                stage(profile,game,out,extra=variant)
                root=out/MOD
                layers(root,variant,'RU' if 'GEKS' in profile else 'EN')
                with ZipFile(ROOT/'dist'/(profile+'.zip')) as z:
                    for p in z.namelist():
                        if p.endswith('/'+E):assert z.read(p)==(root/E).read_bytes()
                assert snapshot(game)==before
        for kind,v in [('ideas','civic'),('governments','federal'),('estates','privileges'),('country_tags','split')]:
            p=game/'common'/kind/'fixture.txt'
            dup=p.with_name('dup.txt');dup.write_bytes(b'ADS = "countries/Collision.txt"' if kind=='country_tags' else p.read_bytes())
            rejected(stage,profile.replace('Safe','Experimental'),game,tmp/'bad',extra=v)
            assert not (tmp/'bad').exists()
            dup.unlink()
    print('16 private experimental assemblies. Safe and duplicate inputs rejected. No game execution.')
if __name__=='__main__':main()
