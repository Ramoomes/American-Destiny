"""Nonexecuting v2.3 and v2.4 package/descriptor checks, separate from immutable v2.2 evidence."""
import hashlib,re
from pathlib import Path
def verify_layout(target,mod,package,edition,version='2.3'):
    MOD='american_destiny_v'+version.replace('.','')
    rows=[]
    def add(key,ok,msg):
        rows.append(dict(category="archive",status="STATIC PASS" if ok else "FAIL",check="candidate."+key,file=package.name,line=0,message=msg))
    root=target/package.stem
    add("package_root",mod==root/MOD and set(x.name for x in target.iterdir())=={package.stem},
        f"ZIP has one versioned outer directory and an independent v{version} mod root.")
    ds=[root/(MOD+".mod"),mod/"descriptor.mod"]
    fields=[]
    for p in ds:
        vals={}
        if p.is_file():
            for ln in p.read_text(encoding="utf-8-sig").splitlines():
                m=re.fullmatch(r'\s*(name|version|path|supported_version)\s*=\s*"([^"\n]+)"\s*',ln)
                if m:
                    if m[1] in vals: vals[m[1]]=None
                    else:vals[m[1]]=m[2]
        fields.append(vals)
    launcher,inner=fields
    matched=all(launcher.get(k)==inner.get(k) and inner.get(k) for k in ('name','version','supported_version'))
    expected_name=f"American Destiny {version} "+edition.rsplit('_',1)[1]+" "+("EN" if edition.startswith("EN_") else "RU")
    good=matched and inner["name"]==expected_name and re.match(re.escape(version)+r"(?:$|[-.])",inner["version"]) and inner["supported_version"]=="1.37.5" and launcher.get('path')=='mod/'+MOD and 'path' not in inner
    add("descriptor_pair",bool(good),f"Descriptor pair must agree on v{version} and EU4 1.37.5 and select {MOD}.")
    files={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    need={MOD+".mod",MOD+"/descriptor.mod",MOD+"/missions/ad_v2.txt",MOD+"/localisation/ad_v2_l_english.yml","install.py","README.md","SHA256SUMS.txt"}
    if version=='2.4':
        need.update(MOD+'/'+folder+'/ad_24.txt' for folder in ('events','common/scripted_triggers','common/scripted_effects'))
        hub=mod/'events/ad_24.txt'
        from script.static import parse
        events=parse(hub.read_text(encoding='utf-8-sig')).children("country_event") if hub.is_file() else []
        add("congress_entry",sum(e.scalar("id")=="american_destiny.4000" for e in events)==1,
            "One active Congress entry american_destiny.4000 required in events/ad_24.txt.")
    add("required_members",not need-files,"Missing exact required members: "+str(sorted(need-files)))
    manifest=root/'SHA256SUMS.txt'
    if manifest.is_file():
        entries={};bad=[]
        for n,line in enumerate(manifest.read_text(encoding='utf-8-sig').splitlines(),1):
            if not line or line.startswith('#'):continue
            m=re.fullmatch(r'([0-9a-f]{64})\s+\*?(.+)',line)
            if not m or m[2] in entries: bad.append(n);continue
            entries[m[2]]=m[1]
        missing=(files-{'SHA256SUMS.txt'})-set(entries);extra=set(entries)-(files-{'SHA256SUMS.txt'})
        wrong=[f for f in sorted(set(entries)&files) if hashlib.sha256((root/f).read_bytes()).hexdigest()!=entries[f]]
        add('member_hashes',not (bad or missing or extra or wrong),f'{len(entries)} manifest entries, malformed rows={bad[:4]}, missing={sorted(missing)[:4]}, extra={sorted(extra)[:4]}, wrong digests={wrong[:4]}.')
    for rel,key,value in (('common/event_modifiers/ad_21.txt','ad_21_works_steel','-0.025'),('common/event_modifiers/ad_v2.txt','ad_v2_yards','-0.05')):
        p=mod/rel;s=p.read_text(encoding='utf-8-sig') if p.is_file() else ''
        s=re.sub(r'#[^\n]*|"(?:\\.|[^"\\])*"',' ',s)
        matches=list(re.finditer(r'(?m)^\s*'+key+r'\s*=\s*\{\s*global_ship_cost\s*=\s*'+re.escape(value)+r'\s*\}',s))
        rows.append(dict(category='modifiers',status='STATIC PASS' if len(matches)==1 else 'FAIL',check='invalid.ship_cost',file=rel,line=s.count('\n',0,matches[0].start())+1 if matches else 0,message=f'{key} must retain its {value} effect under the corrected global_ship_cost modifier.'))
    # Compare the exact province-transfer contract to the two profile-specific baselines.
    # Reject unknown historical typo anywhere, not only in the two files we expect to contain transfers.
    counts={};illegal=[]
    for field in ('events','decisions','missions','common'):
        for f in sorted((mod/field).rglob('*.txt')):
            raw=re.sub(rb'\#[^\n]*|"(?:\\.|[^"\\])*"',b' ',f.read_bytes())
            rel=f.relative_to(mod).as_posix()
            old=re.findall(rb'\bsecede_province\s*=',raw)
            transfers=re.findall(rb'\bcede_province\s*=',raw)
            approved=re.findall(rb'\b([0-9]+)\s*=\s*\{\s*cede_province\s*=\s*USA\s*\}',raw)
            if old or len(transfers)!=len(approved):illegal.append(rel)
            if transfers:counts[rel]=len(transfers)
    wanted={'events/ad_21.txt':14,'events/ad_v2_external.txt':4} if edition.endswith('_Experimental') else {}
    add('territorial_transfer_profile',not illegal and counts==wanted,f'Expected exact province-scope transfers to USA: {wanted}; found {counts}; malformed/historical={illegal}.')
    return rows
