"""Run from repository root. Optional mission leaves, anchored in v1.0 and v1.1."""
import json
from pathlib import Path

def data(name):
    return json.loads(Path('data/'+name+'.json').read_text(encoding='utf8'))

class Content:
    def __init__(self):
        self.loc = {}
        self.layout = {}
        self.mods = {}
        self.nodes = {}
        self.decisions = {}
        self.events = {}

    def label(self,key,en,ru):
        assert key not in self.loc and en and ru and '"' not in en+ru
        self.loc[key]=(en,ru)

    def modifier(self,key,body,en,ru):
        self.label(key,en,ru)
        self.mods[key]=body

    def mission(self,key,parents,trigger,effect,cost,title,desc):
        self.label(key+'_title',*title)
        self.label(key+'_desc',*desc)
        import re
        minimum=max([cost]+[int(n) for n in re.findall('treasury = ([0-9]+)',trigger)])
        trigger=re.sub('treasury = [0-9]+ ','',trigger)
        self.nodes[key]=f'''    {key} = {{
        icon = mission_assemble_an_army
        position = {54+len(self.nodes)}
        required_missions = {{ {' '.join(parents)} }}
        trigger = {{
            tag = USA treasury = {minimum}
            {trigger}
        }}
        effect = {{
            if = {{
                limit = {{ tag = USA treasury = {cost} NOT = {{ has_country_flag = {key}_rewarded }} }}
                set_country_flag = {key}_rewarded
                add_treasury = -{cost}
                {effect}
            }}
        }}
    }}'''

def finance(c):
    # 2026-12-26, reference syntax only, no redistributed game code:
    # https://github.com/vawser/EU4-Documentation/{effects,modifiers,triggers}.txt
    # Not pinned to 1.37.5. interest -0.25 points withheld pending floor test.
    c.modifier('ad_fiscal_window','inflation_reduction = 0.05','Treasury supervision','Надзор казначейства')
    c.modifier('ad_broker_network','province_trade_power_modifier = 0.15','Brokers of Manhattan','Брокеры Манхэттена')
    c.modifier('ad_mine_circuit','local_unrest = -1','Mining courts','Горные суды')
    window='NOT = { has_country_modifier = ad_fiscal_window }'
    relief='add_country_modifier = { name = ad_fiscal_window duration = 1825 }'
    ca=next(x['anchor_ids'] for x in data('state-anchors-v03')['states'] if x['postal']=='CA')
    gold='owned_by = ROOT is_core = ROOT trade_goods = gold is_city = yes'
    candidates=' '.join(f'{p} = {{ {gold} }}' for p in ca)
    # First eligible core only. Production efficiency is not a gold income bonus.
    courts='\n                '.join(('if' if i==0 else 'else_if')+f' = {{ limit = {{ {p} = {{ {gold} }} }} {p} = {{ add_province_modifier = {{ name = ad_mine_circuit duration = 1825 }} }} }}' for i,p in enumerate(ca))
    specs={
      'federal_revenue':('treasury = 200 NOT = { num_of_loans = 3 } '+window,relief,
        'Fund a revenue service for 100 ducats. Its five-year supervision period is shared with bank reserves.',
        'Выделить 100 дукатов на сбор федеральных доходов. Пять лет надзора исключают одновременную программу банковских резервов.'),
      'buttonwood_exchange':('owns_core_province = 965 965 = { province_has_center_of_trade_of_level = 1 OR = { has_building = marketplace has_building = trade_depot has_building = stock_exchange } }',
        '965 = { add_province_modifier = { name = ad_broker_network duration = 3650 } }',
        'Pay 100 ducats to organise securities trading at the Manhattan market for ten years.',
        'Вложить 100 дукатов в торговлю ценными бумагами на Манхэттене. Местный эффект действует десять лет.'),
      'california_prospecting':('OR = { '+candidates+' }',courts,
        'Spend 150 ducats to settle competing claims in one Californian gold town. No new deposits are created.',
        'За 150 дукатов учредить суд по спорам о приисках в одном золотодобывающем городе Калифорнии.'),
      'bank_reserves':('treasury = 500 stability = 1 NOT = { num_of_loans = 2 } '+window,relief,
        'Commit 150 ducats to reserves after the revenue programme expires, or establish reserves first.',
        'Направить 150 дукатов в резервы до программы федеральных доходов или после завершения надзора.'),
      'federal_administration':('total_development = 1000 stability = 2 treasury = 500','add_adm_power = 40',
        'Spend 250 ducats to train federal administrators. A single grant of administrative power replaces permanent capacity in this trial.',
        'Потратить 250 дукатов на подготовку чиновников. В этой сборке награда ограничена разовыми очками управления.')}
    for m in data('mission-expansion-v10')['missions']:
        k=m['id'].removeprefix('ad_ext_')
        if k in specs:
            trigger,effect,en,ru=specs[k]
            c.mission(m['id'],m['prerequisites'],trigger,effect,m['treasury_cost'],(m['title']['en'],m['title']['ru']),(en,ru))
    assert len(c.nodes)==5

if __name__=='__main__':
    c=Content()
    finance(c)
    for key,s in c.nodes.items():
        assert s.count('{')==s.count('}') and s.count('add_treasury')==1
        assert ('has_country_modifier = ad_fiscal_window' in s)==('name = ad_fiscal_window' in s)
    assert len(c.loc)==13 and sum('name = ad_fiscal_window' in s for s in c.nodes.values())==2
    print(*c.nodes)

def decision(c,key,title,desc,potential,allow,effect):
    c.label(key+'_title',*title)
    c.label(key+'_desc',*desc)
    c.decisions[key]=f'''    {key} = {{
        potential = {{ tag = USA ai = no NOT = {{ has_country_flag = {key}_done }} {potential} }}
        allow = {{ is_at_war = no {allow} }}
        effect = {{
            set_country_flag = {key}_done
            {effect}
        }}
        ai_will_do = {{ factor = 0 }}
    }}'''

def event(c,num,title,desc,options):
    key=f'ad_lab_{num}'
    eid=f'american_destiny.{num}'
    c.label(key+'_title',*title)
    c.label(key+'_desc',*desc)
    lines=[]
    for i,(en,ru,body) in enumerate(options):
        c.label(key+f'_opt{i}',en,ru)
        lines.append(f'    option = {{ name = {key}_opt{i} {body} }}')
    c.events[eid]=f'''country_event = {{
    id = {eid}
    title = {key}_title
    desc = {key}_desc
    is_triggered_only = yes
'''+'\n'.join(lines)+'\n}'
    return 'country_event = { id = '+eid+' }'
