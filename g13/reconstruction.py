"""Restrict regional spending to new returned districts; keep G12's automatic receipts."""
import json
from context import *
from union import REGIONS,holds,marked,any_of
from common12 import guard,province
from recovery import timed

def registry():
    states=json.loads((ROOT/'data/state-anchors-v03.json').read_text())['states']
    pick={'SC','MS','FL','AL','GA','LA','TX','VA','AR','TN','NC'};rows=[];used=set()
    for row in states:
        if row['postal'] not in pick:continue
        ids=row['anchor_ids'];active=list(REGIONS.get(row['postal'].lower(),()))
        if active and set(active)!=set(ids):raise ValueError('active fixture drift')
        if used&set(active):raise ValueError('active duplicate district')
        used.update(active)
        rows.append({'state':row['postal'],'name':row['name'],'candidate_anchors':ids,'active_districts':active,'enabled':bool(active),'gate':'registered state; owned, controlled USA core city; not capital; no third-party annexation; real engine acceptance required for expansion'})
    assert len(rows)==11 and len(used)==5
    return {'schema':1,'scope':'five districts only; inactive anchors are unapproved planning data','states':rows}

def patch(root):
    t=root/'common/scripted_triggers/ad_12.txt';e=root/'common/scripted_effects/ad_12.txt';s=t.read_text();a=e.read_text()
    needs='OR = { has_province_modifier = ad_g11_ruin has_province_modifier = ad_g11_devolution }'
    for state,ids in REGIONS.items():
        k='works_'+state;old=flag('ad_12_'+k);old_no=no(old)
        x,y=block(s,'ad_12_can_'+k);b=s[x:y];assert b.count(old_no)==1
        b=b.replace(old_no,'')
        for p in ids:
            prior=holds(p)+' '+marked(p)+' '+province(p,needs)
            changed=prior+' '+no(flag('ad_13_works_'+str(p)))
            assert b.count(prior)==1
            b=b.replace(prior,changed)
        s=s[:x]+b+s[y:]
        x,y=block(a,'ad_12_do_'+k);b=a[x:y];setold='set_country_flag = ad_12_'+k+' '
        assert b.count(setold)==1;b=b.replace(setold,'')
        for p in ids:
            prior=holds(p)+' '+marked(p)+' '+province(p,needs);receipt='ad_13_works_'+str(p)
            assert b.count(prior)==1;b=b.replace(prior,prior+' '+no(flag(receipt)))
            oldeffect=province(p,'remove_province_modifier = ad_g11_ruin remove_province_modifier = ad_g11_devolution '+timed('garrison',365))
            assert b.count(oldeffect)==1;b=b.replace(oldeffect,'set_country_flag = '+receipt+' '+oldeffect)
        a=a[:x]+b+a[y:]
    # Do not mark withdrawal completed just because its event opened. Recheck the whole
    # live gate at the final choice (late return or renewed damage can invalidate it).
    x,y=block(a,'ad_12_do_withdraw');b=a[x:y];token='set_country_flag = ad_g11_withdrawn '
    assert b.count(token)==1;b=b.replace(token,'');a=a[:x]+b+a[y:]
    p=root/'events/ad_g11.txt';raw=p.read_text();hit=raw.index('id = american_destiny.5111');start=raw.rfind('country_event = {',0,hit);end=raw.index('\n}',hit);page=raw[start:end];old=flag('ad_g11_withdrawn');new='ad_12_can_withdraw = yes';assert page.count(old)==4
    page=page.replace(old,new);assert page.count('set_country_flag = ad_g11_e5111_done')==3
    page=page.replace('set_country_flag = ad_g11_e5111_done','set_country_flag = ad_g11_withdrawn set_country_flag = ad_g11_e5111_done')
    # A no-op close option remains reachable when no paid response is safe.
    page+='\n option = { name = ad_12_close }'
    p.write_text(raw[:start]+page+raw[end:]);t.write_text(s,encoding='ascii');e.write_text(a,encoding='ascii')
