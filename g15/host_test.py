"""Check private host bytes from a materialized reference subset. Never export them."""
from stage15 import *
from adapter import inject
def test(source,flat=False):
    with tempfile.TemporaryDirectory() as temp:
        game=Path(temp)/'game'
        for k in CAT['files']:
            p=game/k;p.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source/(p.name if flat else k),p)
        native(game)
        before=hashes(game)
        for lang in ('EN','RU'):
            root=Path(temp)/lang
            for d in ['interface','common/scripted_effects','localisation']:(root/d).mkdir(parents=True)
            panel=Panel(set(FULL))
            panel.write(root,game,lang)
            for name,gui in [('provinceview.gui',panel.province),('countrygovernmentview.gui',panel.gui)]:
                p='interface/'+name
                data=(root/p).read_bytes()
                addition=b'\n'+'\n'.join(gui).encode('ascii')+b'\n'
                assert data.count(addition)==1 and data.replace(addition,b'')==(game/p).read_bytes()
                from install import blocks
                blocks(data)
                print(lang,name,len(data),'bytes · insertion reversible')
        assert hashes(game)==before
        for wrong in [b'windowType = { name = "province_window" }',b'windowType = { name = "wrong" windowType = { name = "province_window" } }',b'windowType = { name = "provinceview" windowType = { name = "province_window" } windowType = { name = "province_window" } }']:
            try:inject(b'guiTypes = { '+wrong+b' }',b'province_window','x')
            except ValueError:continue
            raise AssertionError('unexpected host accepted')
        (game/'interface/provinceview.gui').write_bytes(b'bad')
        try:native(game)
        except ValueError:return
        raise AssertionError('accepted damaged host')
if __name__=='__main__':test(Path(sys.argv[1]),'--flat' in sys.argv)
