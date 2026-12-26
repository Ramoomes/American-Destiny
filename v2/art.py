"""Registry snapshot based on visual-production 9a2dbe42; opt in only."""
from pathlib import Path
import csv,re,struct
root=Path(__file__).parent
def validate(data,mission):
    assert data[:4]==b'DDS ' and len(data)==(14996 if mission else 33920)
    unpack=lambda pos,n:struct.unpack_from('<'+'I'*n,data,pos)
    assert unpack(4,1)==(124,) and unpack(12,2)==((63,59) if mission else (132,512))
    assert unpack(28,1)==(0,) and unpack(76,1)==(32,)
    if mission:
        assert unpack(80,7)==(65,0,32,0xff0000,0xff00,0xff,0xff000000)
    else:
        assert data[84:88]==b'DXT1'
def bind(files,folder=None):
    with (root/'visual.csv').open() as f: rows=list(csv.DictReader(f))
    keys={(r['type'],r['id']) for r in rows}
    assert len(keys)==len(rows)==len({r['sprite'] for r in rows})
    expected={('mission',k) for k in re.findall(r'^    (ad_\w+) = \{',files['missions/ad_v2.txt'],re.M)}
    expected.update(('event',k) for path,s in files.items() if path.startswith('events/') for k in re.findall(r'^    id = (\S+)',s,re.M))
    assert not expected-keys,expected-keys
    added={}
    sprites=[]
    for r in rows:
        key=r['id']
        if not folder or (r['type'],key) not in expected:continue
        path=r['path']
        assert path.startswith('gfx/') and '..' not in path
        src=Path(folder)/path
        if not src.is_file():continue
        data=src.read_bytes()
        mission=r['type']=='mission'
        validate(data,mission)
        sprite=r['sprite']
        if mission:
            p='missions/ad_v2.txt'
            pattern=r'(^    '+key+r' = \{[^}]*?required_missions = \{[^}]*\}\s*icon = )\w+'
            files[p],n=re.subn(pattern,lambda m:m[1]+sprite,files[p],flags=re.M)
            assert n==1
        else:
            marker='    id = '+key+'\n'
            p,=[p for p,s in files.items() if p.startswith('events/') and marker in s]
            files[p]=files[p].replace(marker,marker+'    picture = '+sprite+'\n')
        sprites.append(f'    spriteType = {{ name = "GFX_{sprite}" texturefile = "{path}" }}')
        added[path]=data
    if sprites:files['interface/ad_v2.gfx']='spriteTypes = {\n'+'\n'.join(sprites)+'\n}\n'
    return added
