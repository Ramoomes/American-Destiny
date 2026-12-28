"""Keep the G10 projection and all payment contracts. Select G11 assets locally."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0,str(ROOT))
from g10.panel import (ASSETS,loc,HOUSE,RIFT,FED,REP,LAWS,flag,no,exact,ENTRY,
                       LEDGER,CRISIS,DONE,CONV,panel as original)

def panel(x=535,y=64):
    gui,rules,gfx,rows,layout=original(x,y)
    rows['ad_g10_title_label']=('Congress of the Union','Конгресс Союза')
    # Native bitmap fonts resolve through the active playset (including GEKS).
    return gui,rules,gfx,rows,layout
