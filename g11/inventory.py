"""Private metadata inventory for a licensed EU4 installation. Writes only to stdout."""
import argparse,hashlib,json,re
from pathlib import Path
import panel
from native import files,children,one
from install import direct

def inventory(game):
    def index(kind):
        for path,raw,clean,items in files(game,kind):
            sha=hashlib.sha256(raw).hexdigest()
            for i in children(items,None):
                yield items[i][0].decode('ascii'),clean,items,i,sha
    rep=one((r for r in index('governments') if r[0]=='republic'),'republic')
    _,clean,items,i,sha=rep
    tiers=children(items,one(children(items,i,b'reform_levels'),'levels'))
    def array(i,key):
        _,a,b,_=items[one(children(items,i,key),str(key))]
        if not re.fullmatch(rb'[\s\w]+',clean[a+1:b]):raise ValueError('nonliteral list')
        return clean[a+1:b].decode().split()
    wanted={k:t for t in (2,3) for k in array(tiers[t-1],b'reforms')}
    report={'governments_sha256':sha,'reforms':{},'privileges':{},'ideas':{}}
    for kind,target in [('government_reforms','reforms'),('estate_privileges','privileges'),('ideas','ideas')]:
        for key,clean,items,i,sha in index(kind):
            if kind=='government_reforms' and key not in wanted:continue
            if kind=='ideas' and key not in [t+'_ideas' for t in 'ENG GBR FRA CAS SPA POR BUR HAB USA'.split()]:continue
            if key in report[target]:raise ValueError('duplicate '+key)
            r={'sha256':sha,'blocks':[]}
            for j in [i]+children(items,i):
                name,a,b,_=items[j]
                fingerprint=hashlib.sha256(clean[a:b+1]).hexdigest()
                symbols=re.findall(rb'\b(\w+)\s*=\s*(-?\d+(?:\.\d+)?)(?=[\s}]|$)',direct(clean,items,j))
                tags=sorted(set(x.decode() for x in re.findall(rb'\b(?:tag|was_tag)\s*=\s*([A-Z]{3})\b',clean[a:b])))
                r['blocks'].append([name.decode(),fingerprint,tags,[(k.decode(),v.decode()) for k,v in symbols]])
            if target=='reforms':r['tier']=wanted[key]
            report[target][key]=r
    report['missing']=sorted(set(wanted)-report['reforms'].keys())
    return report
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('game',type=Path)
    print(json.dumps(inventory(cli.parse_args().game),indent=1,sort_keys=True))
