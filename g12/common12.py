"""G12 works only on the isolated G11 private copy and never imports its GUI."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'g11'))
import panel
from panel import flag,no,ENTRY,RIFT,CONV,DONE,CRISIS,LEDGER,loc
from domain import block,body
from union import IDS,REGIONS,START,SPLIT,OPEN,RECOVER,READY,marked,holds,any_of
from verify import parse,T,E
from native import write
from stage import stage,PINS,MOD

def guard(cond,act):
    return 'if = { limit = { '+cond+' } '+act+' }'
def event(n):
    return 'country_event = { id = american_destiny.'+str(n)+' }'
def mod(k,days):
    return f'add_country_modifier = {{ name = ad_12_{k} duration = {days} }}'
def province(p,act):
    return f'{p} = {{ {act} }}'
def patchgate(root,key,expr):
    tx=LEDGER[key]
    for rel,k in [(T,'ad_24_can_'+key),(tx['path'],tx['decision'])]:
        p=root/rel
        raw=p.read_text()
        a,b=block(raw,k)
        if rel!=T:a+=block(raw[a:b],'allow')[0]
        p.write_text(raw[:a]+' '+expr+' '+raw[a:])
