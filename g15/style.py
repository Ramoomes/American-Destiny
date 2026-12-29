"""Panel geometry in logical pixels. Catalogue hashes apply to unmodified base textures only."""
import csv,hashlib,json,re,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/g15'
ART=ROOT/'g11/art'
TAB='GFX_button_straight_87_32'
STAR='GFX_text_stability'
FRAME='GFX_country_modifier_frame'
USED={TAB:'tabs',STAR:'stability',FRAME:'modifier'}
CAT={x['sprite']:x for group in json.loads((ROOT/'tools/eu4-assets/selection.json').read_bytes()) for x in group['cards']}
ASSETS={'board':(480,512),'link':(144,32),'bill':(216,32),**{m+str(i):(216,12) for m in ('rift','house') for i in range(5)}}
TABS=['Politics|Политика','Economy|Казна','Lands|Земли','Treaties|Союзы','Society|Общество']
ORIGIN=(535,45)
ROWS=[191,249,307,365]
def art(k):return ART/('ad_g10_'+k+'.dds')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def native(game):
    for k in USED:
        x=CAT[k]
        if x['source']!='base' or sha(game/x['texture'])!=x['sha256_raw']:raise ValueError('texture mismatch '+k)
        raw=re.sub(rb'#[^\n]*',b'',(game/x['definition']).read_bytes())
        hits=re.findall(rb'\bname\s*=\s*"?'+k.encode()+rb'"?(?=\s|})',raw)
        if len(hits)!=1 or x['texture'].encode().lower() not in raw.lower().replace(b'\\',b'/'):raise ValueError('sprite mismatch '+k)
def csvout(name,fields,rows):
    with (DOC/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)
def inventory():
    entries=[]
    for k,x in CAT.items():
        entries.append([k,USED.get(k,'reference only'),*[x[t] for t in ('source','definition','line','texture','width','height','frames','sha256_raw')]])
    for k,(w,h) in ASSETS.items():
        p=art(k)
        assert struct.unpack_from('<II',p.read_bytes(),12)==(h,w)
        entries.append(['GFX_ad_15_'+k,k,'G11','interface/ad_15.gfx','',p.relative_to(ROOT).as_posix(),w,h,1,sha(p)])
    csvout('ASSET_PROVENANCE','sprite role origin definition line texture width height frames sha256',entries)
if __name__=='__main__':inventory()
