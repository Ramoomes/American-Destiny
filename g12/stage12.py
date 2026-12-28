"""Build one isolated layer in a new private directory."""
import argparse,shutil,tempfile
from common12 import *
import conflict,peace

def war(root,lang):
    conflict.wire(root)
    data={**conflict.render(),**peace.terms(),**peace.ads()}
    for name,raw in data.items():
        if name=='decisions/ad_g10.txt':(root/name).unlink()
        write(root,name,raw+'\n')
    write(root,'localisation/ad_12_l_english.yml',loc(conflict.labels,lang))

def build(profile,game,out,mode='war'):
    game=game.resolve(strict=True)
    if mode not in ('war','law','estate') or 'Experimental' not in profile:raise ValueError('Experimental labs only')
    if any(out.resolve().is_relative_to(p) for p in (game,ROOT)) or out.exists() or out.is_symlink():raise ValueError('choose a new private folder')
    with tempfile.TemporaryDirectory() as d:
        src=Path(d)/'stage'
        stage(profile,game,src,extra={'war':'split','law':'institutions','estate':'privileges'}[mode])
        lang='RU' if '_RU_' in profile else 'EN'
        if mode=='war':war(src/MOD,lang)
        else:
            from domestic import extend
            extend(src/MOD,lang,mode)
        out.mkdir(parents=True,exist_ok=False)
        try:
            shutil.copytree(src/MOD,out/MOD)
            shutil.copyfile(src/(MOD+'.mod'),out/(MOD+'.mod'))
        except Exception:
            shutil.rmtree(out)
            raise
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('profile',choices=list(PINS))
    p.add_argument('game',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--mode',choices=['war','law','estate'],default='war')
    build(**vars(p.parse_args()))
