"""python v2/build.py [--safe]"""
from pathlib import Path
import re,sys,zipfile
from tree import generate,layout
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'tools'))
from ad_geks_codec import mapping,convert
BASE=HERE/'base'
SAFE='--safe' in sys.argv
def read(p): return p.read_bytes().decode('utf-8-sig')
def loc(folder):
    result={}
    for p in sorted(folder.glob('*.yml')):
        for key,value in re.findall(r'^\s*([\w.-]+):\d*\s+"(.*)"',read(p),re.M):
            assert key not in result,key
            result[key]=value
    return result
en,ru=loc(BASE/'localisation'),loc(HERE/'russian')
assert en.keys()==ru.keys() and len(en)==867
def label(key,a,b): en[key],ru[key]=a,b
files={str(p.relative_to(BASE)):read(p) for p in BASE.rglob('*.txt') if p.parent.name!='missions'}
mods={}
def bonus(key,stat,days=1825,scope=None):
    mods[key]=stat
    if scope: return f'{scope} = {{ add_province_modifier = {{ name = {key} duration = {days} }} }}'
    return f'add_country_modifier = {{ name = {key} duration = {days} }}'
def count(n,condition):
    return f'num_of_owned_provinces_with = {{ value = {n} is_city = yes is_core = ROOT {condition} }}'
market='OR = { has_building = marketplace has_building = trade_depot has_building = stock_exchange }'
work='OR = { has_building = workshop has_building = counting_house }'
diverse='NOT = { culture = ROOT }'
def gate(code):
    fixed=dict(peace='is_at_war = no NOT = { war_exhaustion = 3 }',stable='stability = 1 NOT = { num_of_rebel_controlled_provinces = 1 }',act='has_country_flag = ad_g2_federal_act_done',debt='NOT = { num_of_loans = 2 }',inflation='NOT = { inflation = 4 }',diverse=count(2,diverse))
    if code in fixed:return fixed[code]
    kind,n=re.fullmatch(r'([a-z]+)(\d+)',code).groups()
    if kind in ('army','navy'):return kind+'_size_percentage = '+str(int(n)/100)
    if kind in ('light','prestige'):return ('num_of_light_ship' if kind=='light' else kind)+' = '+n
    return count(n,dict(ports='has_port = yes',town='development = 10',core='continent = north_america',work=work,market=market,barracks='OR = { has_building = barracks has_building = training_fields }')[kind])
stats=dict(tax='global_tax_modifier = 0.04',schools='advisor_cost = -0.04',trade='trade_efficiency = 0.03',roads='movement_speed = 0.04',voice='global_unrest = -0.4',drill='army_tradition = 0.3',supply='land_maintenance_modifier = -0.04',credit='interest = -0.25',council='stability_cost_modifier = -0.06',courts='global_autonomy = -0.02',invent='production_efficiency = 0.04',envoys='improve_relation_modifier = 0.08',yards='ship_cost = -0.05',mill='build_cost = -0.04',charter='trade_steering = 0.05',survey='global_colonial_growth = 10',welcome='global_settler_increase = 10',culture='culture_conversion_cost = -0.05',freedom='global_unrest = -0.5',repair='build_time = -0.1',science='technology_cost = -0.025',reserve='manpower_recovery_speed = 0.05',sea='navy_tradition = 0.4',link='trade_range_modifier = 0.1',world='global_trade_power = 0.04',union='governing_capacity = 25',treaty='diplomatic_reputation = 1',power='yearly_prestige = 0.5')
stats.update(welcome='global_tax_modifier = 0.03',culture='num_accepted_cultures = 1',power='prestige = 0.5',link='trade_steering = 0.06')
local=dict(district=('capital_scope','local_tax_modifier = 0.15 local_development_cost = -0.05'),delta=('893','province_trade_power_modifier = 0.2'),florida=('926','local_defensiveness = 0.15'),oregon=('872','local_production_efficiency = 0.15'))
orders={int(n):(g,b,a,r) for n,g,b,a,r in (l.split('|') for l in read(HERE/'mandates.txt').splitlines())}
assert orders.keys()==layout().keys()
source='\n'.join(read(p) for p in sorted((BASE/'missions').glob('*.txt')))
names=['']+re.findall(r'^    (ad_\w+) = \{',source,re.M)
reform='OR = { has_reform = american_republic has_reform = federal_republic }'
def edit(i,s):
    key=names[i]
    g,b,a,r=orders[i]
    label(key+'_desc',a,r)
    s=s.replace(reform,'government = republic').replace('duration = -1','duration = 3650')
    s=s.replace('        trigger = {','        trigger = {\n            '+gate(g),1)
    if i==33 or i==76:
        s=s.replace('        trigger = {','        provinces_to_highlight = { owned_by = ROOT is_core = ROOT '+diverse+' }\n        trigger = {')
    if b!='keep':
        name='ad_v2_'+b
        if b=='convention': reward='country_event = { id = american_destiny.1 }'
        elif b=='west':
            reward='random_owned_province = { limit = { is_core = ROOT is_city = yes development = 10 OR = { area = california_area area = northern_california_area area = oregon_area area = salish_sea_area } } add_base_production = 1 }'
        else:
            if b in local:
                scope,stat=local[b]
                reward=bonus(name,stat,7300,scope)
            else: reward=bonus(name,stats[b],-1 if b in ('union','power') else 3650 if b in ('world','culture','link') else 1825)
            if name not in en:label(name,en[key+'_title'],ru[key+'_title'])
        marker='set_country_flag = '+key+'_rewarded'
        before,after=s.split(marker)
        cost=re.findall(r'add_treasury = -\d+',after)
        s=before+marker+'\n                '+' '.join(cost+[reward])+'\n            }\n        }\n'
    assert s.count('{')==s.count('}') and s.count(key+'_rewarded')==2,key
    return s
files['missions/ad_v2.txt']=generate(source,edit)
files['decisions/ad_g2_decisions.txt']=files['decisions/ad_g2_decisions.txt'].replace(reform,'government = republic')
files['decisions/ad_refresh.txt']=read(HERE/'refresh.txt')
label('ad_v2_refresh_title','Recall the mission assembly','Обновить дерево миссий США')
label('ad_v2_refresh_desc','Use once only if the American tree is missing after formation.','Используйте один раз, если после образования США дерево не сменилось.')
# MODULES
import domestic
domestic.apply(files,label,en,ru,bonus,count,market,work,diverse)
import foreign
foreign.apply(files,label,SAFE)
import credit
if not SAFE:credit.apply(files,label)
import guidance
guidance.apply(files,label,names,SAFE)
import continuity
continuity.apply(files,label,names,bonus,count)
files['common/event_modifiers/ad_v2.txt']=''.join(f'{k} = {{ {v} }}\n' for k,v in mods.items())
import budget
budget.tune(files)
label('ad_g2_virginia_pilot_title','Chesapeake county compact','Договор округов Чесапика')
label('ad_g2_virginia_pilot_desc','Coordinate local courts across the five listed districts for one year.','Согласуйте работу местных судов пяти указанных округов на год.')
label('ad_v2_treasury_reform','Treasury-led federation','Федерация казначейства')
label('ad_v2_treasury_reform_desc','Congress directs federal collectors. Revenue rises but disputes over assessments make stability harder to restore. Requires the Federalist programme.','Конгресс управляет сбором налогов. Доходы растут, но налоговые споры затрудняют восстановление стабильности. Нужна программа федералистов.')
label('ad_v2_county_reform','County conventions','Съезды округов')
label('ad_v2_county_reform_desc','Local assemblies keep part of the revenue and provide mediators for the diplomatic service. Requires the Republican programme.','Местные собрания сохраняют часть доходов и направляют посредников на дипломатическую службу. Нужна программа республиканцев.')
import art
assets=art.bind(files,sys.argv[sys.argv.index('--art')+1] if '--art' in sys.argv else None)
def package(lang,strings):
    assert en.keys()==ru.keys()
    for path,s in files.items():
        assert s.count('{')==s.count('}'),path
    text='l_english:\n'+''.join(f' {k}:0 "{v}"\n' for k,v in sorted(strings.items()))
    if lang=='RU':
        encoded=convert(text,mapping(),'encode')
        assert convert(encoded,mapping(),'decode')==text
        text=encoded
    name='American_Destiny_2.0_'+lang+('_GEKS' if lang=='RU' else '')+('_Safe' if SAFE else '_Experimental')
    mod='american_destiny_v2'
    descriptor=f'name="American Destiny 2.0 EXP {lang}"\nversion="2.0-exp"\nsupported_version="1.37.5"\n'
    payload={mod+'/'+p:s.encode() for p,s in files.items()}
    payload.update({mod+'/'+p:data for p,data in assets.items()})
    payload[mod+'/descriptor.mod']=descriptor.encode()
    payload[mod+'.mod']=(descriptor+f'path="mod/{mod}"\n').encode()
    payload[mod+'/localisation/ad_v2_l_english.yml']=text.encode('utf-8-sig')
    payload['install.py']=(HERE/'install.py').read_bytes()
    if (HERE/'README.md').exists():payload['README.md']=(HERE/'README.md').read_bytes()
    target=HERE.parent/'dist'
    target.mkdir(exist_ok=True)
    with zipfile.ZipFile(target/(name+'.zip'),'w') as z:
        for p,data in sorted(payload.items()):
            z.writestr(zipfile.ZipInfo(name+'/'+p),data,compress_type=zipfile.ZIP_DEFLATED)
    print(name,len(strings),len(payload))
if __name__=='__main__':
    package('EN',en)
    package('RU',ru)
