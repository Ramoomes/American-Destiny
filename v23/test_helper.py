"""Isolated synthetic Windows-like directory exercise of actual shipped Helper.
No Steam, launcher, native GEKS, remote data or game.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import importlib.util,json,sys,zipfile,time,hashlib,argparse
HERE=Path(__file__).resolve().parent
def load(p):
    s=importlib.util.spec_from_file_location('AD23Helper',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main(dist):
    with TemporaryDirectory() as tmp:
        r=Path(tmp);archive=dist/'American_Destiny_2.3_Test_Helper.zip'
        with zipfile.ZipFile(archive) as z:assert not z.testzip();z.extractall(r)
        helper=r/archive.stem
        h=load(helper/'Helper.py')
        g=r/'game';(g/'missions').mkdir(parents=True)
        src=g/'missions/USA_Missions.txt';src.write_bytes(b'usa_missions_main = { potential = { tag = USA } }')
        (g/'launcher-settings.json').write_text('{"version":"v1.37.5"}')
        u=r/'Documents/Paradox Interactive'/h.GAME;mod=u/'mod';(mod/h.MOD).mkdir(parents=True)
        (mod/h.MOD/'prior.txt').write_bytes(b'prior')
        (mod/(h.MOD+'.mod')).write_bytes(b'descriptor prior')
        (mod/'american_destiny_v22').mkdir();(mod/'american_destiny_v22'/'preserved.txt').write_text('v22')
        (mod/'geks.mod').write_text('name="GEKS LITE"')
        s=r/'session';s.mkdir();(s/'Evidence').mkdir()
        z=helper/'American_Destiny_2.3_RU_GEKS_Safe.zip';base=h.inventory(mod)
        try:h.deploy(z,'wrong',g,u,s,[])
        except ValueError:pass
        else:raise AssertionError('bad hash accepted')
        assert h.inventory(mod)==base
        h.deploy(z,h.sha(z),g,u,s,[])
        expected=h.get(s/'state.json')['files']
        assert h.inventory(mod)==expected and h.version(g)=='1.37.5' and h.geks(g,u)
        assert (mod/'american_destiny_v22'/'preserved.txt').read_text()=='v22'
        old=mod/h.MOD/'descriptor.mod';data=old.read_bytes();old.write_bytes(data+b'\n# modified')
        missing=mod/h.MOD/'missions/ad_v2.txt';missing_data=missing.read_bytes();missing.unlink()
        extra=mod/h.MOD/'extra.txt';extra.write_text('unexpected')
        with patch('builtins.input',return_value=''):
            report=h.collect(u,s)
        with zipfile.ZipFile(report) as f:
            d=json.loads(f.read(report.stem+'/report.json'))
        assert d['integrity'] is False
        diff=d['integrity_diff'];assert diff=={'missing':[h.MOD+'/missions/ad_v2.txt'],'extra':[h.MOD+'/extra.txt'],'changed':[h.MOD+'/descriptor.mod']}
        old.write_bytes(data);missing.write_bytes(missing_data);extra.unlink()
        assert h.inventory(mod)==expected
        h.rollback(u,s)
        assert h.inventory(mod)==base and (mod/'american_destiny_v22'/'preserved.txt').read_text()=='v22'
        print(json.dumps({'status':'STATIC/MOCK PASS','wrong_hash_rejected':True,'installed_inventory':len(expected),'tamper_missing_extra_diagnosed':diff,'rollback_prior_exact':True,'v22_unchanged':True,'actual_eu4':'NOT TESTED'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dist',type=Path,default=HERE.parent/'dist');a=p.parse_args();main(a.dist)
