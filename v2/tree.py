"""Generate USA series from the pinned QoL scripts. Row numbers are source ordinals."""
import re
from pathlib import Path

# Interior | Treasury | Constitution | Society | Foreign affairs
GRID = """
- - 11 - -
- 15:11 12:11 21:11 20:11
- 64:15 13:12 52:21 69:20
- 65:64 14:13 22:52 70:69
- 25:65 16:14 72:22 23:69
- 63:25 18:16 39:72 48:70
45:18 67:64 58:18 17:18 50:48
46:45 59:58 34:58 19:17 49:50
29:46 73:67 35:34 28:19 57:49
60:29 24:19 36:35 32:28 61:20
62:29 26:24 37:36 33:32 30:29
66:62 53:26 75:37 54:28 40:30,23
31:30 74:53 68:36,59 76:33 55:40
47:45,31 27:73,67 38:37,33 71:28 42:55
- 44:27,25 - 43:71,54 41:40
- - - 77:43 56:41
- - - - 78:55
- - 51:47,44,38,43,40 - -
"""
COLONY={1:[],2:[1],3:[2],4:[2],5:[2],6:[4],7:[3,5,6],8:[3],9:[2],10:[2]}
def layout():
    cells={i:(5,i,deps) for i,deps in COLONY.items()}
    for y,row in enumerate(GRID.strip().splitlines(),1):
        assert len(row.split())==5
        for x,val in enumerate(row.split(),1):
            if val=='-': continue
            key,_,deps=val.partition(':')
            n=int(key)
            assert n not in cells
            cells[n]=(x,y,list(map(int,deps.split(','))) if deps else [])
    assert set(cells)==set(range(1,79))
    for i,(x,y,deps) in cells.items():
        assert deps or i in (1,11)
        for j in deps:
            assert (j<=10)==(i<=10) and cells[j][1]<y,(i,j)
    return cells

def generate(source,edit=lambda n,s:s):
    raw=re.findall(r'^    (ad_\w+) = \{(.*?)^    \}',source,re.M|re.S)
    assert len(raw)==len(set(k for k,v in raw))==78
    names={i:k for i,(k,v) in enumerate(raw,1)}
    assert names[11]=='ad_declaration' and names[78]=='ad_hist_cruise'
    series=['' for _ in range(6)]
    for i,(slot,pos,deps) in layout().items():
        body=edit(i,raw[i-1][1])
        body=re.sub(r'        (position|required_missions) = .*\n','',body)
        req=' '.join(names[j] for j in deps)
        series[0 if i<=10 else slot]+=f'    {names[i]} = {{\n        position = {pos}\n        required_missions = {{ {req} }}{body}    }}\n'
    out=''
    for i,body in enumerate(series):
        potential='tag = USA' if i else 'NOT = { tag = USA } is_colonial_nation = yes capital_scope = { colonial_region = colonial_eastern_america }'
        out+=f'ad_v2_series_{i} = {{\n    slot = {i or 5}\n    generic = no\n    ai = no\n    potential = {{ {potential} }}\n{body}}}\n'
    assert out.count('required_missions')==78 and out.count('{')==out.count('}')
    return out
if __name__=='__main__':
    print(generate('\n'.join(p.read_text() for p in sorted(Path('v2/base/missions').glob('*.txt')))))
