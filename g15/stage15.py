"""G15 offline builder. Write only a new private staging directory."""
import argparse,subprocess,tempfile
from deck import *
from extensions import extensions
from layout_test import fits
from runtime_fixes import apply_runtime_fixes
base=prior.base
MOD='american_destiny_g15'
FULL=prior.COMBINED+['gui','province']
OPTIONS=prior.LAYERS|{'t1'}
PIN='978a925a0c3522fa6c2b385b9096ba8575236521d4c92c85cf2a3c935c97a478'
DIST=ROOT/'g13/dist'
def check_package(profile):
    if sha(DIST/'manifest.json')!=PIN:raise ValueError('manifest hash mismatch')
    spec=json.loads((DIST/'manifest.json').read_bytes())['profiles'][profile]
    return base.readzip(DIST/(profile+'.zip'),spec['sha256'])
def selection(profile,layers,display):
    selected=set(layers)
    if profile not in base.PROFILES or len(selected)!=len(layers) or selected-OPTIONS or {'south','war'}<=selected:raise ValueError('invalid profile or layers')
    if selected and profile.endswith('_Safe'):raise ValueError('Safe cannot take overlays')
    if 'gui' in selected and not {'foreign','civic'}<=selected:raise ValueError('gui requires civic foreign')
    if 'province' in selected and ('gui' not in selected or not selected&{'south','war'}):raise ValueError('province requires gui and war or south')
    if 'gui' in selected and not fits(*display):raise ValueError('panel exceeds display, remove gui and province')
    return selected
def trade(game,root):
    p=Path('common/tradenodes/00_tradenodes.txt')
    if (root/p).exists():raise ValueError('trade overlay conflict')
    (root/p).parent.mkdir(exist_ok=True)
    subprocess.run(['node',str(ROOT/'tools/patch_trade_t1.mjs'),str(game/p),str(root/p)],check=True)
def hashes(root):return {p.relative_to(root).as_posix():sha(p) for p in sorted(root.rglob('*')) if p.is_file()}
def valid(root):
    seen=set()
    for kind in ('scripted_effects','scripted_triggers','custom_gui','event_modifiers'):
        for p in (root/'common'/kind).glob('*.txt'):
            for obj in parse(p.read_text(encoding='utf-8-sig')).children():
                key=obj.scalar('name') if kind=='custom_gui' else obj.key
                if (kind,key) in seen:raise ValueError('duplicate '+key)
                seen.add((kind,key))
    events=set()
    for p in (root/'events').glob('*.txt'):
        for ev in parse(p.read_text(encoding='utf-8-sig')).children():
            if ev.key not in ('country_event','province_event'):continue
            key=ev.scalar('id')
            if key in events:raise ValueError('duplicate '+key)
            events.add(key)
    return len(events)
def stage(profile,game,out,layers=(),confirmed=None,display=(1920,1080,100),fixture=False):
    selected=selection(profile,layers,display)
    game=Path(game).resolve(strict=True)
    out=Path(out)
    if out.is_symlink() or out.exists() or any(out.resolve().is_relative_to(p) for p in (ROOT,game)) or game.is_relative_to(out.resolve()):raise ValueError('choose a fresh path outside repository and game')
    check_package(profile)
    inherited=selected-{'gui','province','t1'}
    lang=base.lang(profile)
    with tempfile.TemporaryDirectory() as work:
        stage=Path(work)/'private'
        with extensions():report=prior.build(profile,game,stage,sorted(inherited),confirmed,fixture)
        root=stage/MOD
        (stage/prior.MOD).rename(root)
        (stage/(prior.MOD+'.mod')).unlink()
        if 'gui' in selected:
            panel=Panel(selected)
            panel.write(root,game,lang,fixture)
            report.update(buttons=len(panel.matrix),pages=len(panel.book),display=display)
        if 't1' in selected:trade(game,root)
        if selected&{'war','south'}:base.validate_war_replacement(root)
        report['g15_2_runtime_fixes']=apply_runtime_fixes(root,game,selected,fixture)
        desc=f'name="American Destiny G15 {lang} {profile.split("_")[-1]}"\nversion="2.4-G15"\nsupported_version="1.37.5"\n'
        (root/'descriptor.mod').write_bytes(desc.encode())
        (stage/(MOD+'.mod')).write_bytes((desc+f'path="mod/{MOD}"\n').encode())
        report.update(version='G15',profile=profile,events=valid(root),components=sorted(selected),fixture=fixture,files=hashes(root),descriptor_sha256=sha(stage/(MOD+'.mod')))
        (stage/'receipt.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n',encoding='utf8')
        out.mkdir(parents=True,exist_ok=False)
        try:
            shutil.copytree(stage,out,dirs_exist_ok=True)
            if hashes(out)!=hashes(stage):raise ValueError('copy mismatch')
        except BaseException:shutil.rmtree(out);raise
        return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('profile',choices=sorted(base.PROFILES))
    p.add_argument('game',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--layers',nargs='*',choices=sorted(OPTIONS),default=[])
    p.add_argument('--full',action='store_true')
    p.add_argument('--display',nargs=3,type=int,default=(1920,1080,100))
    p.add_argument('--confirmed-version',dest='confirmed',choices=['1.37.5'])
    a=vars(p.parse_args())
    if a.pop('full'):a['layers']+=FULL
    print(stage(**a)['components'])
