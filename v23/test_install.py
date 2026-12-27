"""Mock local install checks. NOT EU4/GEKS runtime acceptance."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,hashlib,importlib.util,json,shutil,sys,zipfile
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def expect_error(f,kind):
    try:f()
    except kind:return True
    raise AssertionError('Expected '+str(kind))
def checks(archive):
    with TemporaryDirectory() as tmp:
        t=Path(tmp)
        with zipfile.ZipFile(archive) as z:assert not z.testzip();z.extractall(t)
        root=t/archive.stem
        m=load(root/'install.py','installer')
        game=t/'fixture-game';(game/'missions').mkdir(parents=True);(game/'interface').mkdir()
        source=game/'missions/USA_Missions.txt'
        raw=b'usa_missions_main = { potential = { tag = USA } } next_series = { potential = { tag = ENG } }\n'
        source.write_bytes(raw)
        g=game/'missions/generic.txt';g.write_bytes(b'generic_series = { generic = yes potential = { always = yes } }')
        (game/'interface/icons.gfx').write_bytes(b'spriteTypes = { spriteType = { name = "GFX_mission_assemble_an_army" } }')
        mods=t/'installed'/'mod'
        path=root/'american_destiny_v23/common/event_modifiers/ad_v2.txt'
        before=path.read_bytes()
        path.write_bytes(before+b'\n# modified')
        assert expect_error(lambda:m.install(root,game,mods),ValueError) and not mods.exists()
        path.write_bytes(before)
        extra=root/'american_destiny_v23/extra.txt';extra.write_text('unexpected')
        assert expect_error(lambda:m.install(root,game,mods),ValueError) and not mods.exists()
        extra.unlink()
        m.install(root,game,mods)
        installed=mods/'american_destiny_v23'
        assert source.read_bytes()==raw
        assert b'\n next_series = {' in (installed/'missions/USA_Missions.txt').read_bytes()
        assert b'NOT = { tag = USA }' in (installed/'missions/generic.txt').read_bytes()
        assert expect_error(lambda:m.install(root,game,mods),FileExistsError)
        assert expect_error(lambda:m.install(root,game,game/'mod'),ValueError)
        second=t/'noart'/'mod';m.install(root,game,second,no_art=True)
        out=second/'american_destiny_v23'
        assert not (out/'gfx').exists()
        assert not list((out/'interface').glob('ad_*.gfx'))
        import re
        assert not re.search(rb'icon\s*=\s*(?:GFX_)?ad_\w+', (out/'missions/ad_v2.txt').read_bytes())
        assert not any(re.search(rb'picture\s*=\s*(?:GFX_)?ad_\w+',p.read_bytes()) for p in (out/'events').glob('*.txt'))
        if 'Safe' in archive.name:
            assert expect_error(lambda:m.install(root,game,t/'ref'/'mod',with_reforms=True),ValueError)
        return {'tampered_bytes_rejected':True,'unexpected_payload_rejected':True,'same_line_following_series_preserved':True,'local_generic_guard':True,'game_unchanged':True,'overwrite_refused':True,'inside_game_rejected':True,'noart_clean':True}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dist',type=Path,default=HERE.parent/'dist');a=p.parse_args()
    out={z.name:checks(z) for z in sorted(a.dist.glob('American_Destiny_2.3_*_*.zip')) if 'Helper' not in z.name}
    assert len(out)==4
    print(json.dumps(out,indent=2))
