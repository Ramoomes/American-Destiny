from helper import Helper as h
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import zipfile,time
with TemporaryDirectory() as d:
    root=Path(d);g=root/'game';u=root/'OneDrive/Documents/Paradox Interactive'/h.GAME
    session=root/'test';session.mkdir()
    (session/'Evidence').mkdir()
    (g/'missions').mkdir(parents=True)
    (g/'missions/USA_Missions.txt').write_text('usa_missions_main = { potential = { tag = USA } }')
    (g/'launcher-settings.json').write_text('{"version":"v1.37.5"}')
    mods=u/'mod';(mods/h.MOD).mkdir(parents=True)
    (mods/'geks.mod').write_text('name="GEKS LITE"')
    (mods/h.MOD/'before').write_text('old')
    assert h.version(g)=='1.37.5' and h.geks(g,u)
    z=next(Path('dist').glob('*2.2*RU*Safe.zip'))
    try:h.deploy(z,'wrong',g,u,session,[])
    except ValueError:pass
    else:raise AssertionError()
    h.deploy(z,h.sha(z),g,u,session,[])
    assert len(list((mods/h.MOD).rglob('*.dds')))==92
    time.sleep(0.05);(u/'logs').mkdir();(u/'save games').mkdir()
    (u/'logs/error.log').write_text('unrelated\nad_21_error C:\\private\\hello')
    (u/'save games/AD22_USA.eu4').write_text('test')
    (u/'save games/private.eu4').write_text('private')
    (session/'Evidence/AD22_test.png').write_text('test')
    with patch('builtins.input',return_value='1'):out=h.collect(u,session)
    with zipfile.ZipFile(out) as f:
        assert len(f.namelist())==4 and b'private' not in f.read(out.stem+'/error.log') and b'unrelated' not in f.read(out.stem+'/error.log')
    h.rollback(u,session)
    assert (mods/h.MOD/'before').read_text()=='old' and h.geks(g,u)
