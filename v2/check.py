from build import *
from install import install
import tempfile
from collections import Counter
joined='\n'.join(files.values())
def scan(pattern,s=joined):return re.findall(pattern,s,re.M)
def unique(xs):
    repeats=[x for x,n in Counter(xs).items() if n>1]
    assert not repeats,repeats
    return set(xs)
events=unique(scan(r'^    id = ([\w.]+)'))
decisions=unique([k for p,s in files.items() if p.startswith('decisions/') for k in scan(r'^    (ad_\w+) = \{',s)])
modifiers=unique([k for p,s in files.items() if 'event_modifiers' in p for k in scan(r'^(ad_\w+) = \{',s)])
assert not set(scan(r'country_event = \{\s*id = ([\w.]+)'))-events
refs=set(scan(r'\b(?:name|title|desc|custom_tooltip) = (ad_[\w.]+)'))
for k in decisions|set(names[1:]):refs.update([k+'_title',k+'_desc'])
assert not refs-en.keys(),refs-en.keys()
assert not set(scan(r'add_(?:country|province)_modifier = \{\s*name = (ad_\w+)'))-modifiers
missing=set(scan(r'has_country_flag = (ad_\w+)'))-set(scan(r'set_country_flag = (ad_\w+)'))
assert not missing,missing
for path,s in files.items():
    depth=0
    for c in re.sub('#[^\n]*','',s):
        depth+=(c=='{')-(c=='}')
        assert depth>=0,path
    assert depth==0,path
print(len(events),'events',len(decisions),'decisions',len(modifiers),'modifiers')
for lang,strings in [('EN',en),('RU',ru)]:
    package(lang,strings)
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        archive=next((HERE.parent/'dist').glob('*_'+lang+'*'+('Safe' if SAFE else 'Experimental')+'.zip'))
        with zipfile.ZipFile(archive) as z:
            assert not z.testzip()
            z.extractall(root)
        package_dir,=root.iterdir()
        game=root/'game'
        p=game/'missions/USA_Missions.txt'
        p.parent.mkdir(parents=True)
        raw=b'usa_missions_main = { potential = { tag = USA } }'
        p.write_bytes(raw)
        install(package_dir,game,root/'mod')
        assert p.read_bytes()==raw
        assert (root/'mod/american_destiny_v2/missions/USA_Missions.txt').read_bytes()==b'# American Destiny v2'
        try:install(package_dir,game,root/'mod')
        except FileExistsError:pass
        else:raise AssertionError('overwrite')
