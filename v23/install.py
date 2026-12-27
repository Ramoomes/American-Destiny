"""Run from extracted package: python install.py GAME_DIR USER_MOD_DIR."""
import argparse, re, shutil, tempfile, hashlib
from pathlib import Path

def isolate(data):
    # Preserve other series byte-for-byte. Never copy game data back to GitHub.
    clean=re.sub(rb'#[^\r\n]*|"(?:[^"\\]|\\.)*"',lambda m:b' '*len(m[0]),data)
    hits=list(re.finditer(rb'\busa_missions_main\s*=\s*\{',clean))
    if len(hits)!=1: raise ValueError('Unexpected USA series count')
    start=hits[0].start()
    if clean[:start].count(b'{')!=clean[:start].count(b'}'): raise ValueError('Nested series')
    depth=1
    for index in range(hits[0].end(),len(clean)):
        depth+=(clean[index]==123)-(clean[index]==125)
        if not depth:
            if not re.search(rb'\btag\s*=\s*USA\b',clean[start:index+1]): raise ValueError('USA potential missing')
            return data[:start]+b'# American Destiny v2.3\n'+data[index+1:]
    raise ValueError('Unclosed USA series')

def blocks(data):
    """Return (key, opening offset, closing offset, parent) for Clausewitz blocks."""
    clean=re.sub(rb'#[^\r\n]*|"(?:[^"\\]|\\.)*"',lambda m:b' '*len(m[0]),data)
    found=[]
    stack=[]
    for m in re.finditer(rb'(?:(\w+)\s*=\s*)?\{|\}',clean):
        if m[0]==b'}':
            if not stack:raise ValueError('Closing brace outside block')
            found[stack.pop()][2]=m.start()
        else:
            found.append([m[1],m.end()-1,None,stack[-1] if stack else None])
            stack.append(len(found)-1)
    if stack:raise ValueError('Unclosed block')
    return clean,found

def direct(clean,items,i):
    _,a,b,_=items[i]
    view=bytearray(clean[a+1:b])
    for _,start,end,parent in items:
        if parent==i:view[start-a-1:end-a]=b' '*(end-start+1)
    return bytes(view)

def patch(data,kind):
    clean,items=blocks(data)
    inserts=[]
    for i,(key,a,b,parent) in enumerate(items):
        if kind=='missions' and parent is None:
            if not re.search(rb'\bgeneric\s*=\s*yes\b',direct(clean,items,i)):continue
            potential=[x for k,x,y,p in items if p==i and k==b'potential']
            if len(potential)>1:raise ValueError('Repeated generic potential')
            if potential: inserts.append((potential[0]+1,b' NOT = { tag = USA } '))
            else: inserts.append((a+1,b' potential = { NOT = { tag = USA } } '))
        elif kind=='decisions' and key==b'effect' and parent is not None:
            if items[parent][3] is None or items[items[parent][3]][0]!=b'country_decisions':continue
            body=direct(clean,items,i)
            if not re.search(rb'\bchange_tag\s*=\s*USA\b',body):continue
            if re.search(rb'\bswap_non_generic_missions\s*=\s*yes',body.split(b'change_tag')[-1]):continue
            inserts.append((b,b'\n    if = { limit = { tag = USA } swap_non_generic_missions = yes }\n'))
    for at,fragment in sorted(inserts,reverse=True):
        data=data[:at]+fragment+data[at:]
    return data,len(inserts)

def adapt(stage,game):
    counts={'missions':0,'decisions':0}
    for kind in counts:
        for src in (game/kind).glob('*.txt'):
            data=src.read_bytes()
            target=stage/kind/src.name
            is_us=kind=='missions' and src.name.lower()=='usa_missions.txt'
            if is_us:
                data=isolate(data)
                target=stage/kind/'USA_Missions.txt'
            token=rb'\bgeneric\s*=\s*yes' if kind=='missions' else rb'\bchange_tag\s*=\s*USA\b'
            if not is_us and not re.search(token,data):continue
            updated,n=patch(data,kind)
            if n or is_us:
                if target.exists():raise FileExistsError(target)
                target.write_bytes(updated)
                counts[kind]+=n
    if not (stage/'missions/USA_Missions.txt').is_file():raise FileNotFoundError('missions/USA_Missions.txt')
    print('USA exclusions, formation refreshes inserted:',counts)

REFORM_STATS=[('treasury','federalist','global_tax_modifier = 0.05 stability_cost_modifier = 0.05'),('county','republican','global_tax_modifier = -0.03 improve_relation_modifier = 0.1')]

REFORM_STATS.append(('joint','joint','improve_relation_modifier = 0.05 global_tax_modifier = -0.015'))
def reforms(stage,game):
    """Opt-in. Add alternatives to the second existing republican tier only."""
    matches=[]
    for src in (game/'common/governments').glob('*.txt'):
        raw=src.read_bytes()
        if not re.search(rb'\brepublic\s*=\s*\{',raw):continue
        clean,items=blocks(raw)
        for i,(key,a,b,parent) in enumerate(items):
            if key!=b'reform_levels' or parent is None or items[parent][0]!=b'republic':continue
            tiers=[j for j,v in enumerate(items) if v[3]==i]
            if len(tiers)<2:continue
            for name,start,end,p in items:
                if p==tiers[1] and name==b'reforms' and re.fullmatch(rb'[\s\w]+',clean[start+1:end]):
                    matches.append((src,raw,end,clean[start+1:end].split()))
    if len(matches)!=1:raise ValueError('Cannot identify republican tier 2. Retry without --reforms.')
    src,raw,end,existing=matches[0]
    icon=None
    for ref in (game/'common/government_reforms').glob('*.txt'):
        content=ref.read_bytes()
        if not any(k in content for k in existing):continue
        clean,items=blocks(content)
        for i,(k,a,b,parent) in enumerate(items):
            if parent is None and k in existing:
                art=re.search(rb'\bicon\s*=\s*(\w+)',direct(clean,items,i))
                if art:
                    icon=art[1].decode('ascii')
                    break
        if icon:break
    if not icon:raise ValueError('Cannot verify tier icon. Retry without --reforms.')
    target=stage/'common/governments'/src.name
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(raw[:end]+b' ad_v2_treasury_reform ad_v2_county_reform ad_v2_joint_reform '+raw[end:])
    location=stage/'common/government_reforms/ad_v2.txt'
    location.parent.mkdir(exist_ok=True)
    definitions=''
    for k,party,stats in REFORM_STATS:
        threshold='check_variable = { which = ad_21_house value = 3 }'
        if party=='joint':
            requirement='has_country_flag = ad_federal_laws_rewarded check_variable = { which = ad_21_house value = 2 } NOT = { '+threshold+' }'
        else:
            side=threshold if party=='federalist' else 'NOT = { check_variable = { which = ad_21_house value = 2 } }'
            requirement='has_country_flag = ad_ext_federalist_debate_rewarded '+side
        definitions+=f'''ad_v2_{k}_reform = {{
    icon = {icon}
    potential = {{ tag = USA }}
    trigger = {{ {requirement} }}
    modifiers = {{ {stats} }}
}}
'''
    location.write_text(definitions,encoding='ascii')

def stock_icons(stage,game):
    """Bind only symbols declared in the installed interface. Never bundle stock art."""
    available=set()
    for p in (game/'interface').glob('*.gfx'):
        raw=p.read_bytes()
        if b'mission_' not in raw:continue
        available.update(x.decode('ascii') for x in re.findall(rb'\bname\s*=\s*"?(?:GFX_)?(mission_\w+)',re.sub(rb'#[^\r\n]*',b'',raw)))
    candidates={
        0:'colon build develop discover explor',
        1:'explor colon frontier conquistador discover',
        2:'trade manufactor build wealth econom',
        3:'reform govern parliament stability administr',
        4:'universit develop innovat cultur humanist',
        5:'navy fleet diplomat alliance trade'}
    path=stage/'missions/ad_v2.txt'
    text=path.read_text(encoding='utf-8')
    total=0
    for i,terms in candidates.items():
        marker='ad_v2_series_'+str(i)+' = {'
        before,sep,after=text.partition(marker)
        if not sep:continue
        section,nextmarker,tail=after.partition('\nad_v2_series_')
        def select(match):
            nonlocal total
            name=match[1]
            custom=''
            for tokens,words in [('military|defence|guard|mobilization|valley','army regiment'),('naval|fleet|convoy|cruise|harbour','navy fleet ship'),('trade|markets|exchange|commerce','trade merchant'),('college|education|research|smithsonian','universit innovat develop'),('allied|partnership|recognition','alliance diplomat')]:
                if re.search(tokens,name):custom=words+' '
            for term in (custom+terms).split():
                matches=sorted((s for s in available if term in s),key=lambda s:(len(s),s))
                if matches:
                    total+=1
                    return match[0].replace('mission_assemble_an_army',matches[0])
            if available and 'mission_assemble_an_army' not in available:
                total+=1
                return match[0].replace('mission_assemble_an_army',sorted(available)[0])
            return match[0]
        section=re.sub(r'^    (ad_\w+) = \{\s*position = \d+\s*required_missions = \{[^}]*\}\s*icon = mission_assemble_an_army\b',select,section,flags=re.M)
        text=before+sep+section+nextmarker+tail
    if total:path.write_bytes(text.encode('utf-8'))
    print('Theme-based local mission icon references:',total)

def verify_payload(root):
    """Verify all shipped bytes before any writes to the user mod directory."""
    manifest=root/'SHA256SUMS.txt'
    if not manifest.is_file() or manifest.is_symlink():
        raise ValueError('Missing package SHA256SUMS.txt')
    entries={}
    for line in manifest.read_text(encoding='ascii').splitlines():
        m=re.fullmatch(r'([0-9a-f]{64})  ([A-Za-z0-9_./-]+)',line)
        if not m:
            raise ValueError('Invalid checksum entry')
        digest,name=m.groups()
        rel=Path(name)
        if rel.is_absolute() or '..' in rel.parts or name in entries or name=='SHA256SUMS.txt':
            raise ValueError('Unsafe or duplicate checksum entry')
        p=root/rel
        if not p.is_file() or any(q.is_symlink() for q in [p,*p.parents] if q.is_relative_to(root)) or not p.resolve().is_relative_to(root):
            raise ValueError('Missing or unsafe payload: '+name)
        if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
            raise ValueError('Payload SHA-256 mismatch: '+name)
        entries[name]=digest
    mod=root/'american_destiny_v23'
    if mod.is_symlink() or any(p.is_symlink() for p in mod.rglob('*')):
        raise ValueError('Symlinks are not permitted in package mod tree')
    actual={p.relative_to(root).as_posix() for p in mod.rglob('*') if p.is_file()}
    expected={p for p in entries if p.startswith('american_destiny_v23/')}
    if actual!=expected or not {'american_destiny_v23/descriptor.mod','american_destiny_v23.mod','install.py','README.md'} <= entries.keys():
        raise ValueError('Package inventory mismatch')
    return entries

def install(root,game,mods,overlay=False,with_reforms=False,no_art=False):
    mods=mods.resolve()
    if mods.is_relative_to(game.resolve()) or mods.name.lower()!='mod': raise ValueError('Select user mod folder outside game')
    root=root.resolve()
    game=game.resolve()
    verify_payload(root)
    src=root/'american_destiny_v23'
    if (src/'common/country_tags/ad_21.txt').exists():
        if any(re.search(rb'(?m)^\s*ADS\s*=',f.read_bytes()) for f in (game/'common/country_tags').glob('*.txt')):
            raise ValueError('ADS already registered')
        if not (src/'gfx/flags/ADS.tga').exists():raise ValueError('Lab only: add the approved ADS.tga before testing secession')
    if with_reforms and 'Experimental' not in (src/'descriptor.mod').read_text(encoding='ascii'):
        raise ValueError('Reforms are an Experimental-only opt-in')
    if with_reforms and 'american_destiny.2100' not in (src/'events/ad_21.txt').read_text():
        raise ValueError('Reforms require Congress')
    out=mods/src.name
    descriptor=mods/(src.name+'.mod')
    if out.exists() or descriptor.exists(): raise FileExistsError('Move previous v2.3 pair out first')
    mods.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=mods) as tmp:
        stage=Path(tmp)/src.name
        shutil.copytree(src,stage)
        if not overlay: adapt(stage,game)
        if no_art:
            for path in [stage/'missions/ad_v2.txt',*list((stage/'events').glob('*.txt'))]:
                script=re.sub(r'icon\s*=\s*(?:GFX_)?ad_\w+', 'icon = mission_assemble_an_army',path.read_text(encoding='utf8'))
                path.write_text(re.sub(r'(?m)^[ \t]*picture\s*=\s*(?:GFX_)?ad_\w+[ \t]*\r?\n','',script),encoding='utf8')
            for f in (stage/'interface').glob('ad_*.gfx'):
                f.unlink()
            if (stage/'gfx').exists():shutil.rmtree(stage/'gfx')
        stock_icons(stage,game)
        if with_reforms: reforms(stage,game)
        launcher=Path(tmp)/descriptor.name
        shutil.copyfile(root/descriptor.name,launcher)
        stage.rename(out)
        try: launcher.rename(descriptor)
        except OSError:
            out.rename(stage)
            raise
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('mods',type=Path)
    parser.add_argument('--overlay',action='store_true',help='Diagnostic only: allow vanilla USA overlap')
    parser.add_argument("--reforms",action="store_true",help="Experimental republican tier 2 integration")
    parser.add_argument("--no-art",action="store_true")
    args=parser.parse_args()
    install(Path(__file__).resolve().parent,args.game,args.mods,args.overlay,args.reforms,args.no_art)
