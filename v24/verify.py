"""Independent observations on final archives. This finite fixture is NOT the game."""
import copy, json, re, sys, tempfile, zipfile, subprocess, itertools
from pathlib import Path
from package import ROOT, HERE, MOD, INPUTS, LOC, base, sha
sys.path.insert(0, str(ROOT/'tests/autonomous/script'))
from static import parse
from pilot import check

T = 'common/scripted_triggers/ad_24.txt'
E = 'common/scripted_effects/ad_24.txt'
H = 'events/ad_24.txt'
D = 'decisions/ad_24.txt'


def shape(n):
    return (n.key,[(shape(c)) for c in n.children()] if n.group else n.value)


def verify_scripts(files,original):
    def ast(path): return parse(files[path].decode())
    triggers,effects = ast(T),ast(E)
    pages = ast(H).children('country_event')
    index = {p.scalar('id'):p for p in pages}
    assert len(index)==len(pages)==167
    seen = set()
    def visit(k,ancestors):
        assert k not in ancestors
        if k in seen:return
        seen.add(k)
        p=index[k]
        assert p.scalar('is_triggered_only')=='yes' and p.first('trigger').scalar('tag')=='USA'
        assert p.first('trigger').scalar('ai')=='no' and p.children('option')
        assert p.first('immediate') is None
        for op in p.children('option'):
            for sub in op.children('country_event'):
                assert sub.scalar('days') is None
                visit(sub.scalar('id'),ancestors|{k})
    visit('american_destiny.4000',set())
    assert seen==set(index)
    assert not any(p.endswith('.gui') or p.startswith(('common/custom_gui/','common/disasters/','common/country_tags/')) for p in files)
    for path,data in original.items():
        if path==LOC:
            prior=data.rstrip(b'\n').split(b'\n')
            current=files[path].split(b'\n')
            allowed={b' ad_21_compact_desc', b' ad_exp_law_federal_adopt_desc', b' ad_exp_law_commercial_adopt_desc'}
            edits=[(a,b) for a,b in zip(prior,current) if a!=b]
            assert {a.split(b':')[0] for a,b in edits}==allowed and len(edits)==3
            assert all(a.split(b':')[0]==b.split(b':')[0] for a,b in edits)
            assert b'13' in next(b for a,b in edits if b'ad_21_compact_desc' in a)
        elif not path.startswith('decisions/') and path!='descriptor.mod': assert files[path]==data,path
    actual=set()
    for path,data in original.items():
        if not path.startswith('decisions/'):continue
        old=parse(data.decode()).first('country_decisions')
        new=ast(path).first('country_decisions')
        assert [d.key for d in old.children()]==[d.key for d in new.children()]
        for d in old.children():
            updated=new.first(d.key)
            if shape(d)==shape(updated):continue
            call,=updated.first('effect').children()
            assert call.key.startswith('ad_24_do_') and call.value=='yes'
            k=call.key[len('ad_24_do_'):]
            gate='ad_24_can_'+k
            assert k not in actual
            actual.add(k)
            guard=triggers.first(gate)
            handler,=effects.first(call.key).children()
            assert handler.key=='if' and shape(handler.first('limit'))==('limit',[(gate,'yes')])
            assert shape(handler)[1][1:]==shape(d.first('effect'))[1],k
            assert shape(guard)[1]==shape(updated.first('potential'))[1]+shape(updated.first('allow'))[1]
            expected = shape(d.first('potential'))[1]
            if ('ai','no') not in expected:expected.insert(0,('ai','no'))
            assert shape(updated.first('potential'))[1]==expected
            assert guard.scalar('ai')=='no' and guard.scalar('tag')=='USA'
            assert shape(updated.first('ai_will_do'))==shape(d.first('ai_will_do'))
            if k not in ('federal','commercial'):assert shape(updated.first('allow'))==shape(d.first('allow'))
            buttons=[o for page in pages for o in page.children('option') if o.scalar(call.key)=='yes']
            assert len(buttons)==1 and shape(buttons[0].first('trigger'))==('trigger',[(gate,'yes')])
            assert [c.key for c in buttons[0].children()]==['name','trigger',call.key]
    assert len(actual)==len(effects.children())==len(triggers.children())==28
    for p in [H,D,E]:
        assert not re.search(rb'american_destiny\.210[012]\b',files[p])
    assert files[D].count(b'american_destiny.4000')==1
    return triggers,effects,index


class Fixture:
    """Only handles tested country primitives. No time, UI, queue or engine scopes."""
    def __init__(self,tree,h,r):
        self.t,self.e,self.pages=tree
        self.s={'tag':'USA','ai':'no','is_at_war':'no','stability':1,'treasury':500,
                'ad_21_house':h,'ad_21_rift':r,'ad_v09_registered_3':'yes',
                'flags':set('ad_federal_laws_rewarded ad_g2_federal_act_done ad_public_credit_rewarded'.split()),'mods':{}}

    def match(self,n):
        k,v=n.key,n.value
        if k=='NOT':
            assert len(n.children())==1
            return not self.match(n.children()[0])
        if k=='OR':return any(self.match(c) for c in n.children())
        if k in ('limit','trigger','AND') or (n.group and k.startswith('ad_24_can_')):
            return all(self.match(c) for c in n.children())
        if k.startswith('ad_24_can_'):return self.match(self.t.first(k))==(v=='yes')
        if k=='check_variable':return self.s[n.scalar('which')]>=int(n.scalar('value'))
        if k=='has_country_modifier':return v in self.s['mods']
        if k=='has_country_flag':return v in self.s['flags']
        if k in ('treasury','stability'):return self.s[k]>=int(v)
        if k in ('tag','ai','is_at_war','ad_v09_registered_3'):return self.s[k]==v
        raise ValueError(k)

    def execute(self,n):
        for c in n.children():
            k,v=c.key,c.value
            if k in ('limit','custom_tooltip'):continue
            if k=='if':
                if self.match(c.first('limit')):self.execute(c)
            elif k=='add_treasury':self.s['treasury']+=int(v)
            elif k=='set_country_flag':self.s['flags'].add(v)
            elif k=='add_country_modifier':self.s['mods'][c.scalar('name')]=int(c.scalar('duration'))
            elif k in ('set_variable','change_variable'):
                key=c.scalar('which')
                self.s[key]=(self.s[key] if k=='change_variable' else 0)+int(c.scalar('value'))
            else:raise ValueError(k)

    def fire(self,k):self.execute(self.e.first('ad_24_do_'+k))
    def blocked(self,k):
        before=copy.deepcopy(self.s)
        self.fire(k)
        assert self.s==before,k


def simulate(tree):
    for h,r in itertools.product(range(5),repeat=2):
        f=Fixture(tree,h,r)
        visible=[o for o in tree[2]['american_destiny.4000'].children('option')
                 if not o.first('trigger') or f.match(o.first('trigger'))]
        assert len(visible)==4
        assert any(o.scalar('name')=='ad_24_4000_o1' for o in visible)==(r>=3)
        for k,valid,price,house,rift in [
            ('federal',h>=2,25,min(h+1,4),r),('commercial',h<=2,25,max(h-1,0),r),
            ('bond',h>=3,80,2,r),('compact',h<2,80,2,r),('mediation',r>=2,90,2,r-2),
            ('federalist',True,75,min(h+1,4),r),('republican',True,75,max(h-1,0),r),
            *[(f'caucus_{i}',h==i and (h!=2 or r>0),60,2,max(0,r-1)) for i in range(5)]]:
            f=Fixture(tree,h,r)
            assert f.match(f.t.first('ad_24_can_'+k))==valid
            if not valid:
                f.blocked(k)
                continue
            for field,value in [('tag','FRA'),('treasury',price-1),('ai','yes')]:
                other=Fixture(tree,h,r)
                other.s[field]=value
                other.blocked(k)
            f.fire(k)
            assert (f.s['treasury'],f.s['ad_21_house'],f.s['ad_21_rift'])==(500-price,house,rift)
            f.s.update(ad_21_house=h,ad_21_rift=r)
            f.blocked(k)
            if k in ('federalist','republican'):
                f.blocked('federalist' if k=='republican' else 'republican')
            if k in ('commercial','federal'):
                f.blocked('commercial' if k=='federal' else 'federal')
                assert list(f.s['mods'].values())==[365]
                f.s['mods'].clear()
                f.fire(k)
                assert f.s['treasury']==450
    f=Fixture(tree,2,4)
    f.s['flags'].add('ad_v04_union_convention')
    f.blocked('mediation')
    f=Fixture(tree,1,1)
    f.s['ad_v09_registered_3']='no'
    f.blocked('compact')


def install_test(path):
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        with zipfile.ZipFile(path) as z:z.extractall(tmp)
        game=tmp/'game'
        (game/'missions').mkdir(parents=True)
        fixture=game/'missions/USA_Missions.txt'
        raw=b'usa_missions_main = { potential = { tag = USA } } other = { slot = 3 }'
        fixture.write_bytes(raw)
        def run(dest,*opts):
            return subprocess.run([sys.executable,str(tmp/path.stem/'install.py'),str(game),str(tmp/dest/'mod'),*opts],capture_output=True)
        assert not run('user').returncode
        assert run('user').returncode
        if 'Safe' in path.stem:assert b'Experimental-only' in run('lab','--reforms').stderr
        assert not run('diag','--no-art').returncode
        assert b'picture =' not in (tmp/'diag/mod'/MOD/H).read_bytes()
        assert fixture.read_bytes()==raw and b'other = ' in (tmp/'user/mod'/MOD/'missions/USA_Missions.txt').read_bytes()
        (tmp/path.stem/MOD/H).write_text('damaged')
        assert b'SHA-256 mismatch' in run('bad').stderr


def main():
    check()
    for source in INPUTS:
        raw=base(source)
        path=ROOT/source.replace('2.3','2.4')
        with zipfile.ZipFile(path) as z:
            pre=path.stem+'/'+MOD+'/'
            f={k[len(pre):]:z.read(k) for k in z.namelist() if k.startswith(pre)}
        simulate(verify_scripts(f,raw))
        install_test(path)
        for file,old,new in [(E,b'add_treasury = -80',b'add_treasury = 80'),
            (T,b'NOT = { has_country_flag = ad_21_bond_done }',b''),
            (H,b'ad_24_do_compact = yes',b'ad_24_do_bond = yes'),
            (H,b'american_destiny.4001 }',b'american_destiny.4000 }'),
            (D,b'american_destiny.4000',b'american_destiny.2100')]:
            assert old in f[file]
            try:verify_scripts({**f,file:f[file].replace(old,new,1)},raw)
            except AssertionError:continue
            raise AssertionError('missed mutation '+str(old))
        print(path.name,sha(path.read_bytes()),'STATIC PASS: graph, 28 contracts, fixture install, 5 mutations. SIMULATION PASS: 25 scale pairs x 12 actions.')
if __name__=='__main__':main()
