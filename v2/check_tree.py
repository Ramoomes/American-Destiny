from tree import generate, Path
from install import isolate
src=Path(__file__).parent/'base/missions'
out=generate('\n'.join(p.read_text() for p in sorted(src.glob('*.txt'))))
assert out.count('potential = { tag = USA }')==5
assert out.count('generic = no')==6
other=b'other = { potential = { tag = FRA } }\n'
usa=b'usa_missions_main = { potential = { tag = USA } # }\n example = { text = "}" } }'
assert isolate(other+usa+other)==other+b'# American Destiny v2'+other
for bad in (other,usa+usa,usa[:-1],usa.replace(b'USA',b'FRA')):
    try: isolate(bad)
    except ValueError: continue
    raise AssertionError(bad)
print('68 USA + 10 CN, forward edges only, 5 USA slots, isolated shadow')
from install import patch
g=b'a = { generic = yes potential = { x = yes } } b = { generic = yes }'+other
result,n=patch(g,'missions')
assert n==2 and result.count(b'NOT = { tag = USA }')==2 and result.endswith(other)
assert result.count(b'potential =')==3
d=b'country_decisions = { form = { effect = { change_tag = USA } } peer = { effect = { change_tag = FRA } } }'
result,n=patch(d,'decisions')
assert n==1 and result.count(b'swap_non_generic_missions')==1 and result.endswith(d[d.index(b'peer'):])
assert patch(d.replace(b'change_tag = USA',b'change_tag = USA swap_non_generic_missions = yes'),'decisions')==(d.replace(b'change_tag = USA',b'change_tag = USA swap_non_generic_missions = yes'),0)
from install import reforms
from tempfile import TemporaryDirectory
with TemporaryDirectory() as d:
    root=Path(d)
    game=root/'game'
    stage=root/'stage'
    for p in (game/'common/governments',game/'common/government_reforms',stage/'common'):p.mkdir(parents=True)
    src=game/'common/governments/fixture.txt'
    sample=b'republic = { reform_levels = { one = { reforms = { abc } } two = { reforms = { old } } } } monarchy = { }'
    src.write_bytes(sample)
    (game/'common/government_reforms/fixture.txt').write_bytes(b'old = { icon = demo }')
    reforms(stage,game)
    assert src.read_bytes()==sample
    assert (stage/'common/governments/fixture.txt').read_bytes()==sample.replace(b'old ',b'old  ad_v2_treasury_reform ad_v2_county_reform ')
    assert (stage/'common/government_reforms/ad_v2.txt').read_text().count('potential = { tag = USA }')==2
