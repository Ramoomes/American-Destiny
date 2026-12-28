"""Use the real republic tiers, three existing estates and the P3 ledger."""
from common12 import *
from panel import HOUSE
from native import institution_data,mods
from options import stats
from balance import samples
import re

def access(key):
    return 'has_reform = '+key

# The original route stays open. Only the political threshold changes.
ROUTES={
 'bond':(HOUSE%3,'AND = { '+HOUSE%2+' OR = { has_reform = ad_v2_treasury_reform has_reform = ad_v2_joint_reform has_reform = ad_g11_customhouse } }'),
 'compact':(no(HOUSE%2),'AND = { '+no(HOUSE%3)+' OR = { has_reform = ad_v2_county_reform has_reform = ad_g10_appointments } }'),
 'mediation':(RIFT%2,'AND = { '+RIFT%1+' has_reform = ad_g10_circuit }'),
 'migration_expand':('development = 20','AND = { development = 15 owner = { has_reform = ad_v2_county_reform } }')}
def reform(key):
    v=stats(key)
    if key=='ad_g11_customhouse':v['global_trade_power']=.10
    return v

# Key, estate, RU, EN, purpose RU/EN, prerequisite, loyalty, influence, absolutism, land, rival, benefits
PRIV=[
 ('county','nobles','Региональные делегации','Regional delegations','Элиты штатов содержат секретарей для договоров и представительства.','State delegations staff treaty missions.',no(HOUSE%3),5,10,-5,0,'muster',dict(diplomatic_upkeep=1,dip_advisor_cost=-.10)),
 ('muster','nobles','Офицеры округов','County officers','Офицерские собрания рекомендуют инструкторов армии.','Officer boards recommend army instructors.',flag('ad_federal_laws_rewarded'),3,8,-3,0,'county',dict(mil_advisor_cost=-.20)),
 ('archives','nobles','Реестры землемеров','Survey registers','Землемеры получают участки за составление реестров новых поселений.','Surveyors receive land for recording new settlements.',flag('ad_western_expeditions_rewarded'),6,12,-5,2,'',dict(global_colonial_growth=10,adm_advisor_cost=-.10)),
 ('wharf','burghers','Портовые комиссии','Port commissions','Сборщики пошлин и купцы содержат специалистов по морской торговле.','Collectors and merchants retain commercial advisers.',flag('ad_federal_laws_rewarded'),4,8,-3,0,'shop',dict(dip_advisor_cost=-.20)),
 ('shop','burghers','Общества ремесленников','Mechanics societies','Единые меры и учёт цен помогают мастерским планировать закупки.','Workshop associations record prices and standardise measures.',flag('ad_patent_system_rewarded'),6,12,-5,0,'wharf',dict(production_efficiency=.05,inflation_reduction=.10)),
 ('clearing','burghers','Расчётные палаты','Clearing houses','Палаты упорядочивают расчёты по векселям и уменьшают денежные потери.','Clearing houses settle bills of exchange.',flag('ad_public_credit_rewarded'),3,10,-5,0,'mint',dict(inflation_reduction=.15)),
 ('mint','burghers','Пробирные палаты','Assay offices','Испытания металлов помогают фабрикам закупать сырьё.','Assay offices grade metal for manufacturers.',flag('ad_patent_system_rewarded'),5,7,-3,0,'clearing',dict(production_efficiency=.05)),
 ('schools','church','Общинные школы','Community schools','Школы готовят писарей и принимают детей разных вер.','Schools train clerks and enrol pupils across faiths.',no(RIFT%3),5,9,-4,0,'college',dict(adm_advisor_cost=-.15,tolerance_heathen=1)),
 ('college','church','Колледжи на пожалованных землях','Endowed colleges','Доход с земель оплачивает подготовку чиновников.','Land revenues finance the education of administrators.',flag('ad_schools_done'),8,15,-5,3,'schools',dict(adm_advisor_cost=-.25)),
 ('relief','church','Попечители переселенцев','Immigrant charities','Конгрегации помогают семьям иной веры получить жильё.','Congregations find homes for families of other faiths.',flag('ad_v04_migration_centre_created'),4,6,-3,0,'',dict(tolerance_heathen=2))]
def estate_gate(who):
    return 'tag = USA government = republic has_country_flag = ad_g2_federal_act_done has_estate = estate_'+who
def extend(root,lang,mode):
    labels={}
    if mode=='law':
        p=root/'common/government_reforms/ad_v2.txt'
        raw=p.read_text()
        for tier,k,_,old,*_ in institution_data():
            a,b=block(raw,k)
            assert raw[a:b].count(old)==1
            raw=raw[:a]+raw[a:b].replace(old,mods(reform(k)))+raw[b:]
        p.write_text(raw)
        for k,(old,extra) in ROUTES.items():
            tx=LEDGER[k]
            for rel,name in [(T,'ad_24_can_'+k),(tx['path'],tx['decision'])]:
                p=root/rel
                raw=p.read_text()
                a,b=block(raw,name)
                if raw[a:b].count(old)!=(2 if k=='migration_expand' and rel!=T else 1):raise ValueError(k)
                raw=raw[:a]+raw[a:b].replace(old,'OR = { '+old+' '+extra+' }')+raw[b:]
                p.write_text(raw)
        labels['ad_12_reform_note']=('Extended mandates','Расширенные полномочия')
    else:
        p=root/'common/estate_privileges/ad_g10.txt'
        old=parse(p.read_text())
        icons={who:old.first('ad_g10_'+k).scalar('icon') for who,k in [('church','schools'),('burghers','shop'),('nobles','county')]}
        # Reuse native host insertions and replace only our own membership tokens.
        defs=[]
        for k,who,ru,en,d,e,req,l,i,a,land,rival,values in PRIV:
            name='ad_12_'+k
            labels[name]=en,ru
            labels[name+'_desc']=e,d
            ex=no('has_estate_privilege = ad_12_'+rival) if rival else ''
            defs.append(f'''{name} = {{
 icon = {icons[who]} land_share = {land} max_absolutism = {a} loyalty = {l/100} influence = {i/100}
 is_valid = {{ {estate_gate(who)} }}
 can_select = {{ ai = no {req} {ex} }}
 can_revoke = yes
 benefits = {{ {mods(values)} }}
 ai_will_do = {{ factor = 0 }}
}}''')
        p.write_text('\n'.join(defs)+'\n')
        for host in (root/'common/estates').glob('*.txt'):
            raw=host.read_bytes()
            for who,key in [('church','schools'),('burghers','wharf'),('nobles','county')]:
                names=' '.join('ad_12_'+v[0] for v in PRIV if v[1]==who)
                raw=raw.replace(('ad_g10_'+key).encode(),names.encode())
            host.write_bytes(raw.replace(b'ad_g10_shop',b''))
        (root/'localisation/ad_g10_native_l_english.yml').unlink()
    write(root,'localisation/ad_12_l_english.yml',loc(labels,lang))

def verify(root,mode):
    refs=samples()
    if mode=='law':
        data=parse((root/'common/government_reforms/ad_v2.txt').read_text())
        for t,k,*_ in institution_data():
            for m in data.first(k).first('modifiers').children():
                assert abs(float(m.value))<=max(map(abs,refs['T'+str(t),m.key].values()))
        for k,(a,b) in ROUTES.items():
            tx=LEDGER[k]
            for rel,name in [(T,'ad_24_can_'+k),(tx['path'],tx['decision'])]:
                assert 'OR = { '+a+' '+b+' }' in body((root/rel).read_text(),name)
            assert body((root/E).read_text(),'ad_24_do_'+k).count('ad_24_can_'+k)==1
    else:
        hosts=b' '.join(p.read_bytes() for p in (root/'common/estates').glob('*.txt'))
        data=parse((root/'common/estate_privileges/ad_g10.txt').read_text())
        assert len(data.children())==len(PRIV)
        for k,who,*_,rival,values in PRIV:
            name='ad_12_'+k
            assert hosts.count(name.encode())==1
            if rival:assert any(v[0]==rival and v[-2]==k and v[1]==who for v in PRIV)
            assert data.first(name).first('is_valid').scalar('has_estate')=='estate_'+who
            for m,v in values.items():assert abs(v)<=max(map(abs,refs['Estate',m].values()))
