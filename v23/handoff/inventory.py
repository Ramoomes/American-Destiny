#!/usr/bin/env python3
"""Read-only release inventory from actual ZIP bytes; no game execution or downloads.
Run from repository root: python v23/handoff/inventory.py --repo . --out v23/handoff/data
"""
from __future__ import annotations
import argparse, csv, gzip, hashlib, io, json, re, sys, zipfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

PROFILES = ('EN_Safe', 'RU_GEKS_Safe', 'EN_Experimental', 'RU_GEKS_Experimental')
FROZEN = dict(zip(PROFILES, (
 'c9320f64d91e668e0e7b97e9990d5d9f50e4f4dbe78f0ba00c5d54ace38c7c03',
 'cb5a839ca292d441bf1dfe267cb18baf261823d14c797ea03507344a9311f9cd',
 'd77a9c07c9bf6e0943496d411720a6ffbf15a2be4f7484415f20ee8024677401',
 'a7924b7556ed3c1a90af6de83e6587dd89558a4bfb9c9c46628a7eef0507feaf')))
HASH=lambda b: hashlib.sha256(b).hexdigest()

def source_zip(path,ver):
    mod='american_destiny_v'+ver.replace('.','')
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:raise ValueError(f'CRC: {path.name}')
        result={}
        for n in z.namelist():
            p=PurePosixPath(n)
            if n.endswith('/'):continue
            if p.is_absolute() or any(s=='..' for s in p.parts) or p.parts[0]!=path.stem or len(p.parts)<2:
                raise ValueError(f'unexpected ZIP path: {n}')
            rel=p.parts[1:]
            if rel[0]==mod:k='mod/'+'/'.join(rel[1:])
            elif rel==(mod+'.mod',):k='package/launcher.mod'
            else:k='package/'+'/'.join(rel)
            if k in result:raise ValueError('duplicate: '+k)
            result[k]=z.read(n)
    return result

def sig(n,drop=frozenset()):
    """Ordered Clausewitz token fingerprint, independent of whitespace/comments or source line."""
    if not n.group:return (n.key,n.op,n.value)
    return (n.key,n.op,tuple(sig(c,drop) for c in n.children() if c.key not in drop or (c.key=='custom_tooltip' and c.group)))

def short(n):
    if not n.group:return str(n.value) if n.key is None else f'{n.key} {n.op} {n.value}'
    return (f'{n.key} {n.op} ' if n.key else '')+'{ '+' '.join(short(x) for x in n.children())+' }'

def walk(n,anc=()):
    for x in n.children():
        yield x,anc
        if x.group:yield from walk(x,anc+(x.key or '<list>',))

def declarations(files,parse):
    defs={}
    def add(kind,k,p,n,extra=''):
        if not k or (kind,k) in defs:raise ValueError(f'bad {kind} ID {k}: {p}:{n.line}')
        defs[kind,k]=(p,n,extra)
    for path,b in sorted(files.items()):
        if not path.startswith('mod/') or not path.endswith('.txt'):continue
        p=path[4:]
        doc=parse(b.decode('utf-8-sig'))
        if p.startswith('missions/'):
            for series in doc.children():
                if not series.group:continue
                # Series' eligibility is indexed separately without pretending series is a mission.
                for n in series.children():
                    if n.group and n.first('required_missions'):
                        add('mission',n.key,p,n,f'{series.key}|slot={series.scalar("slot")}')
        elif p.startswith('decisions/'):
            for family in doc.children():
                for n in family.children():
                    if n.group:add('decision',n.key,p,n)
        elif p.startswith('events/'):
            for n in doc.children():
                if n.group and n.key in ('country_event','province_event'):add('event',n.scalar('id'),p,n,n.key)
        elif p.startswith('common/'):
            kind={'event_modifiers':'modifier','scripted_effects':'scripted_effect','scripted_triggers':'scripted_trigger','government_reforms':'reform','government_mechanics':'government_mechanic','disasters':'disaster','ideas':'ideas','estates':'estate'}.get(p.split('/')[1])
            if kind:
                for n in doc.children():
                    if n.group:add(kind,n.key,p,n)
    return defs

FLAG=re.compile(r'^(has|had|set|clr|clear)_(country|province|global|ruler|heir|consort)_flag$')
VAR=re.compile(r'^(set|change|check|subtract|multiply|divide|is_equal|export)_variable$')
ECON={'cede_province','secede_province','change_trade_goods','country_event','province_event','swap_non_generic_missions','create_colony','change_government','change_reform_progress','unlock_merc_company','establish_frontier','release','define_ruler'}
GUARD={'limit','potential','allow','trigger','ai_chance','ai_will_do','modifier','mean_time_to_happen'}
def use(n):
    m=FLAG.fullmatch(n.key or '')
    if m:
        sym=n.scalar('flag') if n.group else n.value
        if not sym:raise ValueError('flag syntax '+short(n))
        return (m[2]+'_flag',sym,'read' if m[1] in ('has','had') else 'clear' if m[1] in ('clear','clr') else 'set')
    m=VAR.fullmatch(n.key or '')
    if m:
        sym=n.scalar('which') if n.group else n.value
        if not sym:raise ValueError('variable syntax '+short(n))
        return ('variable',sym,'read' if m[1] in ('check','is_equal') else m[1])
    return None

def summaries(defs):
    states=[]; refs=[]; benefits=[]; effects=[]; mods=[]; stat=Counter()
    for (kind,key),(p,n,series) in sorted(defs.items()):
        if kind=='modifier':
            mods.extend((key,p,q.line,q.key,short(q)) for q in n.children())
        if kind=='mission':
            for q in n.first('required_missions').children():refs.append((kind,key,p,q.line,'prerequisite','mission',q.value))
        for q,anc in walk(n):
            path='/'.join(anc)
            u=use(q)
            if u:
                states.append((*u,kind,key,p,q.line,q.key,path,short(q)))
            if q.key in ('country_event','province_event'):
                dest=q.scalar('id') if q.group else q.value
                if dest:refs.append((kind,key,p,q.line,q.key,'event',dest))
            if (q.key in ('has_country_modifier','has_province_modifier','add_country_modifier','add_province_modifier','remove_country_modifier','remove_province_modifier')):
                dest=q.scalar('name') if q.group else q.value
                if dest:refs.append((kind,key,p,q.line,q.key,'modifier',dest))
            for subtype in ('scripted_trigger','scripted_effect'):
                if (subtype,q.key) in defs:refs.append((kind,key,p,q.line,'call',subtype,q.key))
        branches=[(x.key,x) for x in n.children() if x.key in ('effect','immediate','option','after')]
        if kind=='scripted_effect':branches=[('scripted_effect',n)]
        for i,(bk,br) in enumerate(branches):
            label=br.scalar('name') if bk=='option' else ''
            effects.append((kind,key,bk,i,label or '',p,br.line,short(br)))
            for q,anc in walk(br):
                if set(anc)&GUARD:continue
                if (q.key or '').startswith(('add_','remove_','grant_','gain_','unlock_','create_','reduce_')) or q.key in ECON:
                    benefits.append((kind,key,bk,i,label or '',p,q.line,'/'.join(anc),q.key,short(q)))
                    stat[q.key]+=1
    return states,refs,benefits,effects,mods,stat

def table(out,name,head,rows):
    s=io.StringIO(newline='')
    w=csv.writer(s,delimiter='\t',lineterminator='\n')
    w.writerow(head.split());w.writerows(rows)
    data=s.getvalue().encode()
    if name.endswith('.gz'):
        b=io.BytesIO()
        with gzip.GzipFile(filename='',fileobj=b,mode='wb',compresslevel=9,mtime=0) as g:g.write(data)
        data=b.getvalue()
    (out/name).write_bytes(data)

def key_class(pair,old,new):
    if old is None:return 'added'
    if new is None:return 'removed'
    if old[2]==new[2] and sig(old[1])==sig(new[1]):return 'identical'
    if old[2]!=new[2] and sig(old[1],{'position','required_missions','icon','picture'})==sig(new[1],{'position','required_missions','icon','picture'}):return 'layout_or_prerequisites'
    for excl,label in [({'picture','icon'},'art_only'),({'picture','icon','custom_tooltip'},'presentation_only'),({'position','required_missions','picture','icon','custom_tooltip'},'layout_or_prerequisites')]:
        if old[2]==new[2] and sig(old[1],excl)==sig(new[1],excl):return label
    return 'script_change'

def gate_map(defs):
    gates={}
    for (kind,owner),(path,n,_) in defs.items():
        pos=Counter()
        for x in n.children():
            if x.key not in {'required_missions','potential','allow','trigger','is_triggered_only','fire_only_once','mean_time_to_happen','ai_will_do','potential_on_load','visible','provinces_to_highlight'}:continue
            key=(kind,owner,x.key,pos[x.key]);pos[x.key]+=1
            gates[key]=(path,x.line,short(x))
    return gates

def verify_state_coverage(files,parse,declared):
    # Compare to a second scan of *every* packed game TXT node, even outside the
    # recognized owner kinds. A new on_action / series-level use cannot silently vanish.
    actual=Counter()
    for p,b in files.items():
        if not p.startswith('mod/') or not p.endswith('.txt'):continue
        for n,anc in walk(parse(b.decode('utf-8-sig'))):
            if use(n):actual[p[4:],n.line,n.key,short(n)]+=1
    attributed=Counter((r[5],r[6],r[7],r[9]) for r in declared)
    if actual!=attributed:raise ValueError('Unattributed/duplicate game state site: '+str(list((actual-attributed or attributed-actual).items())[:3]))

def contract_rows(ed,old,new,a,b,oldstate,state,refs):
    rows=[]
    def fact(name,value,why):rows.append((ed,name,str(value),why))
    for sym in ('ad_21_house','ad_21_rift'):
        identity=lambda x:Counter((r[2],r[3],r[4],r[5],r[7],r[8],r[9]) for r in x if r[1]==sym)
        f0,f1=identity(oldstate),identity(state)
        fact(sym+' uses: v2.2 → v2.3',f'{sum(f0.values())} → {sum(f1.values())}; {sum((f1-f0).values())} added / {sum((f0-f1).values())} removed','Compares operation, value, declarer and enclosing structural keys, not just total count.')
    for i,j in [(2100,2101),(2101,2102),(2102,2100)]:
        name='american_destiny.'+str(i)
        node=b['event',name][1]
        matches=[q.scalar('days','0') for q,anc in walk(node) if q.key=='country_event' and q.group and q.scalar('id')=='american_destiny.'+str(j)]
        fact(f'Congress .{i} → .{j} (delay days)',','.join(matches) or 'NONE','Static edge(s), not a timer observed in EU4.')
    pairs=[('decision','ad_21_petition_'),('decision','ad_v09_register_'),('decision','ad_v2_invest_'),('decision','ad_21_caucus_'),('scripted_trigger','ad_21_member_')]
    for kind,prefix in pairs:
        ids=sorted(n for k,n in b if k==kind and n.startswith(prefix))
        if ids:fact(f'{kind} {prefix}*',len(ids),'Count of distinct literal declarations.')
    prohibited=('common/government_mechanics/','common/governments/','common/government_reforms/','common/parliament','common/factions/','common/estates/','common/ideas/','common/disasters/','common/country_tags/')
    for prefix in prohibited:
        count=lambda d:sum(1 for p in d if p.startswith('mod/'+prefix))
        fact('packed '+prefix,str(count(old))+' → '+str(count(new)),'Archive inventory, not installer-generated local vanilla patches.')
    count=lambda d:sum(1 for p in d if p.startswith('mod/') and p.endswith('.gui'))
    fact('.gui files',str(count(old))+' → '+str(count(new)),'Sprite .gfx files are not panels.')
    return rows

def run(repo,basedir,newdir,out,pins):
    sys.path.insert(0,str(repo/'tests/autonomous/script'))
    from static import parse
    out.mkdir(parents=True,exist_ok=True)
    if not pins.is_file():raise ValueError('Candidate SHA list missing: '+str(pins))
    vals={Path(k).name:h for h,k in (line.strip().split(maxsplit=1) for line in pins.read_text().splitlines() if line.strip())}
    diffs=[];archives=[];ids=[];states=[];refs=[];benefits=[];effects=[];mods=[];counts={};flags=[];deltablocks=[];display=[];statechanges=[];seriesrows=[];contracts=[];gatedelta=[]
    baseline={}
    for prof in PROFILES:
        bn='American_Destiny_2.2_'+prof+'.zip'; nn=bn.replace('_2.2_','_2.3_')
        bsha=HASH((basedir/bn).read_bytes());nsha=HASH((newdir/nn).read_bytes())
        if bsha!=FROZEN[prof] or vals.get(nn)!=nsha: raise ValueError(f'Archive identity mismatch for {prof}')
        old=source_zip(basedir/bn,'2.2');new=source_zip(newdir/nn,'2.3')
        archives.append((prof,bn,bsha,nn,nsha,len(old),len(new)))
        for k in sorted(set(old)|set(new)):
            a0,a1=old.get(k),new.get(k)
            if a0!=a1:
                diffs.append((prof,'added' if a0 is None else 'removed' if a1 is None else 'changed',k,HASH(a0) if a0 is not None else '',HASH(a1) if a1 is not None else ''))
        for k,raw in new.items():
            if not k.startswith('mod/localisation/') or not k.endswith('.yml'):continue
            # GEKS tokens survive encoding; use literal LF, never Unicode splitlines.
            for ln,line in enumerate(raw.decode('utf-8-sig').split('\n'),1):
                for marker in re.findall(r'\[([^\]\n]*\.ad_[A-Za-z0-9_]+)\]',line):
                    display.append((prof,k[4:],ln,line.split(':',1)[0].strip(),marker))
        ed=prof.rsplit('_',1)[-1]
        payload=lambda f:{k:v for k,v in f.items() if k.startswith('mod/') and not k.startswith('mod/localisation/') and k!='mod/descriptor.mod'}
        if not prof.startswith('EN_'):
            if (payload(old),payload(new))!=baseline[ed]:raise ValueError('EN/RU non-localisation parity: '+ed)
            continue
        baseline[ed]=(payload(old),payload(new))
        for path,raw in new.items():
            if not path.startswith('mod/missions/') or not path.endswith('.txt'):continue
            for series in parse(raw.decode('utf-8-sig')).children():
                if not series.group:continue
                for field in ('slot','generic','potential_on_load','potential'):
                    for x in series.children(field):seriesrows.append((ed,series.key,path[4:],x.line,field,short(x)))
        a=declarations(old,parse);b=declarations(new,parse)
        changes=Counter()
        for key in sorted(set(a)|set(b)):
            o=a.get(key);v=b.get(key);cl=key_class(key,o,v);changes[cl]+=1
            ids.append((ed,*key,cl,o[0] if o else '',o[1].line if o else '',v[0] if v else '',v[1].line if v else '',v[2] if v else ''))
        st,rf,bnft,eff,md,stats=summaries(b)
        sa0,_,_,eff0,_,_=summaries(a)
        verify_state_coverage(old,parse,sa0);verify_state_coverage(new,parse,st)
        gates0,gates1=gate_map(a),gate_map(b)
        for key in sorted(set(gates0)|set(gates1)):
            v0=gates0.get(key,('','',''));v1=gates1.get(key,('','',''))
            if v0[2]!=v1[2]:gatedelta.append((ed,*key,*v0,*v1))
        # Identify effect blocks by owning ID, branch type and localized option ID;
        # positional ordinal is a fallback for the small number of anonymous branches.
        def effectmap(rows):
            result={}
            for k,owner,branch,num,label,pa,line,expression in rows:
                token=(k,owner,branch,label or str(num))
                if token in result:raise ValueError('duplicate effect block token: '+str(token))
                result[token]=(pa,line,expression)
            return result
        e0,e1=effectmap(eff0),effectmap(eff)
        for token in sorted(set(e0)|set(e1)):
            v0=e0.get(token,('','',''));v1=e1.get(token,('','',''))
            if v0[2]!=v1[2]:deltablocks.append((ed,*token,*v0,*v1))
        # Detect changes of consumers/writers even when aggregate per-symbol counts are unchanged.
        sm=lambda rows:Counter(tuple(r[:6])+tuple(r[7:]) for r in rows)
        us0,us1=sm(sa0),sm(st)
        for key in sorted(set(us0)|set(us1)):
            if us0[key]!=us1[key]:
                statechanges.append((ed,*key,us0[key],us1[key]))
        contract=contract_rows(ed,old,new,a,b,sa0,st,rf)
        contracts.extend(contract)
        sw=defaultdict(Counter);sw0=defaultdict(Counter)
        for row in st:sw[row[:2]][row[2]]+=1
        for row in sa0:sw0[row[:2]][row[2]]+=1
        for k in sorted(sw.keys()|sw0.keys()):
            flags.append((ed,*k,json.dumps(sw0[k],sort_keys=True),json.dumps(sw[k],sort_keys=True),'unchanged_count' if sw[k]==sw0[k] else 'counts_changed'))
        for x,target in [(st,states),(rf,refs),(bnft,benefits),(eff,effects),(md,mods)]:
            target.extend((ed,*r) for r in x)
        counts[ed]={'prior':dict(Counter(k[0] for k in a)),'current':dict(Counter(k[0] for k in b)),'definition_changes':dict(changes),'state_symbols':len(sw),'state_sites':len(st),'reference_sites':len(rf),'effect_blocks':len(eff),'selected_effect_sites':len(bnft),'mechanic_op_counts':dict(sorted(stats.items()))}
    table(out,'state-changes.tsv','edition type symbol role kind owner path operation ancestry expression old_sites new_sites',statechanges)
    table(out,'series.tsv','edition series path line field expression',seriesrows)
    table(out,'gate-delta.tsv.gz','edition kind id field ordinal old_path old_line old_expression new_path new_line new_expression',gatedelta)
    table(out,'contracts.tsv','edition finding actual interpretation',contracts)
    table(out,'archives.tsv','profile old_zip old_sha256 new_zip new_sha256 old_members new_members',archives)
    table(out,'file-delta.tsv','profile status normalized_member old_sha256 new_sha256',diffs)
    table(out,'definitions.tsv','edition kind id delta old_path old_line current_path current_line series_or_scope',ids)
    table(out,'state.tsv','edition type symbol former_uses current_uses count_change',flags)
    table(out,'state-uses.tsv.gz','edition type symbol role kind owner path line operation ancestry expression',states)
    table(out,'references.tsv.gz','edition from_kind from_id path line operation to_kind to_id',refs)
    table(out,'reward-sites.tsv.gz','edition kind id branch number option path line in_branch operation expression',benefits)
    table(out,'effect-blocks.tsv.gz','edition kind id branch number option path line full_expression',effects)
    table(out,'display-state.tsv','profile path line localisation_key display_token',display)
    table(out,'effect-delta.tsv.gz','edition kind id branch key old_path old_line old_expression new_path new_line new_expression',deltablocks)
    table(out,'modifier-bodies.tsv','edition modifier path line stat expression',mods)
    (out/'counts.json').write_text(json.dumps(counts,sort_keys=True,indent=2)+'\n')
    from snapshot import write
    write(out)
    return counts

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,default=Path('.'))
    p.add_argument('--old-dist',type=Path);p.add_argument('--new-dist',type=Path);p.add_argument('--pins',type=Path)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args();root=args.repo.resolve()
    c=run(root,args.old_dist or root/'dist',args.new_dist or root/'dist',args.out,args.pins or root/'v23/SHA256SUMS')
    for ed,v in c.items():print(ed,'definitions',v['current'],'state symbols',v['state_symbols'],'effect blocks',v['effect_blocks'])
