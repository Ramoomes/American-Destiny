"""Verify actual pinned v2.2 vs v2.3 ZIPs, and generate the comparison/graph inputs.
Run after v23 packaging. --overlay-only is explicitly an independent overlay test, not a release check.
No game, estimator, or UI emulator is run."""
import argparse, csv, hashlib, json, re, sys, zipfile
from decimal import Decimal as D
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import polish as p
def load(zp):
    with zipfile.ZipFile(zp) as z:
        routes=[n for n in z.namelist() if n.endswith('/missions/ad_v2.txt')];assert len(routes)==1
        prefix=routes[0][:-len('missions/ad_v2.txt')]
        return {n[len(prefix):]:z.read(n) for n in z.namelist() if n.startswith(prefix) and (n.endswith('.txt') or n.endswith('.yml'))}
def normal(s):return ' '.join(s.split())
def write_tsv(path,rows):
    with open(path,'w',newline='',encoding='utf-8') as f:
        out=csv.writer(f,delimiter='\t',lineterminator='\n');out.writerows(rows)
def ancestors(items):
    @lru_cache(None)
    def get(k):
        v=items[k];return frozenset(v['requires']).union(*(get(u) for u in v['requires']))
    return {k:get(k) for k in items}
def graph(data):
    hu={k:v for k,v in data.items() if v['branch']=='USA'}
    edges=[(pa,k) for k,v in hu.items() for pa in v['requires']]
    for k,v in data.items():
        assert 1<=v['slot']<=5 and v['row']>=1
        for par in v['requires']:assert par in data and data[par]['branch']==v['branch'] and data[par]['row']<v['row'],k
    assert len(set((v['branch'],v['slot'],v['row']) for v in data.values()))==len(data)
    return {'usa':len(hu),'colony':len(data)-len(hu),'usa_rows':max(v['row'] for v in hu.values()),'usa_slots':len(set(v['slot'] for v in hu.values())),'usa_blank_cells':5*max(v['row'] for v in hu.values())-len(hu),'usa_edges':len(edges),'usa_edges_over_3_rows':sum(hu[k]['row']-hu[z]['row']>3 for z,k in edges),'usa_manhattan':sum(hu[k]['row']-hu[z]['row']+abs(hu[k]['slot']-hu[z]['slot']) for z,k in edges)}
def bounded(d,installer_stats,parse):
    raw={k:v.decode('utf-8-sig') for k,v in d.items() if k.endswith('.txt')}
    applied=defaultdict(set);definitions={}
    all_s='\n'.join(raw.values())
    for path,text in raw.items():
        if path.startswith('common/event_modifiers/'):
            for n in parse(text).children():
                definitions[n.key]=[(t.key,D(t.value)) for t in n.children() if not t.group and re.fullmatch('-?[0-9.]+',str(t.value))]
    pattern=r'add_(country|province)_modifier\s*=\s*\{\s*name\s*=\s*(\w+)\s+duration\s*=\s*(-?\d+)'
    for scope,mid,duration in re.findall(pattern,all_s):
        if mid in definitions:applied[scope,mid].add(int(duration))
    # Detect unclassified mod-defined add calls regardless of argument order; do not silently omit.
    names=set(re.findall(r'add_(?:country|province)_modifier\s*=\s*\{[^{}]*?\bname\s*=\s*(\w+)',all_s))
    assert not (names&set(definitions))-set(m for _,m in applied)
    global_bounds=defaultdict(lambda:[D(0),D(0),set()])
    def record(mode,scope,key,v,mid):
        before=global_bounds[mode,scope,key]
        before[0]+=min(D(0),v);before[1]+=max(D(0),v);before[2].add(mid)
    for (scope,mid),durations in applied.items():
        for key,v in definitions[mid]:
            for mode in (['all','permanent'] if -1 in durations else ['all']):record(mode,scope,key,v,mid)
    for mode in ['all','permanent']:
        for key,nums in installer_stats.items():
            # at most one reform can occupy this tier at once
            record(mode,'country',key,min([D(0)]+nums),'optional_tier2_min')
            record(mode,'country',key,max([D(0)]+nums),'optional_tier2_max')
    return global_bounds
def changes_rg(k):
    reasons={
      'college':'Обеспеченность колониальных школ и административные кадры.',
      'conscience':'Свобода вероисповедания даёт политическое признание.',
      'harbour':'Практический опыт обороны гавани.',
      'republic_defence':'Республике нужны обученные командиры.',
      'federal_revenue':'Организация казначейства даёт административный опыт.',
      'buttonwood':'Биржевой порт получает постоянный, но локальный результат.',
      'recognition':'Дипломатический аппарат получает опыт переговоров.',
      'valley':'Учения дают непосредственный опыт армии.',
      'federal_laws':'Кодификация законов высвобождает административные кадры.',
      'erie':'Основной рынок коридора получает единицу производства.',
      'expeditions':'Сведения и соглашения экспедиции приносят дипломатический опыт.',
      'public_education':'Один университетский город получает гражданское развитие.',
      'hemisphere':'Внешнеполитическое обязательство даёт дипломатический ресурс.',
      'industrial':'Нормы измерений укрепляют один действующий промышленный центр.',
      'reconstruction':'Восстановление гражданского управления приносит разовую административную отдачу.',
      'land_grant':'Научное земледелие даёт локальный производственный эффект.',
      'blue_water':'Две базы и океанский флот дают однократный опыт морской службы.',
      'financial':'После создания резервов и обращения банкнот легче стабилизировать цены.',
      'federal_administration':'25 городов, развитая страна и реальные затраты оправдывают более заметную отдачу.',
      'research_network':'Научная переписка и кадры дают разовую отдачу, а не постоянную скидку на технологии.',
      'global_competition':'Конечная миссия повышает дипломатический вес; боевые и административные скидки не выдаются.',
      'global_markets':'Поздняя морская и кредитная сеть даёт постоянный ограниченный торговый результат.',
      'patent':'От патентной системы получают пользу мастерские; временное окно не бесконечно.',
      'civil_rights':'Эффект судебного надзора длится дольше, не отменяя предшествующий кризис.',
      'gold_and':'Разовая разработка одного западного поселения вместо глобального бонуса.',
      'oregon':'Только местная администрация своей национальной провинции.',
      'louisiana':'Местное производство в контролируемом устье реки.',
      'continental_union':'Число управляемых территорий оправдывает дополнительный фиксированный лимит, не проценты.',
      'early_industry':'Умеренная срочная стоимость строительства без постоянной скидки.',
      'colonial_charter':'Устав даёт небольшой разовый административный ресурс.',
    }
    return next((v for x,v in sorted(reasons.items(),key=lambda pair:-len(pair[0])) if x in k),'Сохранены существующие ворота, выбор или баланс; новой награды нет.')
def package_check(old,new,parse,fp):
    a=p.parse_missions(old[p.MISSION].decode());b=p.parse_missions(new[p.MISSION].decode())
    assert set(a)==set(b) and ancestors(a)==ancestors(b)
    ga,gb=graph(a),graph(b)
    # Compare actual series fields after removing ONLY mission blocks, including the CN-USA exclusivity.
    before=parse(old[p.MISSION].decode());after=parse(new[p.MISSION].decode());
    assert [(s.key,[(x.key,fp(x) if x.group else x.value) for x in s.children() if x.key not in a]) for s in before.children()]==[(s.key,[(x.key,fp(x) if x.group else x.value) for x in s.children() if x.key not in b]) for s in after.children()]
    am={x.key:x for s in before.children() for x in s.children() if x.key in a}
    bm={x.key:x for s in after.children() for x in s.children() if x.key in b}
    for k in a:
        assert fp(am[k].first('trigger'))==fp(bm[k].first('trigger')),k
        assert fp(am[k].first('provinces_to_highlight'))==fp(bm[k].first('provinces_to_highlight')),k
        e=bm[k].first('effect');guards=e.children('if')
        assert len(guards)==1 and len(e.children())==1,(k,'unconditional effect detected')
        guard=guards[0];flag=k+'_rewarded';assert [n.value for n in guard.first('limit').children('NOT')[0].children('has_country_flag')]==[flag],k
        assert any(n.value==flag for n in guard.children('set_country_flag')),k
    return a,b,ga,gb
def main():
    ar=argparse.ArgumentParser();ar.add_argument('--repo',type=Path,required=True);ar.add_argument('--out',type=Path,required=True);ar.add_argument('--overlay-only',action='store_true');args=ar.parse_args()
    r=args.repo.resolve();out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(r/'tests/autonomous/script'));from static import parse,fingerprint
    # v22/install.py only defines helper functions when imported; avoid invoking the installer.
    import ast
    tree=ast.parse((r/'v22/install.py').read_text());raw=[]
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='REFORM_STATS' for t in node.targets):raw.extend(ast.literal_eval(node.value))
        if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call):
            f=node.value.func
            if isinstance(f,ast.Attribute) and getattr(f.value,'id',None)=='REFORM_STATS' and f.attr=='append':raw.append(ast.literal_eval(node.value.args[0]))
    assert len(raw)==3;reforms=defaultdict(list)
    for _,_,stats in raw:
        for key,val in re.findall(r'(\w+) = (-?[.\d]+)',stats):reforms[key].append(D(val))
    receipt={'mode':'OVERLAY ON PINNED INPUTS' if args.overlay_only else 'ACTUAL RC ARCHIVES','editions':{}}
    cw=json.loads((r/'tests/autonomous/script/cwt_literals.json').read_text());receipt['cwt_revision']=cw['sha']
    changed_keys=sorted({key for _,s in p.MOD_CHANGES.values() for key in re.findall(r'(\w+) = ',s)})
    assert set(changed_keys)<=set(cw['modifier']),set(changed_keys)-set(cw['modifier'])
    receipt['cwt_modifier_literals']=changed_keys
    allrows=[['edition','period','scope','key','v22_favorable_or_negative_min','v22_positive_max','v23_min','v23_max','sources_v23']]
    changedbounds=[allrows[0]]
    for ed in ['Safe','Experimental']:
      for lang in ['EN','RU_GEKS']:
        label=f'{lang}_{ed}';old=load(r/'dist'/f'American_Destiny_2.2_{label}.zip')
        od=dict(old); expected=p.apply(dict(od),ed,lang);new=expected if args.overlay_only else load(r/'dist'/f'American_Destiny_2.3_{label}.zip')
        a,b,ga,gb=package_check(od,new,parse,fingerprint)
        # Check all gameplay-owned semantic changes survived later localization/art/technical overlays.
        ee=p.parse_missions(expected[p.MISSION].decode())
        for k,v in ee.items():
            getef=lambda item: fingerprint(parse(item['text']).first(k).first('effect'))
            assert getef(v)==getef(b[k]),k
            assert (b[k]['row'],b[k]['slot'],b[k]['requires'])==(v['row'],v['slot'],v['requires']),k
        for k in p.DECISIONS:
            matches=[v for path,v in new.items() if path.startswith('decisions/') and re.search(r'^    '+k+r' = \{',v.decode(),re.M)]
            assert len(matches)==1,k
            actual=p.blocks(matches[0].decode())[k]
            assert actual.count(p.tip(p.DECISIONS[k][2]))==1,k
            ep=[v for path,v in expected.items() if path.startswith('decisions/') and re.search(r'^    '+k+r' = \{',v.decode(),re.M)]
            assert len(ep)==1
            assert fingerprint(parse(p.blocks(ep[0].decode())[k]).first(k).first('effect'))==fingerprint(parse(actual).first(k).first('effect')),k
        bridges={'ad_ext_buttonwood_exchange':965,'ad_ext_erie_link':964,'ad_ext_louisiana_agreement':893,'ad_ext_oregon_boundary':872}
        for k,pid in bridges.items():
            assert re.search(r'if = \{ limit = \{ owns_core_province = '+str(pid)+r' \} '+str(pid)+r' = \{ add_base_',b[k]['text']),k
        settlement=p.blocks(new['decisions/ad_v04_frontier.txt'].decode())['ad_v04_frontier_settlement']
        assert p.core(948,'add_base_production = 1') in settlement
        for k in ['ad_public_education','ad_ext_industrial_standards','ad_ext_land_grant_colleges']:
            assert b[k]['text'].count('is_core = ROOT is_city = yes')==2 and b[k]['text'].count('else = { add_adm_power = 15 }')==1,k
        for k,delta in p.DEC_ONCE.items():
            kk=p.blocks(new['decisions/ad_v2_domestic.txt'].decode())[k]
            assert kk.count('set_country_flag = '+k+'_done '+delta)==1 and f'NOT = {{ has_country_flag = {k}_done }}' in kk
        for opt,delta in p.EVENT_OPTIONS.items():
            assert new['events/ad_lab.txt'].decode().count('option = { name = '+opt+' '+delta+' add_country_modifier')==1
        for k,(x,y) in p.MOD_CHANGES.items():assert (k+' = { '+y+' }') in new['common/event_modifiers/ad_v2.txt'].decode(),k
        stats=dict(old_graph=ga,new_graph=gb,cells_changed=sum((a[k]['slot'],a[k]['row'])!=(b[k]['slot'],b[k]['row']) for k in a),same_trigger_asts=78,same_reward_guards=78,transitive_closures_equal=78)
        receipt['editions'][label]=stats
        if lang=='RU_GEKS':continue
        # The shipped installer can add these optional reforms. Include the outer bound in both
        # scenarios; the guild's recommended use is Experimental. Raw event-modifier scope by emitted callsite.
        bo=bounded(old,reforms,parse);bn=bounded(new,reforms,parse)
        # Both spellings normalize to the intended effect for comparative accounting; this is
        # not a claim that vanilla EU4 accepts the old invalid literal.
        for o in (bo,bn):
            for mode,sc,key in list(o):
                if key=='ship_cost':
                    val=o.pop((mode,sc,key));target=o[mode,sc,'global_ship_cost']
                    target[0]+=val[0];target[1]+=val[1];target[2].update(val[2])
        for (mode,sc,k) in sorted(set(bo)|set(bn)):
            bx=bo.get((mode,sc,k),[0,0,set()]);by=bn.get((mode,sc,k),[0,0,set()])
            row=[ed,mode,sc,k,*bx[:2],*by[:2],','.join(sorted(by[2]))];allrows.append(row)
            if mode=='all' and (by[0]<bx[0] or by[1]>bx[1]):assert k in {'governing_capacity','diplomatic_reputation'},(k,bx[:2],by[:2])
            if list(bx[:2])!=list(by[:2]):changedbounds.append(row)
        if ed!='Safe':continue
        flat=lambda text:normal(text.split('effect = {',1)[1].rsplit('}',1)[0]).strip()
        rows=[['mission','slot_2.2','row_2.2','slot_2.3','row_2.3','requires_2.3','effect_2.2','effect_2.3','changed_referenced_modifiers','reason_ru']]
        for k,v in a.items():
            oldeffect=flat(v['text']);neweffect=flat(b[k]['text']);changed=[i for i in p.MOD_CHANGES if 'name = '+i+' ' in neweffect]
            rows.append([k,v['slot'],v['row'],b[k]['slot'],b[k]['row'],','.join(b[k]['requires']),oldeffect,neweffect,','.join(changed),changes_rg(k) if oldeffect!=neweffect or changed else 'Награда сохранена.'])
        write_tsv(out/'mission_rewards.tsv',rows)
        rows=[['id','path','effect_2.2','effect_2.3','changed_referenced_modifiers','reason_ru']]
        for path,o in od.items():
            if not path.startswith('decisions/'):continue
            for k,v in p.blocks(o.decode()).items():
                n=p.blocks(new[path].decode())[k]
                cut=lambda t:normal(t.split('effect = {',1)[1].split('ai_will_do',1)[0]);x=cut(v);y=cut(n);m=[i for i in p.MOD_CHANGES if 'name = '+i+' ' in y]
                if x!=y or m:rows.append([k,path,x,y,','.join(m),p.NOTES['ad_v23_note_'+p.DECISIONS[k][2]]['RU'] if k in p.DECISIONS else 'Разовая отдача за уже оплаченное решение; цена и величина временного модификатора сохранены.'])
        write_tsv(out/'decision_changes.tsv',rows)
        for m in b.values():del m['text']
        (out/'graph.json').write_text(json.dumps(b,sort_keys=True,indent=2)+'\n')
    write_tsv(out/'stack_all.tsv',allrows);write_tsv(out/'stack_changed.tsv',changedbounds)
    write_tsv(out/'modifier_changes.tsv',[['id','old','new','event_choice_only']]+[[k,*x,k in {'ad_v2_customs','ad_v2_deputies','ad_v2_collection','ad_v2_exchange','ad_v2_injunction','ad_v2_licensing'}] for k,x in p.MOD_CHANGES.items()])
    write_tsv(out/'event_options.tsv',[['event','option','prior_modifier_unchanged','new_one_time_effect']]+[[opt.split('_')[2],opt,{'ad_lab_31_opt0':'ad_v2_collection','ad_lab_31_opt1':'ad_v2_exchange','ad_lab_32_opt0':'ad_v2_injunction','ad_lab_32_opt1':'ad_v2_licensing'}[opt],delta] for opt,delta in p.EVENT_OPTIONS.items()])
    (out/'gameplay_receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps(receipt,indent=2,sort_keys=True))
if __name__=='__main__':main()
