"""Read-only comparison. Never starts EU4, changes files, or uploads logs."""
from collections import Counter
from pathlib import Path
import argparse,hashlib,json,re,zipfile

def verify(archive,mod,receipt):
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    profiles=json.loads(receipt.read_text(encoding='utf8'))['profiles']
    matches=[(p,lang) for p in profiles for lang in ('EN','RU') if p[lang]==digest]
    if not matches:raise ValueError('Archive not in the release receipt')
    p,lang=matches[0]
    issues=[]
    with zipfile.ZipFile(archive) as z:
        expected=set(z.namelist())
        for k in sorted(expected):
            path=mod/k
            if not path.is_file():issues.append(('missing',k))
            elif path.read_bytes()!=z.read(k):issues.append(('changed',k))
        folder=mod/next(k.split('/')[0] for k in expected if '/' in k)
        for path in sorted(folder.rglob('*')):
            k=path.relative_to(mod).as_posix()
            if path.is_file() and k not in expected:issues.append(('extra',k))
    return lang,p['grid'],p['without'],issues

def delta(before,after):
    def read(path):
        return Counter(re.sub(r'^\[\d\d:\d\d:\d\d\]\s*','',line.strip()) for line in
            path.read_text(encoding='utf-8-sig',errors='replace').splitlines() if line.strip())
    return read(after)-read(before)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('archive',type=Path)
    ap.add_argument('mod',type=Path,help='EU4 user mod directory')
    ap.add_argument('--logs',type=Path,nargs=2,metavar=('BASELINE','LAB'))
    args=ap.parse_args()
    lang,wide,skip,issues=verify(args.archive,args.mod,Path(__file__).resolve().parents[1]/'tests/g2-static/AD_PROFILES.json')
    print(lang,'grid:',wide,'disabled:',skip,'file discrepancies:',len(issues))
    for kind,path in issues:print(kind,path)
    if args.logs:
        new=delta(*args.logs)
        print('Additional log lines (not necessarily caused by the mod):',new.total())
        for line,count in new.most_common():print(count,line)
    print('No runtime verdict.')
    raise SystemExit(int(bool(issues)))
