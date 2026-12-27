#!/usr/bin/env python3
"""Run pinned Foch offline against clean package copies and verbatim, tagged mission/decision fragments.
No EU4 interpreter or substitute gameplay logic is implemented here."""
from pathlib import Path
import argparse, collections, hashlib, json, os, re, shutil, subprocess, tempfile
from run import PIN, SCHEMA, sha, call
HERE=Path(__file__).resolve().parent
FIELD=re.compile(rb'#[^\n]*|"(?:\\.|[^"\\])*"|[{}]|[\w.:]+|=|[^\s]')
MISSIONS='missions/ad_v2.txt'
STALE='decisions/ad_v09_diplomacy.txt'
FRAGMENTS={'BALLOT_EFFECT':(MISSIONS,'ad_hist_ballot','effect'),
           'CONVENTION_TRIGGER':(MISSIONS,'ad_constitution','trigger'),
           'DELAWARE_ALLOW':('decisions/ad_v09_anchor_registration.txt','ad_v09_anchor_de_register','allow'),
           'STALE_EFFECT':(STALE,'ad_v09_support_clear_stale','effect')}
EXPECTED_REFUSAL={'excise_repeat_blocked':'unavailable to take','excise_underfunded':'not allowed to take',
                  'delaware_missing_core':'provinces_to_highlight','delaware_owned_and_cored':'provinces_to_highlight'}
VISIBLE={'convention_event_choices':'american_destiny.1','congress_delayed_chain':'american_destiny.2100'}
METRICS={'excise_decision','delaware_allow_lacks_core','delaware_allow_has_core','ballot_award_twice','ballot_underfunded','stale_support_cleanup_effect','convention_conditions'}
def block(raw,name,child=False):
    """Slice bytes, not an interpreter. Unique block; a child must be a direct field."""
    toks=[t for t in FIELD.finditer(raw) if not t[0].startswith(b'#')]
    spans=[]; depth=0
    for i,t in enumerate(toks):
        if t[0]==b'}':depth-=1
        if (not child or depth==1) and t[0]==name.encode() and [u[0] for u in toks[i+1:i+3]]==[b'=',b'{']:
            start=toks[i+2].start();d=0
            for k in toks[i+2:]:
                if k[0]==b'{':d+=1
                if k[0]==b'}':
                    d-=1
                    if d==0:spans.append(raw[start:k.end()]);break
            else:raise ValueError('unclosed block: '+name)
        if t[0]==b'{':depth+=1
    if len(spans)!=1:raise ValueError(f'{name}: expected 1 block, found {len(spans)}')
    return spans[0]
def make_casefile(root):
    template=(HERE/'candidate_tests.txt.in').read_bytes()
    records={}
    for key,(file,parent,field) in FRAGMENTS.items():
        raw=(root/file).read_bytes()
        part=block(block(raw,parent),field,True)
        records[key]={'file':file,'source_sha256':hashlib.sha256(raw).hexdigest(),'parent':parent,'field':field,'fragment_sha256':hashlib.sha256(part).hexdigest()}
        template=template.replace(('@@'+key+'@@').encode(),part)
    if 'Experimental' in (root/'descriptor.mod').read_text(encoding='utf-8-sig'):
        file='events/ad_21.txt';raw=(root/file).read_bytes()
        # Exact EU4 clause as shipped in the Louisiana event. Never simulate price or AI acceptance from this isolated clause.
        active=[m[0] for m in re.finditer(rb'(?<![\w])893\s*=\s*\{\s*(?:secede_province|cede_province)\s*=\s*USA\s*\}',raw)]
        if len(active)!=1:raise ValueError('missing or ambiguous Louisiana province transfer')
        fragment=active[0]
        template+=b'\ntest = {\n name = louisiana_transfer_fragment\n time = 1776.7.4 tag = USA\n effect = { 893 = { cede_province = FRA } }\n expect = { NOT = { owns = 893 } }\n effect = { '+fragment+b' }\n expect = { owns = 893 }\n}\n'
        records['LOUISIANA_TRANSFER']={'file':file,'province':893,'source_sha256':hashlib.sha256(raw).hexdigest(),'fragment_sha256':hashlib.sha256(fragment).hexdigest()}
    if b'@@' in template:raise ValueError('unresolved candidate scenario input')
    return template,records
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--json',type=Path,required=True);ap.add_argument('--foch',default=os.environ.get('FOCH_BIN') or shutil.which('foch'));ap.add_argument('--government',action='store_true');a=ap.parse_args()
    root=a.root.resolve();dest=a.json.resolve();dest.parent.mkdir(parents=True,exist_ok=True)
    rows=[]
    def add(k,s,msg):rows.append(dict(category='simulation.real_scripts',check=k,status=s,message=msg,file='',line=0))
    rec=dict(scope='offline package model; synthetic explicit initial game state. Mission fragments do not exercise mission UI, completion or dependencies. No game launched.', expected_source_pin=PIN,findings=rows)
    try:
        if not a.foch:raise FileNotFoundError('Pinned Foch executable missing; pass --foch or FOCH_BIN.')
        binary=Path(a.foch).expanduser().resolve(strict=True)
        with tempfile.TemporaryDirectory(prefix='ad-pkg-foch-') as tmp:
            p=Path(tmp);home=p/'home';home.mkdir();env={k:v for k,v in os.environ.items() if k in ('PATH','LANG','LC_ALL','SYSTEMROOT','WINDIR','PATHEXT')};env.update(HOME=str(home),USERPROFILE=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_CACHE_HOME=str(home/'cache'),XDG_DATA_HOME=str(home/'data'))
            ver=call([str(binary),'--version'],env,8);api=call([str(binary),'test','--help'],env,8)
            rec.update(binary_sha256=sha(binary),version=ver.stdout.strip())
            if ver.returncode or api.returncode or ver.stdout.splitlines()!=['foch-cli 0.0.3',f'cwt-schema {SCHEMA} (embedded)'] or '--offline' not in api.stdout:raise RuntimeError('Pinned Foch 0.0.3/schema/offline interface not available')
            model=p/'package';shutil.copytree(root,model)
            if (model/'tests').exists():raise ValueError('package contains test fixtures; independent scenario isolation requires manual review')
            (model/'tests').mkdir()
            template,rec['fragments']=make_casefile(model)
            extra=set()
            if a.government:
                from congress import congress_cases
                government,extra=congress_cases(model,block,rec['fragments'])
                template+=government
                rec['government_scope']='Direct decision and separate country fragments. Fragments omit tag/ai and timed modifiers; no claim of UI, full handler or AI support.'
            case=model/'tests'/'candidate.txt';case.write_bytes(template);rec['case_sha256']=sha(case)
            rec['source_sha256']={f.relative_to(root).as_posix():sha(f) for folder in ('events','decisions','missions','common/scripted_effects','common/scripted_triggers') for f in sorted((root/folder).glob('*.txt'))}
            evidence=dest.with_name(dest.stem+'.trace.json')
            def execute(scratch,label,expected):
                out=p/label
                proc=call([str(binary),'test',str(scratch),'--offline','--format','json','--out',str(out)],env,40)
                raw=out/'result.json'
                if not raw.is_file():raise RuntimeError(f'{label}: no Foch result.json; exit {proc.returncode}: '+proc.stderr.replace(str(p),'<TEMP>')[-400:])
                doc=json.loads(raw.read_text());doc.pop('source_root',None);doc.pop('output',None)
                if doc.get('layer')!='offline' or doc.get('not_run'):raise ValueError('wrong layer or missing Foch cases: '+label)
                results={c['node']['name']['named']:c for c in doc['results']}
                if set(results)!=expected or len(results)!=len(doc['results']):raise ValueError('case selection mismatch '+label)
                if not isinstance(doc.get('success'),bool) or proc.returncode!=int(not doc['success']):raise ValueError('Foch exit does not match results')
                return proc.returncode,doc,results
            chunks={m[1].decode():m[0] for m in re.finditer(rb'(?ms)^test = \{\n name = ([a-z_]+)\b.*?^\}',template)}
            case_names=METRICS|extra|({'louisiana_transfer_fragment'} if 'LOUISIANA_TRANSFER' in rec['fragments'] else set())
            if set(chunks)!=case_names|EXPECTED_REFUSAL.keys()|VISIBLE.keys():raise ValueError('template names inconsistent')
            case.write_bytes(b'\n'.join(v for k,v in chunks.items() if k not in VISIBLE)+b'\n')
            rc,doc,cs=execute(model,'positive',case_names|EXPECTED_REFUSAL.keys())
            evidence.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n');rec.update(foch_exit=rc,trace=evidence.name,trace_sha256=sha(evidence),check_scope=doc.get('check_scope'),foch_evidence=doc.get('evidence'))
            for name,c in sorted(cs.items()):
                outcome=c['outcome'];msg='; '.join(c.get('unsupported',[]));hits=len(c.get('passed',[]))
                if name in EXPECTED_REFUSAL:
                    target=EXPECTED_REFUSAL[name]
                    is_expected=(target in msg and (target!='event' or 'hidden' in msg))
                    add(name,'UNSUPPORTED' if outcome=='unsupported' and is_expected else 'FAIL',f'Expected targeted refusal: {target}; observed {outcome}: {msg}. Assertions before refusal: {hits}.')
                elif outcome=='pass' and hits:add(name,'SIMULATION PASS',f'Foch offline, {hits} assertions; source/fragment hashes and trace retained.')
                elif outcome=='unsupported':add(name,'UNSUPPORTED',msg)
                else:add(name,'FAIL',str(c.get('failures',[])))
            if a.government:
                # Mutate only the cash/flag fragment test in the temporary copy.
                name='bond_fragment_once'
                original=chunks[name]
                guard=b'NOT = { has_country_flag = ad_21_bond_done }'
                if original.count(guard)!=3:raise ValueError('unexpected bond flag guard count')
                changed=original.replace(guard,b'always = yes')
                case.write_bytes(changed)
                code,trace,results=execute(model,'bond_mutated',{name})
                failed={x['check'] for x in results[name]['failures']}
                caught=code==1 and results[name]['outcome']=='fail' and 'expect.6.0' in failed and all(x.startswith('expect.6.') for x in failed)
                path=dest.with_name(dest.stem+'.bond-mutation.json')
                path.write_text(json.dumps(trace,ensure_ascii=False,indent=2)+'\n')
                case.write_bytes(original)
                code,_,results=execute(model,'bond_restored',{name})
                recovered=code==0 and results[name]['outcome']=='pass'
                rec['bond_sensitivity']=dict(trace=path.name,sha256=sha(path),guard_removed_sha256=hashlib.sha256(changed).hexdigest(),
                                             original_sha256=sha(case),caught=caught,recovered=recovered)
                add('bond_fragment_guard_sensitivity','SIMULATION PASS' if caught and recovered and cs[name]['outcome']=='pass' else 'FAIL',
                    f'Fragment only. Removing the one-time guard changes treasury on a second attempt: {caught}. Restored case passes: {recovered}.')
            # Foch rejects visible-event direct firing at preflight, before writing result.json.
            # Keep those cases out of the interpretable run and retain the actual diagnostics.
            case.write_bytes(b'\n'.join(chunks[k] for k in VISIBLE)+b'\n')
            out=p/'boundaries';proc=call([str(binary),'test',str(model),'--offline','--format','json','--out',str(out)],env,40)
            bd=json.loads(proc.stdout);bx=dest.with_name(dest.stem+'.preflight.json')
            bx.write_text(json.dumps(bd,ensure_ascii=False,indent=2)+'\n')
            rec['visible_preflight']={'file':bx.name,'sha256':sha(bx),'exit':proc.returncode,'layer':'rejected before interpreter execution'}
            for name,eid in VISIBLE.items():
                reasons=[x['message'] for x in bd.get('diagnostics',[]) if x.get('code')=='unsupported_target' and x.get('message','').startswith(eid+' ') and 'hidden = yes' in x['message']]
                add(name,'UNSUPPORTED' if proc.returncode==1 and reasons else 'FAIL','; '.join(reasons) or 'Expected explicit direct-visible-event refusal did not occur.')
            # Change only the test copy of the extracted mission effect. The shipped bytes and
            # original model are not mutated. Test the second claim, rather than first claim or parsing.
            ballot=re.search(rb'(?ms)^test = \{\n name = ballot_award_twice\b.*?^\}',template)[0]
            guard=b'NOT = { has_country_flag = ad_hist_ballot_rewarded }'
            # One is the initial absence assertion, followed by one guard per invocation.
            if ballot.count(guard)!=3:raise ValueError('expected initial assertion + two genuine ballot guards')
            before,first,rest=ballot.partition(guard);mutated=before+first+rest.replace(guard,b'always = yes')
            case.write_bytes(mutated)
            mr,md,ms=execute(model,'mutated',{'ballot_award_twice'});c=ms['ballot_award_twice']
            files=dest.with_name(dest.stem+'.mutation.json');files.write_text(json.dumps(md,ensure_ascii=False,indent=2)+'\n')
            hit=mr==1 and c['outcome']=='fail' and any(str(f.get('check','')).startswith('expect.5.') for f in c['failures'])
            case.write_bytes(ballot)
            rr,rd,rs=execute(model,'restored',{'ballot_award_twice'});restored=rr==0 and rs['ballot_award_twice']['outcome']=='pass'
            rec['sensitivity']={'mutated_trace':files.name,'mutated_trace_sha256':sha(files),'unmodified_test_sha256':hashlib.sha256(ballot).hexdigest(),'mutated_test_sha256':hashlib.sha256(mutated).hexdigest(),'recovery_outcome':rs['ballot_award_twice']['outcome'],'second_claim_fails':hit}
            add('ballot_guard_sensitivity','SIMULATION PASS' if hit and restored and cs['ballot_award_twice']['outcome']=='pass' else 'FAIL','Source effect: first and second claim pass; removing exact guard makes second claim fail; restored bytes pass.' if hit and restored else 'Expected repeat-claim failure/recovery not demonstrated.')
    except (OSError,subprocess.TimeoutExpired,RuntimeError) as e:add('interpreter','BLOCKED',str(e))
    except (ValueError,KeyError,TypeError,IndexError) as e:add('adapter','FAIL',str(e))
    rec['counts']=dict(collections.Counter(x['status'] for x in rows));dest.write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n');print(json.dumps(rec['counts']));return int(any(x['status']=='FAIL' for x in rows))
if __name__=='__main__':raise SystemExit(main())
