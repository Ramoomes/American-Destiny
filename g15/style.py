"""Panel geometry in logical pixels. Catalogue hashes apply to unmodified base textures only."""
import csv,hashlib,json,re,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/g15'
ART=ROOT/'g11/art'
TAB='GFX_button_straight_87_32'
STAR='GFX_text_stability'
FRAME='GFX_country_modifier_frame'
META=ROOT/'g15/native.json'
CAT=json.loads(META.read_bytes()) if META.exists() else {}
USED=set(CAT.get('sprites',[]))
BG='GFX_choose_language_bg'
BTN='GFX_button_straight_152_32'
LOCAL='GFX_standard_button_224'
SHIELD='GFX_shield_small'
TABS=['Politics|Политика','Economy|Казна','Lands|Земли','Treaties|Союзы','Society|Общество']
ORIGIN=(580,0)
ROWS=[182,238,294,350]
def art(k):return ART/('ad_g10_'+k+'.dds')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def native(game):
    for k,h in CAT['files'].items():
        if sha(game/k)!=h:raise ValueError('EU4 original mismatch '+k)
def csvout(name,fields,rows):
    with (DOC/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)
