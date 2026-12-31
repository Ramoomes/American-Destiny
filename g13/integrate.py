"""Integrated Preview 1: portable base packages plus opt-in private native overlays."""
import argparse,hashlib,importlib.util,json,re,shutil,sys,tempfile,zipfile
from pathlib import Path
from io import BytesIO
from context import *
import dev2,reconstruction,lifecycle
from g12 import stage12 as old_stage
import native,domestic,union,conflict

if not __debug__:raise RuntimeError('Запускайте Python без -O: проверки обязательны')
MOD='american_destiny_g13';VERSION='2.4-integrated-preview1';SOURCE='32e63c5f5b9a828e23983a063cc509398d8e4429'
HERE=Path(__file__).resolve().parent
PINS={p.split()[1]:p.split()[0] for p in (ROOT/'v24/SHA256SUMS').read_text().splitlines()}
EXPECTED={'dist/American_Destiny_2.4_EN_Experimental.zip':'b9001cd636565bf9d75df0f271b9c72c1119b26e817c73690739f195cda65abf','dist/American_Destiny_2.4_EN_Safe.zip':'6a432128dbe4525b1381136417adee1af9886449dccdee2b3c0682327a22d463','dist/American_Destiny_2.4_RU_GEKS_Experimental.zip':'a106d0d38e12fd25a1d125ded902a5c69b561a5f7f2a313fd23e1cc5460d59fd','dist/American_Destiny_2.4_RU_GEKS_Safe.zip':'e549d67b40aac3ee5444f94ec345788af2781db41110ce6fe39ac2902bab7d52'}
PROFILES={Path(x).stem.replace('2.4_','2.4_IP1_'):x for x in PINS}
if PINS!=EXPECTED:raise ValueError('v2.4 dev1 SHA manifest drift')

def lang(profile):return 'RU' if '_RU_' in profile else 'EN'
def components(profile,requested,book=None):
    requested=list(requested);known={'war','law','estate','ideas'}
    if len(requested)!=len(set(requested)) or not set(requested)<=known:raise ValueError('неизвестные или повторные компоненты')
    if requested and not profile.endswith('_Experimental'):raise ValueError('Safe: экспериментальные компоненты запрещены')
    if ('ideas' in requested)!=bool(book):raise ValueError('ideas требует явно выбранную книгу; без ideas книга не применяется')
    return [x for x in ('law','estate','war','ideas') if x in requested]

def readzip(path,expected):
    raw=path.read_bytes()
    if sha(raw)!=expected:raise ValueError('SHA-256 не совпал: '+path.name)
    with zipfile.ZipFile(BytesIO(raw)) as z:
        names=z.namelist();fold={n.casefold() for n in names}
        if any(i.file_size>64*1024**2 or i.flag_bits&1 for i in z.infolist()) or sum(i.file_size for i in z.infolist())>256*1024**2:raise ValueError('небезопасный размер или шифрование ZIP')
        if z.testzip() or len(fold)!=len(names) or any(not safe_name(n) or n.endswith('/') or ((z.getinfo(n).external_attr>>16)&0o170000)==0o120000 for n in names):raise ValueError('повреждённый или небезопасный ZIP')
        prefix=path.stem+'/'
        if not all(n.startswith(prefix) for n in names):raise ValueError('неожиданная структура ZIP')
        return {n[len(prefix):]:z.read(n) for n in names}

def installer_source():
    # Reuse the verified G09 adapter, but isolate the new installed pair and remove obsolete reform opt-in.
    raw=(ROOT/'v24/install.py').read_text();raw=raw.replace('american_destiny_v24',MOD)
    raw=raw.replace("if with_reforms and 'Experimental' not in (src/'descriptor.mod').read_text(encoding='ascii'):","if with_reforms:").replace("Reforms are an Experimental-only opt-in","G13: use the separate integrated local adapter for law; legacy reforms are disabled")
    # Direct package entry point shares the version check; local G13 helper performs its own before calling install().
    marker="if __name__=='__main__':"
    preflight="""def g13_preflight(game, confirmed=None):
    import json
    game=game.resolve(strict=True)
    found=set()
    for p in (game/'launcher-settings.json',game/'version.txt',game/'game_version.txt'):
        if not p.is_file():continue
        if p.stat().st_size>1024*1024:raise ValueError('unexpected version metadata size')
        try:
            data=json.loads(p.read_text(encoding='utf-8-sig')) if p.suffix=='.json' else p.read_text(encoding='utf-8-sig')
            for value in ([data.get(k,'') for k in ('version','rawVersion','gameVersion')] if isinstance(data,dict) else [data]):
                m=re.search(r'(?<![0-9])([0-9]+[.][0-9]+[.][0-9]+)(?:[.][0-9]+)?(?![0-9])',str(value))
                if m:found.add(m[1])
        except (UnicodeError,json.JSONDecodeError):continue
    if found and found!={'1.37.5'}:raise ValueError('EU4 version mismatch; require 1.37.5')
    if not found and confirmed!='1.37.5':raise ValueError('Verify EU4 1.37.5 in game and pass --confirmed-version 1.37.5')
    if not any((game/n).is_file() for n in ('eu4.exe','eu4','eu4.app/Contents/MacOS/eu4')):raise ValueError('EU4 executable absent')

"""
    assert raw.count(marker)==1;raw=raw.replace(marker,preflight+marker)
    raw=raw.replace('    args=parser.parse_args()','    parser.add_argument("--confirmed-version",help="Only after manually checking game version 1.37.5")\n    args=parser.parse_args()\n    g13_preflight(args.game,args.confirmed_version)')
    return raw.encode()

def base(profile):
    if profile not in PROFILES:raise ValueError('unknown profile')
    inp=ROOT/PROFILES[profile];payload=readzip(inp,PINS[PROFILES[profile]])
    old='american_destiny_v24/';orig={k[len(old):]:v for k,v in payload.items() if k.startswith(old)}
    f=dict(orig);legacy=lifecycle.apply(f);catalog=dev2.apply(f,lang(profile));edition=profile.split('_')[-1]
    desc=f'name="American Destiny 2.4 Integrated Preview 1 {edition} {lang(profile)}"\nversion="{VERSION}"\nsupported_version="1.37.5"\n'.encode()
    f['descriptor.mod']=desc
    if f['missions/ad_v2.txt']!=orig['missions/ad_v2.txt']:raise ValueError('mission tree changed')
    files={MOD+'/'+k:v for k,v in f.items()};files[MOD+'.mod']=desc+f'path="mod/{MOD}"\n'.encode();files['install.py']=installer_source();files['README.md']=(HERE/'PACKAGE.md').read_bytes();files['SHA256SUMS.txt']=checksum_manifest(files)
    data=zip_bytes({profile+'/'+k:v for k,v in files.items()});return data,dict(base=PROFILES[profile],base_sha256=PINS[PROFILES[profile]],sha256=sha(data),bytes=len(data),changed={k:sha(v) for k,v in f.items() if orig.get(k)!=v},files=len(f),diagnostic_actions=len(catalog),guarded_native_actions=len(legacy))

def build(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);result={}
    for profile in sorted(PROFILES):
        data,record=base(profile);write_immutable(out/(profile+'.zip'),data);result[profile]=record
    man={'schema':1,'source_revision':SOURCE,'version':VERSION,'profiles':result,'default_components':[],'opt_in':['war','law','estate','ideas'],'game_version':'1.37.5','status':'offline candidate; no ENGINE/GEKS/VISUAL PASS'}
    write_immutable(out/'manifest.json',(json.dumps(man,indent=2,sort_keys=True)+'\n').encode());write_immutable(out/'SHA256SUMS',''.join(v['sha256']+'  '+k+'.zip\n' for k,v in result.items()).encode());return man

def locate_version(game):
    # Read a small set of expected version metadata; no launching the game or broad disk scan.
    versions=[]
    for p in (game/'launcher-settings.json',game/'version.txt',game/'game_version.txt'):
        if not p.is_file():continue
        if p.stat().st_size>1024*1024:raise ValueError('unexpected version metadata size')
        try:
            value=json.loads(p.read_text(encoding='utf-8-sig')) if p.suffix=='.json' else p.read_text(encoding='utf-8-sig')
            candidates=[value.get(k,'') for k in ('version','rawVersion','gameVersion')] if isinstance(value,dict) else [value]
            for x in candidates:
                found=re.search(r'(?<!\d)(\d+\.\d+\.\d+)(?:\.\d+)?(?!\d)',str(x))
                if found:versions.append(found[1])
        except (UnicodeError,json.JSONDecodeError):continue
    if len(set(versions))>1:raise ValueError('противоречивые сведения о версии игры')
    return versions[0] if versions else None

def validate_game(game,confirmed=None,fixture=False):
    game=game.resolve(strict=True)
    if not (game/'missions/USA_Missions.txt').is_file():raise ValueError('не найдена исходная USA_Missions.txt')
    if fixture:return
    actual=locate_version(game)
    if actual and actual!='1.37.5':raise ValueError('версия игры '+actual+'; требуется 1.37.5')
    if not actual and confirmed!='1.37.5':raise ValueError('версия не определена; проверьте 1.37.5 в меню игры и передайте --confirmed-version 1.37.5')
    if not any((game/n).is_file() for n in ('eu4.exe','eu4','eu4.app/Contents/MacOS/eu4')):raise ValueError('не найден исполняемый файл EU4')

def validate_war_replacement(root):
    # No private result depending on the removed legacy CB may leave staging.
    # Check all generated gameplay text, not the original game files.
    stale=[p.relative_to(root).as_posix() for p in sorted(root.rglob('*.txt'))
           if re.search(rb'\bcb_reconquest\b',p.read_bytes())]
    if stale:raise ValueError('legacy reconquest CB still referenced: '+', '.join(stale))
    cb=parse((root/'common/cb_types/ad_12.txt').read_text(encoding='utf-8-sig')).first('ad_12_restore')
    if cb is None or cb.scalar('war_goal')!='ad_12_core':raise ValueError('replacement CB missing or invalid')
    goal=parse((root/'common/wargoal_types/ad_12.txt').read_text(encoding='utf-8-sig')).first('ad_12_core')
    if goal is None:raise ValueError('replacement war goal missing')
    effects=(root/'common/scripted_effects/ad_12.txt').read_text(encoding='utf-8-sig')
    if not re.search(r'\bcasus_belli\s*=\s*ad_12_restore\b',effects):raise ValueError('replacement war declaration missing')

def stage(profile,game,out,requested=(),book=None,values=None,confirmed=None,packages=None,fixture=False):
    if profile not in PROFILES:raise ValueError('неизвестный профиль')
    chosen=components(profile,requested,book);game=Path(game).resolve(strict=True);out=Path(out)
    validate_game(game,confirmed,fixture)
    if out.exists() or out.is_symlink() or any(out.resolve().is_relative_to(p) for p in (ROOT,game)) or game.is_relative_to(out.resolve()):raise ValueError('выберите новый отдельный каталог вне Git и игры')
    packages=Path(packages or HERE/'dist').resolve(strict=True);man=json.loads((packages/'manifest.json').read_text());
    if man['source_revision']!=SOURCE or man['version']!=VERSION or man['profiles'][profile]['base_sha256']!=PINS[PROFILES[profile]]:raise ValueError('manifest mismatch')
    package=packages/(profile+'.zip');entries=readzip(package,man['profiles'][profile]['sha256'])
    nearest=next((p for p in [out.parent,*out.parents] if p.exists()),None)
    if nearest is None or shutil.disk_usage(nearest).free<100*1024**2:raise ValueError('недостаточно места (минимум 100 МиБ для чистого стенда)')
    with tempfile.TemporaryDirectory() as temp:
        tmp=Path(temp);src=tmp/'package';src.mkdir()
        for k,v in entries.items():
            p=src/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
        spec=importlib.util.spec_from_file_location('g13_package_install',src/'install.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        mod.install(src,game,tmp/'mod');root=tmp/'mod'/MOD;L=lang(profile)
        # The G11 functions add exactly one old layer; G12 replaces their own content. Distinct locale paths avoid collisions.
        for layer in chosen:
            if layer=='law':
                labels=native.institutions(game,root,L);native.write(root,'localisation/ad_13_law_native_l_english.yml',loc(labels,L));domestic.extend(root,L,'law');(root/'localisation/ad_12_l_english.yml').rename(root/'localisation/ad_13_law_l_english.yml')
            elif layer=='estate':
                labels=native.privileges(game,root);native.write(root,'localisation/ad_g10_native_l_english.yml',loc(labels,L));domestic.extend(root,L,'estate');(root/'localisation/ad_12_l_english.yml').rename(root/'localisation/ad_13_estate_l_english.yml')
            elif layer=='war':
                # G12 replaces the G11 war decisions with the mod's own CB.
                # Keep the historical G11 builder's default fail-closed guard.
                labels=union.split(game,root,require_vanilla_reconquest=False);native.write(root,'localisation/ad_g10_native_l_english.yml',loc(labels,L));conflict.labels.clear();old_stage.war(root,L);reconstruction.patch(root)
                validate_war_replacement(root)
            elif layer=='ideas':
                import ideas
                ideas.patch(root,game,L,book,values)
        # Recompute diagnostics from effective post-layer guards. No gameplay changes by display.
        f={p.relative_to(root).as_posix():p.read_bytes() for p in (root/H,root/T,*sorted((root/'decisions').glob('*.txt')))}
        catalog=dev2.apply(f,L)
        for p in (H,'events/ad_13_explain.txt','localisation/ad_13_explain_l_english.yml'):(root/p).write_bytes(f[p])
        # No GUI or stale definitions from prior labs; no whole native host may enter the public package.
        if any(root.rglob('countrygovernmentview.gui')):raise ValueError('visual stage prohibited')
        receipt={'version':VERSION,'profile':profile,'package_sha256':sha(package.read_bytes()),'components':chosen,'fixture':fixture,'verified_version':locate_version(game),'manual_version':confirmed if not fixture else None,'diagnostic_actions':len(catalog),'files':{p.relative_to(root).as_posix():sha(p.read_bytes()) for p in sorted(root.rglob('*')) if p.is_file()}}
        # Reserve final output only after complete validation and build; failure removes only generated output.
        out.mkdir(parents=True,exist_ok=False)
        try:shutil.copytree(root,out/MOD);shutil.copyfile(tmp/'mod'/(MOD+'.mod'),out/(MOD+'.mod'));(out/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
        except BaseException:shutil.rmtree(out);raise
    return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);cmd=p.add_subparsers(dest='cmd',required=True)
    b=cmd.add_parser('build');b.add_argument('--out',type=Path,default=HERE/'dist')
    s=cmd.add_parser('stage');s.add_argument('profile',choices=sorted(PROFILES));s.add_argument('game',type=Path);s.add_argument('out',type=Path);s.add_argument('--components',nargs='*',default=[]);s.add_argument('--book',type=Path);s.add_argument('--values',type=Path);s.add_argument('--confirmed-version');s.add_argument('--packages',type=Path)
    a=p.parse_args()
    if a.cmd=='build':print(json.dumps(build(a.out),ensure_ascii=False,indent=2))
    else:print(json.dumps({k:v for k,v in stage(a.profile,a.game,a.out,a.components,a.book,a.values,a.confirmed_version,a.packages).items() if k!='files'},ensure_ascii=False,indent=2))
