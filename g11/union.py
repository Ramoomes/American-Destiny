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
def marked(p):
    return flag('ad_g11_roll_'+str(p))

def holds(p):
    return f'owns = {p} controls = {p}'

def any_of(clauses):
    return 'OR = { '+' '.join('AND = { '+c+' }' for c in clauses)+' }'

PENDING=any_of(holds(p)+' '+no(marked(p)) for p in IDS)
READY=' '.join('OR = { '+no('owns = '+str(p))+' AND = { '+holds(p)+' '+marked(p)+' } }' for p in IDS)
LOCAL=any_of('owns = '+str(p) for p in IDS)
ORDER=flag('ad_g11_admin')
REVIEW=flag('ad_g11_hearing')
GUARDS={'union_settlement':FREE,
        'reconstruction':'OR = { '+no(SPLIT)+' AND = { '+ORDER+' '+READY+' } }',
        'rights':'OR = { '+no(SPLIT)+' AND = { '+REVIEW+' '+READY+' } }'}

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
    def decision(k,potential,allow,effect,en,ru,desc,detail,base=ACTIVE):
        key='ad_g10_'+k
        labels[key+'_title']=en,ru
        labels[key+'_desc']=desc,detail
        visible=base+' '+potential
        defs.append(f'''    {key} = {{
        potential = {{ {visible} }}
        allow = {{ {allow} }}
        effect = {{ if = {{ limit = {{ {visible} {allow} }} {effect} }} }}
        ai_will_do = {{ factor = 0 }}
    }}''')
    add=' '.join(f'{p} = {{ add_core = ADS }}' for p in IDS)
    clean=' '.join(f'{p} = {{ remove_core = ADS }}' for p in IDS)
    keep=' '.join(f'{p} = {{ if = {{ limit = {{ NOT = {{ is_core = USA }} }} add_core = USA }} }}' for p in IDS)
    decision('secede',no(SPLIT),START,add+' release = ADS ' + keep + ' if = { limit = { exists = ADS } set_country_flag = ad_g10_departed } else = { '+clean+' }',
        'LAB · Secession in the Lower South','Тест · Отделение двух штатов',
        'Slaveholding interests demand secession in South Carolina and Georgia to preserve slavery. This test risks losing five provinces. Ignore it to keep the ordinary crisis.',
        'Сторонники сохранения рабства требуют отделения Южной Каролины и Джорджии. Вы рискуете потерять пять провинций. Пропустите решение, чтобы сохранить обычный кризис.')
    war=DOMESTIC+' exists = ADS '+no('truce_with = ADS')+' '+no('alliance_with = ADS')+' ADS = { is_subject = no is_at_war = no }'
    targets=[f'{p} = {{ owned_by = ADS controlled_by = ADS is_core = USA }}' for p in IDS]
    orders=' '.join(('if' if i==0 else 'else_if')+' = { limit = { '+cond+' } declare_war_with_cb = { who = ADS casus_belli = cb_reconquest war_goal_province = '+str(IDS[i])+' } }' for i,cond in enumerate(targets))
    decision('reconquest',OPEN,war+' '+any_of(targets),orders,
        'Fight for reunion','Война за Союз',
        'Contest the first remaining Confederate district with a Union core. Observe the truce after a partial peace.',
        'Цель войны — первый оставшийся округ Конфедерации с ядром США. После частичного мира дождитесь конца перемирия.')
    from recovery import local, timed
    audit=''
    for p in IDS:
        audit+=f' if = {{ limit = {{ {holds(p)} {no(marked(p))} }} set_country_flag = ad_g11_roll_{p} {p} = {{ add_local_autonomy = 15 {timed("ruin",1825)} }} }}'
    decision('districts',PENDING,DOMESTIC,audit,
        'Reopen district courts','Восстановить окружные суды',
        'Record districts back under Union control. Each bears 15 autonomy and five years of disruption once. Later returns are recorded separately.',
        'В каждом возвращённом округе автономия вырастет на 15, ущерб продлится пять лет. Новые округа можно учесть позже. Повторного ущерба нет.',ENTRY+' '+SPLIT)
    decision('courts',OPEN,DOMESTIC+' '+RECOVER+' '+READY,clean+' set_country_flag = ad_g10_readmitted',
        'Readmit the states','Восстановить представительство',
        'Seat the delegates of all five districts. Congress must still fund the settlement.',
        'Допустите делегатов всех пяти округов. Конгресс ещё должен оплатить урегулирование.')
    decision('recognise',OPEN,DOMESTIC+' '+READY+' '+no('AND = { '+' '.join('owns = '+str(p) for p in IDS)+' }')+' OR = { '+no('exists = ADS')+' ADS = { is_at_war = no } }',
        'set_country_flag = ad_g10_partition add_prestige = -10',
        'Accept the current frontier','Признать нынешнюю границу',
        'Lose 10 prestige and close the special war route. A surviving Confederacy may be independent or subject. No treaty transfers foreign land.',
        'Потеряйте 10 престижа и закройте особый путь войны. Конфедерация может уцелеть или попасть в зависимость. Чужие земли не передаются.')
    base=ENTRY+' '+SPLIT+' '+DONE+' '+flag('ad_v04_emancipation_act')
    for k,price,mod,en,ru,d,u in [
        ('district_command',120,'garrison','Fund military districts','Финансировать военные округа',
         'Pay 120. Garrisons protect courts and rebuild roads for two years. Production recovers sooner.',
         'За 120 дукатов гарнизоны два года защищают суды и ремонтируют дороги. Производство восстановится раньше.'),
        ('state_courts',40,'devolution','Entrust the county courts','Передать дела округам',
         'Pay 40. Local judges reopen the courts. Industry recovers slowly and local elites retain control for four years.',
         'За 40 дукатов местные судьи возобновят работу. Восстановление затянется, а прежние элиты сохранят власть на четыре года.')]:
        effect='set_country_flag = ad_g11_admin set_country_flag = ad_g11_'+k+' add_treasury = -'+str(price)
        effect+=' '+local('remove_province_modifier = ad_g11_ruin '+timed(mod,730 if price==120 else 1460))
        decision(k,no(ORDER)+' '+LOCAL,DOMESTIC+' treasury = '+str(price)+' '+READY,effect,en,ru,d,u,base)
    decision('exile',no(ORDER)+' '+no(LOCAL),DOMESTIC,'set_country_flag = ad_g11_admin',
             'Register displaced families','Учесть перемещённые семьи',
             'No district has returned. Open the civilian register only.','Ни один округ не вернулся. Откройте только гражданский реестр.',base)
    decision('petition',flag('ad_v04_reconstruction_completed')+' '+no(REVIEW)+' '+no(flag('ad_g11_pending')),
        DOMESTIC+' '+READY,'set_country_flag = ad_g11_pending country_event = { id = american_destiny.5110 }',
        'Hear the freedpeople’s petition','Выслушать петицию вольноотпущенников',
        'Hear evidence about labour contracts and intimidation before voting on civil rights.',
        'До голосования о правах рассмотрите жалобы на принуждение к труду и запугивание.',base)
    decision('withdraw',flag('ad_v04_rights_act')+' '+no(flag('ad_g11_withdrawn')),
        DOMESTIC+' '+READY+' '+no('has_country_modifier = ad_v04_rights'),
        'set_country_flag = ad_g11_withdrawn country_event = { id = american_destiny.5111 }',
        'End emergency rule','Завершить чрезвычайное управление',
        'Two years after the rights act, review protection at the polls and the withdrawal of troops.',
        'Через два года после закона о правах решите, как защитить избирателей при выводе войск.',base)
    return 'country_decisions = {\n'+'\n'.join(defs)+'\n}\n',labels

def split(game,root,*,require_vanilla_reconquest=True):
    tags=list((game/'common/country_tags').glob('*.txt'))
    if not tags or any(re.search(rb'(?im)^\s*ADS\s*=',p.read_bytes().removeprefix(b'\xef\xbb\xbf')) for p in tags):
        raise ValueError('missing tag catalogue or ADS reserved')
    if any((game/'history/countries').glob('ADS*')) or (game/'gfx/flags/ADS.tga').exists():
        raise ValueError('ADS assets already exist')
    if require_vanilla_reconquest and not any(re.search(rb'\bcb_reconquest\s*=\s*\{',p.read_bytes()) for p in (game/'common/cb_types').glob('*.txt')):
        raise ValueError('reconquest CB not found')
    anchors=(root/'common/scripted_triggers/ad_v09_state_triggers.txt').read_text()
    for state,ids in REGIONS.items():
        if 'ad_v09_anchor_'+state+' '+' '.join('owns_core_province = '+str(i) for i in ids)+' }' not in anchors:
            raise ValueError('anchor drift')
    # Guard BOTH the legacy decision and the canonical transaction. No new settlement.
    for action,guard in GUARDS.items():
        tx=LEDGER[action]
        for rel,key in [(tx['path'],tx['decision']),('common/scripted_triggers/ad_24.txt','ad_24_can_'+action)]:
            path=root/rel
            raw=path.read_bytes().decode()
            a,b=block(raw,key)
            if rel==tx['path']:a+=block(raw[a:b],'allow')[0]
            path.write_bytes((raw[:a]+' '+guard+' '+raw[a:]).encode())
    data,labels=scripts()
    from recovery import content
    event,mods,more=content()
    labels.update(more)
    write(root,'common/event_modifiers/ad_g11.txt',mods)
    write(root,'events/ad_g11.txt',event)
    write(root,'decisions/ad_g10.txt',data)
    write(root,'common/country_tags/ad_g10.txt','ADS = "countries/AD_G10.txt"\n')
    write(root,'common/countries/AD_G10.txt','graphical_culture = westerngfx\ncolor = { 72 105 135 }\n')
    write(root,'history/countries/ADS - Separation.txt','government = republic\ngovernment_rank = 1\ntechnology_group = western\nprimary_culture = american\nreligion = protestant\ncapital = 932\n')
    write(root,'gfx/flags/ADS.tga',banner())
    return labels
