"""G13 static and bounded model verification; no EU4, no fabricated engine result."""
import collections,copy,csv,itertools,json,os,re,shutil,subprocess,sys,tempfile,zipfile
from pathlib import Path
from context import *
import integrate,dev2,ideas,reconstruction,helper,lifecycle
from check12 import synthetic,scenarios,World,snapshot
from verify import Fixture
from static import audit
from domestic import verify as verify_domestic
from tools.ad_geks_codec import convert,mapping
import openpyxl

REPORT=ROOT/'docs/g13/test-results.json'

def rejected(fn,*args,**kwargs):
    try:fn(*args,**kwargs)
    except (ValueError,FileExistsError,KeyError,zipfile.BadZipFile):return
    raise AssertionError('negative control accepted')

def ast(root,p):return parse((root/p).read_text(encoding='utf-8-sig'))

def tree_check(root,profile,chosen):
    t,e=ast(root,T),ast(root,E);events={};locs={}
    for p in sorted((root/'events').glob('*.txt')):
        for n in parse(p.read_text(encoding='utf-8-sig')).children():
            if n.key not in ('country_event','province_event'):continue
            k=n.scalar('id');assert k not in events,(p,k);events[k]=n
    # All localization keys are unique in the actual authored payload, no missing or duplicated G13 keys.
    for p in sorted((root/'localisation').glob('*.yml')):
        raw=p.read_text(encoding='utf-8-sig')
        if p.name.startswith('ad_13') and 'RU_GEKS' in profile:
            plain=convert(raw,mapping(),'decode');assert re.search('[а-я]',plain) and convert(plain,mapping(),'encode')==raw
        for k in re.findall(r'(?m)^\s*([\w.\-]+):\d*\s*"',raw):
            assert k not in locs,(k,p,locs.get(k));locs[k]=p.name
    diag=[e for k,e in events.items() if k.startswith('american_destiny.53')];assert len(diag)==(56 if profile.endswith('_Safe') else 57),len(diag)
    for event in diag:
        assert event.scalar('is_triggered_only')=='yes' and not event.first('immediate') and not event.first('after')
        for key in ('title','desc'):assert event.scalar(key) in locs
        for op in event.children('option'):
            assert op.scalar('name') in locs
            assert {c.key for c in op.children()}<= {'name','trigger','country_event'}
            for sub in op.children('country_event'):assert sub.scalar('id') in events and sub.scalar('days') is None
    # Derived reasons are mutually exclusive and exactly match effective canonical predicates, not a new gate.
    keys=set(dev2.NAMES)
    for k,x in enumerate(sorted(t.children(),key=lambda n:n.key)):
        name=x.key.removeprefix('ad_24_can_');assert name in keys
        tx=LEDGER[name];d=ast(root,tx['path']).first('country_decisions').first(tx['decision'])
        assert collections.Counter(map(repr,shape(x)[1]))==collections.Counter(map(repr,shape(d.first('potential'))[1]+shape(d.first('allow'))[1])),name
        fx=e.first('ad_24_do_'+name);assert len(fx.children())==1 and shape(fx.first('if').first('limit'))==('limit',[(x.key,'yes')])
        assert shape(fx.first('if'))[1][1:]==shape(parse(LEDGER[name]['effect']))[1],name
        # One unchanged paid menu option plus read-only explanation link.
        opts=[o for ev in events.values() for o in ev.children('option') if o.scalar('ad_24_do_'+name)=='yes'];assert len(opts)==1
        assert shape(opts[0].first('trigger'))==('trigger',[(x.key,'yes')])
        ev=next(n for n in diag if n.scalar('title')=='ad_13_'+name)
        expected=[]
        for i,c in enumerate(x.children()):
            expected.append(('trigger',[shape(p) for p in x.children()[:i]]+[('NOT',[shape(c)])]))
        assert [shape(o.first('trigger')) for o in ev.children('option')[:len(expected)]]==expected,name
    assert len(t.children())==len(e.children())==28
    lt=ast(root,'common/scripted_triggers/ad_13_actions.txt');le=ast(root,'common/scripted_effects/ad_13_actions.txt')
    # Compare original native decision bodies directly with the pinned dev1 archive.
    raw=integrate.readzip(ROOT/integrate.PROFILES[profile],integrate.PINS[integrate.PROFILES[profile]]);old={k.removeprefix('american_destiny_v24/'):v for k,v in raw.items() if k.startswith('american_destiny_v24/')}
    natives=lifecycle.actions(old);assert len(lt.children())==len(le.children())==len(natives)
    for k,(path,name) in natives.items():
        original=parse(old[path].decode()).first('country_decisions').first(name);current=ast(root,path).first('country_decisions').first(name);gate=lt.first('ad_13_can_'+k);effect=le.first('ad_13_do_'+k).first('if')
        assert shape(gate)[1]==shape(current.first('potential'))[1]+shape(current.first('allow'))[1]
        assert shape(effect.first('limit'))==('limit',[(gate.key,'yes')]) and shape(effect)[1][1:]==shape(original.first('effect'))[1]
        assert shape(current.first('effect'))[1]==[('ad_13_do_'+k,'yes')]
        ev=next(n for n in diag if n.scalar('title')=='ad_13_'+k)
        for i,c in enumerate(gate.children()):assert shape(ev.children('option')[i].first('trigger'))==('trigger',[shape(p) for p in gate.children()[:i]]+[('NOT',[shape(c)])])
    assert len([p for p in diag if p.scalar('title').startswith('ad_13_petitions_')])==2
    assert len([p for p in diag if p.scalar('title').startswith('ad_13_petition_')])==16
    assert not any(root.rglob('countrygovernmentview.gui'))
    war='war' in chosen
    assert (root/'common/country_tags/ad_g10.txt').exists()==war
    assert (root/'common/government_reforms/ad_v2.txt').exists()==('law' in chosen)
    assert (root/'common/estate_privileges/ad_g10.txt').exists()==('estate' in chosen)
    for n in (2100,2101,2102):assert len(events['american_destiny.'+str(n)].first('immediate').children('ad_12_tick'))==int(war)
    if war:
        assert not any('ad_g10_secede' in p.read_text() for p in (root/'decisions').glob('*.txt'))
        assert len(ast(root,'common/ideas/00_ad_12.txt').first('ADS_ideas').children())==11
    # Reuse existing partial structural tool. Synthetic native host isn't an engine installation.
    report=audit(root);assert not report['counts'].get('FAIL'),[f for f in report['findings'] if f['status']=='FAIL']
    return {'events':len(events),'locale_keys':len(locs),'diagnostic_actions':len(diag)-2,'static':report['counts'],'checks':report['checks_evaluated'],'unsupported':[{'check':f['check'],'message':f['message']} for f in report['findings'] if f['status']=='UNSUPPORTED']}

class Charter(Fixture):
    def __init__(self,t,e):super().__init__((t,e,{}),2,2);self.s['flags'].add('ad_corporate_charters_rewarded');self.s.update(provinces=[],loans=0,queue=[]);self.p=None
    def match(self,n):
        if n.key in ('any_owned_province','num_of_owned_provinces_with'):
            count=0
            for p in self.s['provinces']:
                if not p['owned']:continue
                self.p=p;count+=all(self.match(c) for c in n.children() if c.key!='value');self.p=None
            return count>0 if n.key=='any_owned_province' else count>=int(n.scalar('value'))
        if n.key=='is_core' and self.p is not None:return self.p['core'] and n.value=='ROOT'
        if n.key=='is_city' and self.p is not None:return self.p['city']==(n.value=='yes')
        if n.key=='trade_goods' and self.p is not None:return self.p['good']==n.value
        if n.key=='num_of_loans':return self.s['loans']>=int(n.value)
        if n.key=='always':return n.value=='yes'
        if n.key and n.key.startswith('ad_13_can_'):return all(self.match(c) for c in (n if n.group else self.lt.first(n.key)).children())
        if n.key=='continent' and self.p is not None:return self.p.get('continent')==n.value
        if n.key=='has_port' and self.p is not None:return self.p.get('port',False)==(n.value=='yes')
        if n.key=='has_province_flag' and self.p is not None:return n.value in self.p.get('flags',set())
        if n.key=='has_building' and self.p is not None:return n.value in self.p.get('buildings',set())
        if n.key and n.key.startswith('ad_21_live_'):return n.key in self.s['flags']
        if n.key=='if':return self.match(n.first('limit'))
        return super().match(n)
    def execute(self,n):
        taken=False
        for c in n.children():
            if c.key in ('name','trigger','limit'):continue
            if c.key=='country_event':self.s['queue'].append((c.scalar('id'),c.scalar('days')))
            elif c.key=='remove_country_modifier':self.s['mods'].pop(c.value,None)
            elif c.key in ('if','else_if','else'):
                if c.key=='if':taken=False
                if not taken and (c.key=='else' or self.match(c.first('limit'))):taken=True;self.execute(c)
            else:super().execute(type(c)(None,[c],0))

def charter_test(root):
    t,e=ast(root,T),ast(root,E);di={n.scalar('title'):n for n in ast(root,'events/ad_13_explain.txt').children('country_event')};count=0
    for k,(_,_,good,_) in dev2.SECTORS.items():
        other=[x for x in dev2.SECTORS if x!=k];price=40 if k=='fur' else 50
        for slots,occupied,supplier,cool,atwar,money in itertools.product(range(1,4),itertools.product((False,True),repeat=3),[False,True],[False,True],[False,True],[price-1,price]):
            f=Charter(t,e);s=f.s;s['treasury']=money;s['is_at_war']='yes' if atwar else 'no';s['provinces']=[dict(owned=True,core=True,city=True,good=good)] if supplier else []
            if slots>=2:s['flags'].add('ad_exp_slots_2')
            if slots==3:s['flags'].add('ad_exp_slots_3')
            for otherkey,bit in zip(other,occupied):
                if bit:s['mods']['ad_exp_company_'+otherkey]=365
            if cool:s['mods']['ad_exp_company_'+k+'_cooldown']=1
            valid=supplier and not cool and not atwar and money>=price and sum(occupied)<slots
            assert f.match(t.first('ad_24_can_charter_'+k))==valid
            ev=di['ad_13_charter_'+k];visible=[o for o in ev.children('option') if o.first('trigger') and f.match(o.first('trigger'))];assert len(visible)==1
            assert (visible[0].scalar('name')=='ad_13_eligible')==valid
            before=copy.deepcopy(s)
            if not valid:f.blocked('charter_'+k)
            else:
                # supplier loss while open; ownership, core, trade good and city loss independently
                for field,bad in [('owned',False),('core',False),('city',False),('good','grain')]:
                    stale=Charter(t,e);stale.s=copy.deepcopy(before);stale.s['provinces'][0][field]=bad;stale.blocked('charter_'+k);count+=1
                f.fire('charter_'+k);assert s['treasury']==money-price and s['mods']['ad_exp_company_'+k]==365 and s['queue'][-1][1]=='270';f.blocked('charter_'+k)
            count+=1
        f=Charter(t,e);f.s['provinces']=[dict(owned=True,core=True,city=True,good=good)];f.s['mods']['ad_exp_company_'+k+'_cooldown']=1;f.blocked('charter_'+k);f.s['mods'].clear();f.fire('charter_'+k);assert f.s['mods']['ad_exp_company_'+k]==365;count+=2
        # One investment globally and credit squeeze, even if underlying supplier changes while menu open.
        for loans in [0,3]:
            f=Charter(t,e);f.s['provinces']=[dict(owned=True,core=True,city=True,good=good)];f.s['mods']['ad_exp_company_'+k]=365;f.s['loans']=loans
            stale=copy.deepcopy(f.s);f.s['provinces'][0]['good']='grain';f.blocked('invest_'+k);f.s=stale
            f.fire('invest_'+k);assert f.s['treasury']==350 and 'ad_v2_underwritten' in f.s['flags'];assert f.s['mods']['ad_v2_squeeze' if loans>=3 else 'ad_v2_'+k+'_capital']==(1095 if loans>=3 else 3650)
            f.blocked('invest_'+k);count+=3
    return count


def legacy_model(root):
    t,e=ast(root,T),ast(root,E);lt,le=ast(root,'common/scripted_triggers/ad_13_actions.txt'),ast(root,'common/scripted_effects/ad_13_actions.txt');count=0
    events={n.scalar('id'):n for n in ast(root,'events/ad_21.txt').children('country_event')}
    def make(k):
        f=Charter(t,e);f.lt=lt;f.s['flags'].add('ad_early_industry_rewarded');f.s['mods']['ad_exp_company_'+k]=365;f.s['mods']['ad_21_works_'+k]=365;f.s['provinces']=[dict(owned=True,core=True,city=True,good=dev2.SECTORS[k][2])];return f
    for i,k in enumerate(dev2.SECTORS):
        f=make(k);act=le.first('ad_13_do_cancel_'+k);f.execute(act);assert 'ad_exp_company_'+k not in f.s['mods'] and 'ad_21_works_'+k not in f.s['mods'] and f.s['mods']['ad_exp_company_'+k+'_cooldown']==365;before=copy.deepcopy(f.s);f.execute(act);assert f.s==before;count+=2
        f=make(k);f.s['loans']=3;ev=events['american_destiny.'+str(2400+i)];op=ev.children('option')[0];assert f.match(ev.first('trigger')) and f.match(op.first('trigger'));f.s['provinces'][0]['owned']=False;before=copy.deepcopy(f.s);f.execute(op);assert f.s==before;count+=1
        f=make(k);f.s['loans']=3;op=ev.children('option')[0];f.execute(op);assert f.s['treasury']==430 and f.s['mods']['ad_21_receivership']==730 and 'ad_21_works_'+k not in f.s['mods'];count+=1
        f=make(k);f.s['loans']=3;op=ev.children('option')[1];f.execute(op);before=copy.deepcopy(f.s);f.execute(op);assert f.s==before and 'ad_exp_company_'+k not in f.s['mods'];count+=2
        f=make(k);f.s['provinces'].append(dict(f.s['provinces'][0]));act=le.first('ad_13_do_scale_'+k);assert f.match(lt.first('ad_13_can_scale_'+k));f.execute(act);assert f.s['treasury']==390 and 'ad_21_scale_'+k+'_done' in f.s['flags'];before=copy.deepcopy(f.s);f.execute(act);assert f.s==before;count+=2
    f=make('fur');f.s['flags'].add('ad_ext_industrial_standards_rewarded');a=le.first('ad_13_do_slots_2');f.execute(a);assert f.s['treasury']==400;before=copy.deepcopy(f.s);f.execute(a);assert f.s==before;a=le.first('ad_13_do_slots_3');f.execute(a);assert f.s['treasury']==200;before=copy.deepcopy(f.s);f.execute(a);assert f.s==before;count+=4
    f=make('fur');f.s['flags'].add('ad_declaration_rewarded');f.s['provinces']=[dict(owned=True,core=True,city=True,good='grain',continent='north_america',port=True,buildings={'marketplace'})];a=le.first('ad_13_do_petition_english');assert f.match(lt.first('ad_13_can_petition_english'));f.s['provinces'][0]['owned']=False;before=copy.deepcopy(f.s);f.execute(a);assert f.s==before;f.s['provinces'][0]['owned']=True;f.execute(a);assert f.s['treasury']==425 and 'ad_21_petition_english_done' in f.s['flags'];before=copy.deepcopy(f.s);f.execute(a);assert f.s==before;count+=3
    return count

def partial(root):
    from union import IDS,REGIONS
    count=0
    for state,ids in REGIONS.items():
        w=World(root);s=w.s;s['flags'].update('ad_g10_departed ad_g11_admin ad_v04_emancipation_act ad_v04_union_resolved ad_g10_partition'.split());s['enemy']=set(IDS);s['usa']={ids[0]};s['ads']=set(IDS)-s['usa'];s['cores']=set(IDS)
        w.run('recover');assert s['autonomy']=={ids[0]:15};price=s['treasury'];w.act('works_'+state);assert s['treasury']==price-50;w.act('works_'+state,False);count+=3
        for p in ids[1:]:
            # Simulated save/reload, then late return even after national withdrawal.
            w=w.fork();s=w.s;s['flags'].add('ad_g11_withdrawn');s['usa'].add(p);s['ads'].discard(p);w.run('recover');assert s['autonomy'][p]==15 and 'ad_13_works_'+str(p) not in s['flags'];money=s['treasury'];w.act('works_'+state);assert s['treasury']==money-50;w.act('works_'+state,False)
            s['usa'].remove(p);w.run('recover');s['usa'].add(p);w.run('recover');assert s['autonomy'][p]==15;w.act('works_'+state,False);count+=5
    # A late returned/damaged district while final withdrawal is open must not close the crisis or charge.
    w=World(root);s=w.s;s['flags'].update('ad_g10_departed ad_g11_admin ad_v04_emancipation_act ad_v04_union_resolved ad_g10_partition ad_v04_rights_act'.split());s['usa']={IDS[0]};s['ads']=set(IDS)-s['usa'];s['cores']=set(IDS);s['enemy']=set(IDS);w.run('recover');s['damage'].clear();w.act('withdraw');assert 'ad_g11_withdrawn' not in s['flags']
    ev=w.events['american_destiny.5111'];op=ev.children('option')[1];s['usa'].add(IDS[1]);s['ads'].discard(IDS[1]);w.run('recover');assert not w.match(ev.first('trigger'));before=copy.deepcopy(s);w.apply(op);assert s==before and 'ad_g11_withdrawn' not in s['flags'];s['damage'].clear();w.act('withdraw');w.choose(1);assert 'ad_g11_withdrawn' in s['flags'];count+=4
    return count

def ideas_fixture(tmp):
    book=ROOT/'docs/g12/ideas.xlsx';original=sha(book.read_bytes());rows=ideas.catalog();chosen=[];keys=set()
    for k,r in rows.items():
        if r['Ключ EU4'] not in keys:chosen.append(k);keys.add(r['Ключ EU4'])
        if len(chosen)==10:break
    wb=openpyxl.load_workbook(book);s=wb['Выбор'];v=wb.create_sheet('Эффекты');v.append(['slot','key','value'])
    for i,k in enumerate(chosen,1):s.cell(i+5,3,k);r=rows[k];v.append([i,r['Ключ EU4'],str(ideas.bounds(r)[0])])
    # Add an explicitly chosen second modifier from the catalog, no duplicate.
    extra=next(r for r in rows.values() if r['Ключ EU4'] not in keys);v.append([3,extra['Ключ EU4'],str(ideas.bounds(extra)[0])]);p=tmp/'synthetic_selection.xlsx';wb.save(p)
    assert sha(book.read_bytes())==original and all(r['id'] is None for r in ideas.selection(book));rejected(ideas.selection,book,None,True)
    assert len(ideas.selection(p,complete=True)[2]['modifiers'])==2
    s.cell(7,3,chosen[0]);bad=tmp/'duplicate.xlsx';wb.save(bad);rejected(ideas.selection,bad,None,True);return p

def main():
    assert __debug__
    receipts={};models={};negative=0
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d);game=synthetic(tmp);before=snapshot(game);copies=tmp/'rebuild';man=integrate.build(copies)
        original=json.loads((integrate.HERE/'dist/manifest.json').read_text());assert man==original
        for profile,v in man['profiles'].items():assert (copies/(profile+'.zip')).read_bytes()==(integrate.HERE/'dist'/(profile+'.zip')).read_bytes()
        selection=ideas_fixture(tmp);negative+=2
        for profile in sorted(integrate.PROFILES):
            lang=integrate.lang(profile)
            opts=[()] if profile.endswith('_Safe') else [tuple(k for k,b in zip(('war','law','estate'),bits) if b) for bits in itertools.product((0,1),repeat=3)]
            if profile.endswith('_Safe'):
                for k in ('war','law','estate','ideas'):
                    rejected(integrate.stage,profile,game,tmp/'bad',[k],selection if k=='ideas' else None,fixture=True);negative+=1
            else:opts.extend([('ideas',),('war','law','estate','ideas')])
            for i,chosen in enumerate(opts):
                out=tmp/(profile+'-'+str(i));r=integrate.stage(profile,game,out,chosen,selection if 'ideas' in chosen else None,fixture=True);root=out/integrate.MOD
                x=tree_check(root,profile,chosen);x['file_count']=len(r['files']);x['package_sha256']=r['package_sha256'];receipts[profile+' '+('+'.join(chosen) or 'base')]=x
                if 'law' in chosen:verify_domestic(root,'law')
                if 'estate' in chosen:verify_domestic(root,'estate')
                if 'ideas' in chosen:
                    host=root/'common/ideas/fixture.txt';raw=host.read_text();assert raw.startswith('other = { x = 1 }') and raw.endswith('# protected tail\n');assert len(parse(raw).first('USA_ideas').children())==11
                if not chosen:models[profile+' charter']=charter_test(root);models[profile+' lifecycle']=legacy_model(root)
                if set(chosen)=={'war','law','estate'}:
                    scenarios(root);models[lang+' G12 scenarios']='SIMULATION PASS; existing scenario function';models[lang+' late regional']=partial(root)
                    # rebuild from fresh temp path, exact mod file hashes across runs
                    again=tmp/(profile+'-repeat');other=integrate.stage(profile,game,again,chosen,fixture=True);assert r['files']==other['files']
                rejected(integrate.stage,profile,game,out,chosen,selection if 'ideas' in chosen else None,fixture=True);negative+=1
                assert snapshot(game)==before
        # Real adapter must reject malformed host and damaged input, not proceed with arbitrary native content.
        profile='American_Destiny_2.4_IP1_EN_Experimental';tag=game/'common/country_tags/fixture.txt';prior=tag.read_bytes();tag.write_bytes(prior+b'\nADS = "countries/Other.txt"\n');rejected(integrate.stage,profile,game,tmp/'bad',['war'],fixture=True);tag.write_bytes(prior);negative+=1
        corrupt=tmp/'corrupt';shutil.copytree(copies,corrupt);p=corrupt/(profile+'.zip');p.write_bytes(p.read_bytes()+b'x');rejected(integrate.stage,profile,game,tmp/'bad',[],packages=corrupt,fixture=True);negative+=1
        rejected(integrate.stage,profile,game,tmp/'bad',['war','war'],fixture=True);negative+=1
        rejected(integrate.stage,profile,game,tmp/'bad',[],fixture=False);negative+=1 # no actual exe/version in fixture
        # Confirm local backup/rollback and coexistence of other versions. No owner PC used.
        mods=tmp/'user/mod';mods.mkdir(parents=True);(mods/'american_destiny_v24').mkdir();(mods/'american_destiny_v24/untouched').write_text('old');(mods/'american_destiny_v24.mod').write_text('previous')
        first=helper.install_profile(profile,game,mods,fixture=True);old=snapshot(mods/integrate.MOD);rejected(helper.install_profile,profile,game,mods,fixture=True);negative+=1
        nextp=helper.install_profile(profile,game,mods,['war'],replace=True,fixture=True);assert nextp['backup'] and snapshot(mods/integrate.MOD)!=old
        back=helper.rollback(mods,nextp['backup']);assert snapshot(mods/integrate.MOD)==old and back['previous_preserved'];assert (mods/'american_destiny_v24/untouched').read_text()=='old' and (mods/'american_destiny_v24.mod').read_text()=='previous';assert snapshot(game)==before
        # Source checks unchanged across staged runs.
        for rel,expected in integrate.PINS.items():assert sha((ROOT/rel).read_bytes())==expected
    result={'status':'STATIC PASS / bounded SIMULATION PASS','base_profiles':4,'private_fixture_profiles':len(receipts),'profiles':receipts,'model_checks':models,'negative_controls_passed':negative,'original_inputs_unchanged':True,'engine':'NOT TESTED','visual':'NOT TESTED','geks_live':'BLOCKED','foch':'BLOCKED: executable not provided; do not claim Foch pass','helper':'STATIC/SIMULATION PASS on synthetic Linux folders; Windows UI/launcher NOT TESTED'}
    REPORT.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print('G13 checked:',len(receipts),'fixture profiles,',negative,'negative controls;',models)
if __name__=='__main__':main()
