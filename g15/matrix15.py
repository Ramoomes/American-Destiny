"""Publish no game bytes. The handler column is the sole owner of each debit."""
from stage15 import *
from collections import Counter
def matrix():
    p=Panel(set(FULL))
    rows=[]
    for k,host,page,x,y,visible,gate,body,cost,tip,label,event_id in p.matrix:
        scope='ROOT province, FROM USA, owner' if host=='province_window' else 'ROOT = FROM = USA'
        rows.append([k,host,page,x,y,scope,visible,gate,body,cost,tip,*label.split('|'),event_id])
    csvout('UI_IMPLEMENTATION_MATRIX','id host page x y scope potential trigger handler ducats_or_offer tooltip_EN_RU EN RU fallback_event',rows)
    print('bindings',len(rows),'country / province',Counter(r[1] for r in rows),'unique direct effects',len({r[8] for r in rows if '_do_' in r[8]}))
    print(Counter(r[2] for r in rows if '_do_' in r[8]).total())
    print('category',Counter(t for t,*_ in p.book.values()))
    data=[]
    for profile in sorted(base.PROFILES):
        data.append([profile,'base','EU4 1.37.5 + archive SHA','other AD','congress','fresh pair'])
    data.extend([
        ['law','Experimental','verified republic tree','other reform hosts','state delegation','omit law'],
        ['estate','Experimental','local estate files','other estate patches','privileges','omit estate'],
        ['war','Experimental','ADS free','south','5 districts','omit war + province'],
        ['south','Experimental','ADS free and eligible register','war','up to 33 districts','replace with war'],
        ['civic','Experimental','P3','Safe','6000','omit civic and GUI'],
        ['foreign','Experimental','credit and P3','Safe','6260–6300','omit foreign and GUI'],
        ['gui','Experimental','civic foreign + exact hosts','other government UI','ad_15_panel','omit gui and province'],
        ['province','Experimental','gui and war or south','other province UI','provinceview/province_window','omit province'],
        ['Full','Experimental',' '.join(FULL),'war','--full','use explicit --layers'],
        ['t1','Experimental','Node 24 + exact source','other trade maps','Chesapeake','omit t1 and rebuild'],
        ['ideas','deferred','owner choice of 2 + 7 + 1','automatic selection','NATIONAL_IDEAS.csv','unchanged']])
    csvout('COMPONENT_MATRIX','name profile requires excludes entry disable',data)
if __name__=='__main__':matrix()
