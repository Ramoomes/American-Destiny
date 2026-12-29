"""Refresh the source-level G12 ledger on the actual G13 combined fixture."""
import csv,json,tempfile
from pathlib import Path
from context import *
import integrate,reconstruction,registry
from check12 import synthetic
DOC=ROOT/'docs/g13'
def table(name,headers,rows):
    with (DOC/name).open('w',encoding='utf-8',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(headers);w.writerows(rows)

def main():
    (DOC/'territorial-registry.json').write_text(json.dumps(reconstruction.registry(),ensure_ascii=False,indent=2)+'\n')
    with tempfile.TemporaryDirectory() as d:
        p=Path(d);game=synthetic(p);out=p/'combined';integrate.stage('American_Destiny_2.4_IP1_EN_Experimental',game,out,['war','law','estate'],fixture=True);root=out/integrate.MOD
        registry.DOC=DOC # do not alter historical G12 receipts
        effects=registry.assignments(root);registry.compare();registry.stress(effects)
        data=[]
        for kind,file,field in [('reform','common/government_reforms/ad_v2.txt','modifiers'),('estate','common/estate_privileges/ad_g10.txt','benefits')]:
            for n in parse((root/file).read_text()).children():
                rule=' '.join(dev for dev in [registry.flatten(g) for g in n.children() if g.key in ('potential','trigger','is_valid','can_select','can_revoke','land_share','max_absolutism','loyalty','influence')]);
                for item in n.first(field).children():data.append([kind,n.key,item.key,item.value,rule,'optional; one reform per tier or native estate slots; no automatic stacking'])
        table('institutions.csv',['layer','id','modifier','value','guard','compatibility'],data)
        # Existing images only: bind every added event to a previously registered texture.
        with (ROOT/'v24/visual.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.reader(f))
        header=rows[0];bindings={r[2]:r[3] for r in rows[1:]};pairs={(r[0],r[1]) for r in rows[1:]}
        for pth in sorted((root/'events').glob('*.txt')):
            for n in parse(pth.read_text(encoding='utf-8-sig')).children('country_event'):
                ident=n.scalar('id');pic=n.scalar('picture')
                if ident and pic in bindings and ('event',ident) not in pairs:
                    rows.append(['event',ident,pic,bindings[pic]]);pairs.add(('event',ident))
        table('visual.csv',header,rows[1:]);print('institution rows',len(data),'visual bindings',len(rows)-1)
if __name__=='__main__':main()
