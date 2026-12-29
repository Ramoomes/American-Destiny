"""Guard previously native-only G09 actions at execution; unchanged costs and effects."""
from context import *
from dev2 import SECTORS,CULTURES
import re

def actions(files):
    extra={}
    for k in SECTORS:
        extra['cancel_'+k]=('decisions/ad_institutions.txt','ad_exp_company_'+k+'_cancel')
        extra['scale_'+k]=('decisions/ad_21.txt','ad_21_scale_'+k)
    extra.update({'slots_2':('decisions/ad_institutions.txt','ad_exp_unlock_slots_2'),'slots_3':('decisions/ad_institutions.txt','ad_exp_unlock_slots_3'),'export_credit':('decisions/ad_v2_credit.txt','ad_v2_export_credit')})
    for k in CULTURES:extra['petition_'+k]=('decisions/ad_21.txt','ad_21_petition_'+k)
    return {k:v for k,v in extra.items() if v[0] in files}

def apply(files):
    ledger={};triggers=[];effects=[]
    for k,(path,name) in actions(files).items():
        script=files[path].decode();a,b=block(script,name);d=script[a:b];potential,allow,reward=(body(d,x) for x in ('potential','allow','effect'))
        if 'tag = USA' not in potential or 'ai = no' not in potential:raise ValueError('unexpected action scope '+k)
        gate='ad_13_can_'+k;act='ad_13_do_'+k
        triggers.append(f'{gate} = {{ {potential} {allow} }}');effects.append(f'{act} = {{ if = {{ limit = {{ {gate} = yes }} {reward} }} }}')
        x,y=block(d,'effect');d=d[:x]+f' {act} = yes '+d[y:];files[path]=(script[:a]+d+script[b:]).encode();ledger[k]={'path':path,'decision':name,'potential':potential,'allow':allow,'effect':reward}
    files['common/scripted_triggers/ad_13_actions.txt']=('\n'.join(triggers)+'\n').encode('ascii');files['common/scripted_effects/ad_13_actions.txt']=('\n'.join(effects)+'\n').encode('ascii')
    # The G09 review event originally checked supplier in option trigger, but not in its effect.
    # Recheck full live opening + choice condition before charging; cancel retains its existing free route.
    path='events/ad_21.txt';s=files[path].decode()
    for i,k in enumerate(SECTORS):
        eid=2400+i # canonical order fur, steel, ford, standard
        hit=re.search(r'(?m)^\s*id = american_destiny\.'+str(eid)+r'\s*$',s);assert hit
        start=s.rfind('country_event = {',0,hit.start());end=s.index('\n}',hit.end());p=s[start:end];event_gate=body(p,'trigger') if p.count('trigger = {')==1 else None
        # event trigger occupies its own line; option trigger is inline. Match exact canonical names.
        match=re.search(r'(?m)^    trigger = \{ (.*) \}\s*$',p);assert match
        event_gate=match[1];m=re.search(r'(?m)^    option = \{ name = ad_21_e'+str(eid)+r'_o0 trigger = \{ (.*) \} if = \{ limit = \{ (.*?) \} (.*) \} \}$',p);assert m
        option_gate,old_guard,result=m.groups();assert old_guard=='treasury = 70 has_country_modifier = ad_exp_company_'+k
        new_guard='tag = USA ai = no '+event_gate+' '+option_gate
        p=p[:m.start(2)]+new_guard+p[m.end(2):]
        # Guard cancellation against obsolete player/tag; no extra charge or new flag.
        old='if = { limit = { has_country_modifier = ad_exp_company_'+k+' } remove_country_modifier';new='if = { limit = { tag = USA ai = no has_country_modifier = ad_exp_company_'+k+' } remove_country_modifier'
        assert p.count(old)==1;p=p.replace(old,new);s=s[:start]+p+s[end:]
    files[path]=s.encode('ascii');return ledger
