"""Monotone flag projection. No claim that a generated world satisfies territorial gates."""
import re
from tree import layout
def proof(files,names):
    decisions='\n'.join(v for p,v in files.items() if p.startswith('decisions/'))
    ds=dict(re.findall(r'^    (ad_\w+) = \{(.*?)^    \}',decisions,re.M|re.S))
    es={}
    for p,v in files.items():
        if p.startswith('events/'):
            for e in v.split('country_event = {\n    id = ')[1:]:es[e.split()[0]]=e.split('\n}')[0]
    missions=dict(re.findall(r'^    (ad_\w+) = \{(.*?)^    \}',files['missions/ad_v2.txt'],re.S|re.M))
    flags=lambda s:set(re.findall(r'has_country_flag = (ad_\w+)',s))
    triggers=lambda s:flags(re.sub(r'NOT = \{ has_country_flag = \w+ \}','',s))
    def run(colony,party,route):
        got=set()
        done=set()
        def enact(key,event=None,option=None):
            d=ds['ad_'+key]
            pre,effect=d.split('effect =',1)
            if not triggers(pre)<=got:return
            if event:
                assert 'id = '+event+' ' in effect
                body=es[event]
                branch=next(b for b in body.split('option = {')[1:] if 'name = '+option+' ' in b or 'name = '+option+'\n' in b)
                effect+=body.split('option = {')[0]+branch
            got.update(re.findall(r'set_country_flag = (ad_\w+)',effect))
        for _ in range(90):
            before=len(got),len(done)
            if colony:
                for key in ['v12_college_fund','v12_conscience_act']:enact(key)
            else:
                for key in ['g2_federal_act','v12_'+party+'_program','v12_excise_settlement','v09_frontier_investment']:enact(key)
                for k in ds:
                    if k.startswith('ad_v09_anchor_'):enact(k[3:])
                enact('v04_union_convention','ad_lab_v04.3','ad_v04_union_'+route)
                for k in ['v04_union_settlement','v04_emancipation']:enact(k)
                enact('v04_reconstruction','ad_lab_v04.4','ad_v04_reconstruction_finish')
                if 'american_destiny.2111' in es and 'ad_v04_reconstruction_completed' in got:
                    assert 'id = american_destiny.2111 days = 1095' in es['ad_lab_v04.4']
                    for option in es['american_destiny.2111'].split('option = {')[1:]:
                        if triggers(option)<=got:
                            got.update(re.findall(r'set_country_flag = (ad_\w+)',option))
                enact('v04_rights')
                enact('v2_relief','american_destiny.2020','ad_v2_relief_yes')
            for i,(_,_,deps) in layout().items():
                if colony!=(i<=10) or i in done or not set(deps)<=done:continue
                pre,effect=missions[names[i]].split('effect =')
                requires=flags(pre)
                if i==58:requires.remove('ad_v12_'+('federalist' if party=='republican' else 'republican')+'_program')
                if not requires<=got:continue
                if i in (45,47) and sum(g.startswith('ad_v09_anchor_') for g in got)<(3 if i==45 else 20):continue
                got.update(re.findall(r'set_country_flag = (ad_\w+)',effect))
                done.add(i)
            if before==(len(got),len(done)):break
        missing=[names[i] for i in layout() if colony==(i<=10) and i not in done]
        assert not missing,missing
    run(True,None,None)
    for party in ('federalist','republican'):
        for route in ('peace','crisis_choice'):run(False,party,route)
    print('flag projection: CN and both parties x both crisis choices')
