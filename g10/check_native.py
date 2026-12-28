"""Native laboratories: synthetic local inputs only, no simulated province transfer."""
import tempfile, itertools, re
from pathlib import Path
from zipfile import ZipFile
from check import setup,rejected
from stage import stage,PINS,MOD,digest,ROOT
from art import Screen,parse
from PIL import Image
from native import apply, PRIVS, ideas, LOC, institution_data
from union import FREE,IDS
from verify import shape,T,E,H
from tools.ad_geks_codec import mapping,convert

def synthetic(tmp):
    game,_=setup(tmp)
    def put(kind,data):
        p=game/'common'/kind/'fixture.txt'
        p.parent.mkdir(exist_ok=True,parents=True)
        p.write_text('other = { x = 1 }\n'+data+'\n# protected tail\n')
    put('ideas','USA_ideas = { trigger = { tag = USA } free = yes start = {} bonus = {} '+ ' '.join(f'old{i} = {{}}' for i in range(7))+' }')
    put('governments','republic = { reform_levels = { first = { reforms = { aa } } second = { reforms = { bb } } third = { reforms = { cc } } } }')
    put('government_reforms','bb = { icon = bench } cc = { icon = town }')
    put('estates',' '.join('estate_'+s+' = { privileges = { old_'+s+' } }' for s in ('burghers','nobles','church')))
    put('estate_privileges',' '.join('old_'+s+' = { icon = seal }' for s in ('burghers','nobles','church')))
    put('country_tags','AAA = "countries/Test.txt"')
    put('cb_types','cb_reconquest = { }')
    return game

def txt(root,p):return (root/p).read_text(encoding='utf-8-sig')
def snapshot(path):return {p.relative_to(path).as_posix():digest(p.read_bytes()) for p in path.rglob('*') if p.is_file()}

class State(Screen):
    def match(self,n):
        k=n.key
        if k in ('is_valid','can_select','allow'):return all(self.match(c) for c in n.children())
        if k=='government':return n.value==self.s['gov']
        if k=='has_estate':return n.value==self.s['estate']
        if k=='has_estate_privilege':return n.value==self.s['priv']
        return super().match(n)

def check(root,variant,lang):
    def ast(p):return parse(txt(root,p))
    def host(kind):
        raw=txt(root,'common/'+kind+'/fixture.txt')
        assert raw.startswith('other = { x = 1 }') and raw.endswith('# protected tail\n')
        return parse(raw)
    data=txt(root,'localisation/ad_g10_native_l_english.yml')
    if lang=='RU':
        plain=convert(data,mapping(),'decode')
        assert re.search('[а-я]',plain) and convert(plain,mapping(),'encode')==data
    labels=re.findall(r'^ (\w+):0 "',data,re.M)
    assert len(labels)==len(set(labels))
    if variant in ('civic','ports'):
        group=host('ideas').first('USA_ideas')
        assert group.scalar('free')=='yes' and group.first('trigger').scalar('tag')=='USA'
        assert len(group.children())==11 and len(labels)==14
        for k,stats,*_ in ideas(variant):
            key=k if k in ('start','bonus') else 'ad_g10_'+k
            assert {c.key:float(c.value) for c in group.first(key).children()}==stats
            if key.startswith('ad_'):assert key in labels and key+'_desc' in labels
    if variant=='institutions':
        tiers=host('governments').first('republic').first('reform_levels').children()
        defs=ast('common/government_reforms/ad_v2.txt')
        assert len(defs.children())==5 and len(labels)==4
        assert [len(t.first('reforms').children()) for t in tiers]==[1,4,3]
        for tier,k,*_ in institution_data():
            assert [c.value for c in tiers[tier-1].first('reforms').children()].count(k)==1
            assert defs.first(k).first('ai').scalar('factor')=='0'
            assert txt(root,LOC).count(' '+k+'_desc:')+data.count(' '+k+'_desc:')==1
        for h,r,program in itertools.product(range(5),range(5),['federalist','republican','none']):
            f=State((None,None,None),h,r)
            f.s.update(gov='republic')
            f.s['flags'].update(['ad_ext_federalist_debate_rewarded','ad_v12_'+program+'_program'])
            assert [f.match(c.first('trigger')) for c in defs.children()]==[
                h>2 or (h==2 and program=='federalist'),h<2 or (h==2 and program=='republican'),h==2,r<3,True]
            for tag,gov in [('FRA','republic'),('USA','monarchy'),('USA','republic')]:
                f.s.update(tag=tag,gov=gov)
                assert all(f.match(c.first('potential'))==(tag=='USA' and gov=='republic') for c in defs.children())
    if variant=='privileges':
        hosts=host('estates')
        defs=ast('common/estate_privileges/ad_g10.txt')
        assert len(labels)==8 and len(defs.children())==4
        for estate,k,*_ in PRIVS:
            name='ad_g10_'+k
            d=defs.first(name)
            assert [c.value for c in hosts.first('estate_'+estate).first('privileges').children()].count(name)==1
            assert d.first('benefits') and d.first('penalties') and not d.first('on_granted') and d.scalar('can_revoke')=='yes'
            f=State((None,None,None),2,1)
            f.s.update(gov='republic',estate='estate_'+estate,priv=None)
            f.s['flags'].add('ad_patent_system_rewarded')
            assert f.match(d.first('is_valid')) and f.match(d.first('can_select'))
            for other in defs.children():
                if other.key==name:continue
                f.s.update(priv=other.key)
                assert not f.match(d.first('can_select'))
            f.s.update(estate='other')
            assert not f.match(d.first('is_valid'))
            f.s.update(estate='estate_'+estate,tag='FRA')
            assert not f.match(d.first('is_valid'))
    if variant=='split':
        actions=ast('decisions/ad_g10.txt').first('country_decisions')
        assert len(actions.children())==4 and len(labels)==10
        assert Image.open(root/'gfx/flags/ADS.tga').size==(128,128)
        for d in actions.children():
            gate=d.first('potential')
            assert gate.scalar('tag')=='USA' and gate.scalar('ai')=='no'
            assert shape(d.first('effect').first('if').first('limit'))[1]==shape(gate)[1]+shape(d.first('allow'))[1]
        seats=actions.first('ad_g10_secede').first('allow')
        assert {int(n.value) for n in seats.children('controls')}==set(IDS)=={int(n.value) for n in seats.children('owns_core_province')}
        assert all(seats.first(str(i)).scalar('is_capital')=='no' for i in IDS)
        assert 'days =' not in txt(root,'decisions/ad_g10.txt')
        guard=ast(T).first('ad_24_can_union_settlement')
        old=ast('decisions/ad_v04_crisis.txt').first('country_decisions').first('ad_v04_union_settlement')
        assert shape(guard.first('OR'))==shape(old.first('allow').first('OR'))==shape(parse(FREE).first('OR'))
        for departed,readmitted,partition in itertools.product([0,1],repeat=3):
            f=State((ast(T),ast(E),{}),3,4)
            f.s['flags'].add('ad_v04_union_crisis')
            for key,bit in [('departed',departed),('readmitted',readmitted),('partition',partition)]:
                if bit:f.s['flags'].add('ad_g10_'+key)
            allowed=bool(not departed or readmitted or partition)
            assert f.match(guard)==allowed and f.match(old.first('allow'))==allowed
            if not allowed:f.blocked('union_settlement')
            else:
                f.s['flags'].add('ad_v04_union_resolved')
                f.blocked('union_settlement')
    print(lang,variant,'OK',len(labels),'new keys')

def main():
    assert __debug__
    with tempfile.TemporaryDirectory() as raw:
        tmp=Path(raw)
        game=synthetic(tmp)
        old=snapshot(game)
        for profile in PINS:
            if 'Safe' in profile:
                rejected(stage,profile,game,tmp/profile,extra='split')
                assert not (tmp/profile).exists()
                continue
            lang='RU' if 'GEKS' in profile else 'EN'
            with ZipFile(ROOT/'dist'/(profile+'.zip')) as z:
                want={p.split('/',2)[-1]:digest(z.read(p)) for p in z.namelist() if '/'+MOD+'/' in p}
            for variant in ('civic','ports','institutions','privileges','split'):
                out=tmp/(profile+variant)
                stage(profile,game,out,extra=variant)
                root=out/MOD
                check(root,variant,lang)
                result=snapshot(root)
                changed={k for k in want if want[k]!=result[k]}
                assert changed=={'institutions':{LOC},'split':{T,'decisions/ad_v04_crisis.txt'}}.get(variant,set()),changed
                assert snapshot(game)==old
        for kind,var in [('country_tags','split'),('ideas','ports'),('governments','institutions'),('estates','privileges')]:
            path=game/'common'/kind/'fixture.txt'
            dup=path.with_name('duplicate.txt')
            dup.write_bytes(b'ADS = "countries/Collision.txt"' if var=='split' else path.read_bytes())
            rejected(stage,profile.replace('Safe','Experimental'),game,tmp/'fail',extra=var)
            assert not (tmp/'fail').exists()
            dup.unlink()
        print('All native fixtures OK. No engine, war or territorial simulation.')
if __name__=='__main__':main()
