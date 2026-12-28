"""ADS laboratory only. A war must actually return the land through normal peace."""
from panel import ENTRY,flag,no,LEDGER,CRISIS,DONE,CONV
from domain import block
from native import write
import re,struct

REGIONS={'sc':(932,2542),'ga':(2537,2538,2540)}
IDS=sum(REGIONS.values(),())
SPLIT=flag('ad_g10_departed')
REUNION=flag('ad_g10_readmitted')
TREATY=flag('ad_g10_partition')
OPEN=' '.join([SPLIT,no(REUNION),no(TREATY)])
FREE='OR = { '+no(SPLIT)+' '+REUNION+' '+TREATY+' }'
ACTIVE=' '.join([ENTRY,CRISIS,CONV,flag('ad_21_break'),no(DONE)])
DOMESTIC='is_at_war = no is_subject = no'
RECOVER=' '.join(f'owns_core_province = {p} controls = {p}' for p in IDS)
MONOPOLY='NOT = { any_owned_province = { is_core = ADS } }'
START=' '.join([DOMESTIC,no('exists = ADS'),MONOPOLY,RECOVER,
                 *(flag('ad_v09_anchor_'+s) for s in REGIONS),
                 *(f'{p} = {{ is_capital = no is_city = yes }}' for p in IDS)])
WAR=' '.join([DOMESTIC,'exists = ADS','NOT = { truce_with = ADS }','NOT = { alliance_with = ADS }',
              'ADS = { is_subject = no is_at_war = no',
              *(f'owns = {p} controls = {p}' for p in IDS),'}','932 = { is_core = USA }'])

def banner():
    # Original diagnostic standard, 24-bit uncompressed TGA, lower-left origin.
    rgb=[(27,50,75),(224,191,113),(241,235,211)]
    pixels=bytearray()
    for y in range(128):
        for x in range(128):
            d=abs(x-64)+abs(y-64)
            color=1 if 32<=d<39 or 11<=y<=15 or 112<=y<=116 else (2 if d<19 else 0)
            pixels.extend(reversed(rgb[color]))
    return struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,128,128,24,0)+pixels

def scripts():
    labels={'ADS':('Confederate States','Конфедеративные Штаты'),'ADS_ADJ':('Confederate','Конфедеративн.')}
    defs=[]
    def decision(k,potential,allow,effect,en,ru,desc,detail):
        key='ad_g10_'+k
        labels[key+'_title']=en,ru
        labels[key+'_desc']=desc,detail
        visible=ACTIVE+' '+potential
        defs.append(f'''    {key} = {{
        potential = {{ {visible} }}
        allow = {{ {allow} }}
        effect = {{ if = {{ limit = {{ {visible} {allow} }} {effect} }} }}
        ai_will_do = {{ factor = 0 }}
    }}''')
    add=' '.join(f'{p} = {{ add_core = ADS }}' for p in IDS)
    clean=' '.join(f'{p} = {{ remove_core = ADS }}' for p in IDS)
    decision('secede',no(SPLIT),START,add+' release = ADS if = { limit = { exists = ADS } set_country_flag = ad_g10_departed } else = { '+clean+' }',
        'LAB · Secession in the Lower South','Тест · Отделение двух штатов',
        'Slaveholding interests demand secession in South Carolina and Georgia to preserve slavery. This test risks losing five provinces. Ignore it to keep the ordinary crisis.',
        'Сторонники сохранения рабства требуют отделения Южной Каролины и Джорджии. Вы рискуете потерять пять провинций. Пропустите решение, чтобы сохранить обычный кризис.')
    decision('reconquest',OPEN+' '+no(flag('ad_g10_war_order')),WAR,
        'declare_war_with_cb = { who = ADS casus_belli = cb_reconquest war_goal_province = 932 } if = { limit = { war_with = ADS } set_country_flag = ad_g10_war_order }',
        'LAB · Fight for reunion','Тест · Война за Союз',
        'Contest the loss of the arsenals. A truce prevents an attack. Recover the five districts by treaty.',
        'Оспорьте потерю арсеналов. До истечения перемирия удар невозможен. Верните пять округов по мирному договору.')
    decision('courts',OPEN,DOMESTIC+' '+RECOVER+' '+no('exists = ADS'),clean+' set_country_flag = ad_g10_readmitted',
        'LAB · Restore the district courts','Тест · Восстановить суды',
        'Audit control of all five districts. The existing Union settlement still requires its own appropriation.',
        'Проверьте контроль над пятью округами. Урегулирование по-прежнему требует отдельного ассигнования.')
    decision('recognise',OPEN,DOMESTIC+' exists = ADS ADS = { is_at_war = no is_subject = no }',
        'set_country_flag = ad_g10_partition add_prestige = -10',
        'LAB · Recognise separation','Тест · Признать отделение',
        'Accept the present frontier at a loss of 10 prestige. Emancipation will apply only in the Union.',
        'Признайте нынешнюю границу ценой 10 престижа. Освобождение будет действовать только в Союзе.')
    return 'country_decisions = {\n'+'\n'.join(defs)+'\n}\n',labels

def split(game,root):
    tags=list((game/'common/country_tags').glob('*.txt'))
    if not tags or any(re.search(rb'(?im)^\s*ADS\s*=',p.read_bytes().removeprefix(b'\xef\xbb\xbf')) for p in tags):
        raise ValueError('missing tag catalogue or ADS reserved')
    if any((game/'history/countries').glob('ADS*')) or (game/'gfx/flags/ADS.tga').exists():
        raise ValueError('ADS assets already exist')
    if not any(re.search(rb'\bcb_reconquest\s*=\s*\{',p.read_bytes()) for p in (game/'common/cb_types').glob('*.txt')):
        raise ValueError('reconquest CB not found')
    anchors=(root/'common/scripted_triggers/ad_v09_state_triggers.txt').read_text()
    for state,ids in REGIONS.items():
        if 'ad_v09_anchor_'+state+' '+' '.join('owns_core_province = '+str(i) for i in ids)+' }' not in anchors:
            raise ValueError('anchor drift')
    # Guard BOTH the legacy decision and the canonical transaction. No new settlement.
    tx=LEDGER['union_settlement']
    for rel,key in [(tx['path'],tx['decision']),('common/scripted_triggers/ad_24.txt','ad_24_can_union_settlement')]:
        path=root/rel
        raw=path.read_bytes().decode()
        a,b=block(raw,key)
        if rel==tx['path']:a+=block(raw[a:b],'allow')[0]
        path.write_bytes((raw[:a]+' '+FREE+' '+raw[a:]).encode())
    data,labels=scripts()
    write(root,'decisions/ad_g10.txt',data)
    write(root,'common/country_tags/ad_g10.txt','ADS = "countries/AD_G10.txt"\n')
    write(root,'common/countries/AD_G10.txt','graphical_culture = westerngfx\ncolor = { 72 105 135 }\n')
    write(root,'history/countries/ADS - Separation.txt','government = republic\ngovernment_rank = 1\ntechnology_group = western\nprimary_culture = american\nreligion = protestant\ncapital = 932\n')
    write(root,'gfx/flags/ADS.tga',banner())
    return labels
