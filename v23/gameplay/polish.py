"""Checked v2.3 gameplay overlay. Source payload keys are relative to the mod root.
No changes to v2.2 archives. Any unexpected source shape stops the build."""
import json, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
MISSION="missions/ad_v2.txt"
BLOCK=re.compile(r"(?ms)^    (ad_\w+) = \{.*?^    \}")
SERIES=re.compile(r"(?ms)^(ad_v2_series_\d+) = \{.*?^\}$")
def one(text,old,new):
    if text.count(old)!=1:raise ValueError("v2.3 anchor not unique: "+repr(old))
    return text.replace(old,new,1)
def blocks(text):
    pairs=[(m[1],m[0]) for m in BLOCK.finditer(text)]
    if len(dict(pairs))!=len(pairs):raise ValueError("duplicate block")
    return dict(pairs)
def parse_missions(text):
    out={}
    for ser in SERIES.finditer(text):
        slot=int(re.search(r"(?m)^    slot = (\d+)",ser[0])[1])
        branch="CN" if ser[1].endswith("_0") else "USA"
        for k,v in blocks(ser[0]).items():
            if k in out:raise ValueError(k)
            out[k]=dict(branch=branch,slot=slot,row=int(re.search(r"position = (\d+)",v)[1]),
                        requires=re.search(r"required_missions = \{([^}]*)\}",v)[1].split(),text=v)
    if len(out)!=78 or sum(v["branch"]=="USA" for v in out.values())!=68:raise ValueError("unexpected base tree")
    return out
def body(k,mission):
    """Addition after the once-only flag INSIDE the guarded mission effect, not at the outer level."""
    m="set_country_flag = "+k+"_rewarded"
    if f"NOT = {{ has_country_flag = {k}_rewarded }}" not in mission:raise ValueError("unprotected reward "+k)
    extra=ONE_SHOTS.get(k)
    if extra:mission=one(mission,m,m+"\n                "+extra)
    for old,new in MISSION_REPLACE.get(k,[]):mission=one(mission,old,new)
    return mission

def city(cond,effect):
    eligible="is_core = ROOT is_city = yes "+cond
    return "if = { limit = { any_owned_province = { "+eligible+" } } random_owned_province = { limit = { "+eligible+" } "+effect+" } } else = { add_adm_power = 15 }"
def core(province,effect):
    return f"if = {{ limit = {{ owns_core_province = {province} }} {province} = {{ {effect} }} }}"
# A province gain is paid once, not monthly or to every matching province.
ONE_SHOTS={
    "ad_patent_system":"add_dip_power = 20",
    "ad_early_industry":"add_adm_power = 25",
    "ad_global_markets":"add_dip_power = 30",
    "ad_colonial_charter":"add_adm_power = 10",
    "ad_ext_harbour_defences":"add_navy_tradition = 3",
    "ad_republic_defence":"add_mil_power = 20",
    "ad_ext_federal_revenue":"add_adm_power = 20",
    "ad_ext_buttonwood_exchange":core(965,"add_base_production = 1"),
    "ad_recognition":"add_dip_power = 20",
    "ad_ext_valley_forge":"add_army_tradition = 5",
    "ad_federal_laws":"add_adm_power = 25",
    "ad_ext_erie_link":core(964,"add_base_production = 1"),
    "ad_western_expeditions":"add_dip_power = 25",
    "ad_public_education":city("has_building = university","add_base_tax = 1"),
    "ad_hemisphere_policy":"add_dip_power = 30",
    "ad_ext_industrial_standards":city("OR = { has_building = workshop has_building = counting_house }","add_base_production = 1"),
    "ad_reconstruction":"add_adm_power = 35",
    "ad_ext_land_grant_colleges":city("has_building = university","add_base_production = 1"),
    "ad_blue_water_fleet":"add_navy_tradition = 8",
    "ad_financial_resilience":"add_inflation = -1",
    "ad_ext_federal_administration":"add_adm_power = 50",
    "ad_research_network":"add_dip_power = 35",
    "ad_global_competition":"add_prestige = 10"
}
MISSION_REPLACE={
    "ad_patent_system":[("name = ad_v2_invent duration = 1825","name = ad_v2_invent duration = 3650")],
    "ad_global_markets":[("name = ad_v2_world duration = 3650","name = ad_v2_world duration = -1")],
    "ad_ext_freedom_of_conscience":[("name = ad_ext_freedom_of_conscience_bonus duration = 730","name = ad_ext_freedom_of_conscience_bonus duration = 1825")],
    "ad_civil_rights":[("name = ad_v2_courts duration = 1825","name = ad_v2_courts duration = 3650")],
    "ad_gold_and_settlement":[("add_base_production = 1","add_base_production = 2")],
    "ad_ext_oregon_boundary":[("872 = { add_province_modifier = { name = ad_v2_oregon duration = 7300 } }",core(872,"add_base_tax = 1 add_province_modifier = { name = ad_v2_oregon duration = 7300 }"))],
    "ad_ext_louisiana_agreement":[("893 = { add_province_modifier = { name = ad_v2_delta duration = 7300 } }",core(893,"add_base_production = 1 add_province_modifier = { name = ad_v2_delta duration = 7300 }"))]
}
# Unique changed IDs, not generic modifiers reused by multiple branches.
MOD_CHANGES={
    # Two ten-year constitutional policies retain their old benefit but take a smaller cost.
    "ad_v2_customs":("global_tax_modifier = 0.05 stability_cost_modifier = 0.05","global_tax_modifier = 0.05 stability_cost_modifier = 0.03"),
    "ad_v2_deputies":("global_unrest = -0.15 global_tax_modifier = -0.03","global_unrest = -0.15 global_tax_modifier = -0.02"),
    # The only favorable peak increases. Both late gates remain unchanged.
    "ad_v2_union":("governing_capacity = 25","governing_capacity = 60"),
    "ad_v2_power":("prestige = 0.5","prestige = 0.5 diplomatic_reputation = 0.5"),
}
# The existing 10-year policy and recurring modifier magnitude are NOT globally strengthened.
# Both .31 and .32 are delivered only by the one-shot reward of one specific mission.
EVENT_OPTIONS={"ad_lab_31_opt0":"add_adm_power = 25","ad_lab_31_opt1":"add_dip_power = 25",
               "ad_lab_32_opt0":"add_prestige = 5","ad_lab_32_opt1":"add_dip_power = 20"}
# Pay once at the existing gated decision; keep nominal price and timed effect unchanged.
DEC_ONCE={"ad_v2_mint":"add_inflation = -0.5","ad_v2_land":"add_adm_power = 20",
          "ad_v2_atlantic":"add_dip_power = 25","ad_v2_interior":"add_adm_power = 25",
          "ad_v2_west":"add_mil_power = 25"}
NOTES=json.loads((HERE/'notes.json').read_text(encoding='utf-8'))
def tip(k):return "custom_tooltip = ad_v23_note_"+k
# key: (expected one-shot flag, visible effect, feedback key)
DECISIONS={
 'ad_v12_college_fund':('ad_v12_college_funded','add_adm_power = 15','college'),
 'ad_v12_conscience_act':('ad_v12_conscience_act','add_prestige = 3','conscience'),
 'ad_v12_federalist_program':('ad_v12_federalist_program','','federalists'),
 'ad_v12_republican_program':('ad_v12_republican_program','','republicans'),
 'ad_v12_excise_settlement':('ad_v12_excise_settlement','','excise'),
 'ad_g2_federal_act':('ad_g2_federal_act_done','','federal_act'),
 'ad_v04_expedition_fund':('ad_v04_expedition_funded','','expedition'),
 'ad_v04_frontier_settlement':('ad_v04_settlement_supported',core(948,'add_base_production = 1'),'settlement'),
 'ad_v04_emancipation':('ad_v04_emancipation_act','','emancipation'),
 'ad_v04_reconstruction':('ad_v04_reconstruction_started','','reconstruction'),
 'ad_v04_rights':('ad_v04_rights_act','','rights'),
}
def transform(files,edition,lang):
    """In-place, returns files. Apply before optional graphics remapping and packaging.
    Polish notes must be merged into EN/RU localisation by the packaging pipeline."""
    base=files[MISSION].decode('utf-8');parsed=parse_missions(base)
    layout=json.loads((HERE/'layout.json').read_text(encoding='utf-8'))
    if set(layout)!={k for k in parsed if parsed[k]['branch']=='USA'}:raise ValueError("layout mismatch")
    def format_series(match):
        name,old=match[1],match[0];blk=BLOCK.search(old);start=old[:blk.start()]
        # Fail closed on any interleaved series-level script; never silently discard it.
        rest=BLOCK.sub('',old[blk.start():]); 
        if rest.strip()!='}':raise ValueError("non-mission series content: "+name)
        if name.endswith('_0'):
            candidates=[(m['row'],k,m) for k,m in parsed.items() if m['branch']=='CN']
        else:
            slot=int(re.search(r"(?m)^    slot = (\d+)",start)[1])
            candidates=[(v['row'],k,parsed[k]) for k,v in layout.items() if v['slot']==slot]
        fragments=[]
        for row,k,m in sorted(candidates):
            b=body(k,m['text'])
            if k in layout:
                b=re.sub(r"(?m)^        position = \d+$","        position = "+str(row),b,count=1)
                b=re.sub(r"(?m)^        required_missions = \{[^}]*\}$","        required_missions = { "+" ".join(layout[k]['requires'])+" }",b,count=1)
            fragments.append(b)
        return start+'\n'.join(fragments)+'\n}'
    files[MISSION]=SERIES.sub(format_series,base).encode()
    path='common/event_modifiers/ad_v2.txt';s=files[path].decode()
    for k,(a,b) in MOD_CHANGES.items():s=one(s,f'{k} = {{ {a} }}\n',f'{k} = {{ {b} }}\n')
    files[path]=s.encode()
    path='events/ad_lab.txt';s=files[path].decode()
    for opt,delta in EVENT_OPTIONS.items():
        target='option = { name = '+opt+' add_country_modifier'
        s=one(s,target,'option = { name = '+opt+' '+delta+' add_country_modifier')
    files[path]=s.encode()
    changed=set()
    for path in tuple(files):
        if not path.startswith('decisions/') or not path.endswith('.txt'):continue
        s=files[path].decode()
        def update(m):
            k=m[1];b=m[0]
            if k in DEC_ONCE:
                if k in changed or f'NOT = {{ has_country_flag = {k}_done }}' not in b:raise ValueError(k)
                changed.add(k)
                flag='set_country_flag = '+k+'_done'
                return one(b,flag,flag+' '+DEC_ONCE[k])
            if k not in DECISIONS:return b
            flag,eff,note=DECISIONS[k]
            if k in changed or f'NOT = {{ has_country_flag = {flag} }}' not in b or 'ad_v23_note_'+note not in NOTES:raise ValueError(k)
            changed.add(k); anchor='set_country_flag = '+flag
            return one(b,anchor,anchor+' '+(eff+' ' if eff else '')+tip(note))
        ns=BLOCK.sub(update,s)
        if ns!=s:files[path]=ns.encode()
    if changed!=set(DECISIONS)|set(DEC_ONCE):raise ValueError((set(DECISIONS)|set(DEC_ONCE))-changed)
    return files
apply=transform
