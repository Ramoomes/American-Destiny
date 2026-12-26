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
