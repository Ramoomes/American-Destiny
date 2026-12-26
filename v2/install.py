"""Run from extracted package: python install.py GAME_DIR USER_MOD_DIR."""
import argparse, re, shutil, tempfile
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
            return data[:start]+b'# American Destiny v2'+data[index+1:]
    raise ValueError('Unclosed USA series')

def install(root,game,mods,overlay=False):
    mods=mods.resolve()
    if mods.is_relative_to(game.resolve()) or mods.name.lower()!='mod': raise ValueError('Select user mod folder outside game')
    src=root/'american_destiny_v2'
    out=mods/src.name
    descriptor=mods/(src.name+'.mod')
    if out.exists() or descriptor.exists(): raise FileExistsError('Move previous v2 out first')
    path=Path('missions/USA_Missions.txt')
    shadow=None if overlay else isolate((game/path).read_bytes())
    mods.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=mods) as tmp:
        stage=Path(tmp)/src.name
        shutil.copytree(src,stage)
        if shadow is not None: (stage/path).write_bytes(shadow)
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
    args=parser.parse_args()
    install(Path(__file__).resolve().parent,args.game,args.mods,args.overlay)
