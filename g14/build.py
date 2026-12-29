"""Stage a private G14 pair from immutable G13 archives."""
import argparse,json,shutil,sys,tempfile
from contextlib import nullcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'g13'))
import integrate as base
import territory

MOD='american_destiny_g14'
LAYERS={'law','estate','war','south','civic','foreign','gui','province'}
COMBINED=['law','estate','south','civic','foreign']
def build(profile,game,out,layers=(),confirmed=None,fixture=False):
    game=Path(game).resolve(strict=True)
    out=Path(out)
    if out.exists() or out.is_symlink() or any(out.resolve().is_relative_to(d) for d in (game,ROOT)) or game.is_relative_to(out.resolve()):
        raise ValueError('choose a fresh directory outside game and repository')
    selected=set(layers)
    if len(selected)!=len(layers) or selected-LAYERS or {'war','south'}<=selected:raise ValueError('invalid layer combination')
    if selected and not profile.endswith('_Experimental'):raise ValueError('Safe is isolated')
    if selected&{'gui','province'} and 'civic' not in selected:raise ValueError('GUI requires civic')
    if 'province' in selected and not selected&{'war','south'}:raise ValueError('province requires war or south')
    old=selected&{'law','estate','war'}
    if 'south' in selected:old.add('war')
    with tempfile.TemporaryDirectory() as temp:
        stage=Path(temp)/'stage'
        with territory.expand() if 'south' in selected else nullcontext():
            info=base.stage(profile,game,stage,sorted(old),confirmed=confirmed,fixture=fixture)
        root=stage/MOD
        (stage/base.MOD).rename(root)
        lang=base.lang(profile)
        if selected&{'civic','foreign'}:
            from agenda import compose
            compose(root,game,lang,selected)
        desc=f'name="American Destiny G14 {lang} {profile.split("_")[-1]}"\nversion="2.4-G14"\nsupported_version="1.37.5"\n'
        (root/'descriptor.mod').write_bytes(desc.encode())
        (stage/(base.MOD+'.mod')).unlink()
        (stage/(MOD+'.mod')).write_bytes((desc+f'path="mod/{MOD}"\n').encode())
        info.update(version='G14',components=sorted(selected),files={p.relative_to(root).as_posix():base.sha(p.read_bytes()) for p in sorted(root.rglob('*')) if p.is_file()})
        (stage/'receipt.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
        out.mkdir(parents=True,exist_ok=False)
        try:shutil.copytree(stage,out,dirs_exist_ok=True)
        except BaseException:shutil.rmtree(out);raise
        return info

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('profile',choices=sorted(base.PROFILES))
    p.add_argument('game',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--layers',nargs='*',choices=sorted(LAYERS),default=[])
    p.add_argument('--combined',action='store_true')
    p.add_argument('--confirmed-version',dest='confirmed',choices=['1.37.5'])
    args=vars(p.parse_args())
    if args.pop('combined'):args['layers']+=COMBINED
    print(build(**args)['components'])
