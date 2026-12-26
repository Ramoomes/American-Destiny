"""Bridge colonial accomplishments to the new tag and keep optional routes open."""
import re

def apply(files,label,names,bonus,count):
    p='missions/ad_v2.txt'
    text=files[p]
    # Upgrading a shipyard or a coastal fort must not invalidate the inspection.
    text=text.replace('has_building = shipyard','OR = { has_building = shipyard has_building = grand_shipyard }')
    text=text.replace('has_building = fort_15th','has_building = fort_15th has_building = fort_16th has_building = fort_17th has_building = fort_18th')
    text=text.replace('treasury = 100\n            treasury = 75','treasury = 100').replace('stability = 2 treasury = 500','stability = 2')
    # Preserve the first 500-ducat condition on the administration mission.
    for i in [51,68]:
        b=text.split('    '+names[i]+' = {')[1].split('effect =')[0]
        if 'treasury = 500' not in b:
            text=text.replace(b,b.replace('trigger = {','trigger = { treasury = 500',1))
    def reward(n,extra):
        nonlocal text
        marker='set_country_flag = '+names[n]+'_rewarded'
        assert text.count(marker)==1
        text=text.replace(marker,marker+'\n                '+extra)
    for child,adult,stat,title in [
        (7,11,'add_prestige = 4',('Continuity of Congress','Преемственность Конгресса')),
        (8,69,'add_navy_tradition = 3',('Colonial coastguard veterans','Ветераны береговой охраны колоний')),
        (9,28,'capital_scope = { add_base_tax = 1 }',('College alumni network','Общество выпускников')),
        (10,14,'add_republican_tradition = 2',('Charters of conscience','Хартии свободы совести'))]:
        tip='ad_v2_legacy_'+str(child)
        label(tip,title[0]+'. A surviving colonial charter strengthens the new republic.',title[1]+'. Сохранённая колониальная традиция укрепляет республику.')
        if child==10:stat='if = { limit = { government = republic } '+stat+' } else = { add_prestige = 2 }'
        reward(adult,'if = { limit = { has_country_flag = '+names[child]+'_rewarded } custom_tooltip = '+tip+' '+stat+' }')
    # No fabricated gold. If none of the five candidates produces it, survey three towns.
    ids=[868,869,870,871,4637]
    candidates='OR = { '+ ' '.join('province_id = '+str(i) for i in ids)+' }'
    none='NOT = { OR = { '+' '.join(str(i)+' = { trade_goods = gold }' for i in ids)+' } }'
    survey='AND = { '+none+' '+count(3,candidates+' development = 10')+' }'
    section=text.split('    '+names[66]+' = {')[1].split('\n    }')[0]
    old=next(l.strip() for l in section.splitlines() if l.strip().startswith('OR = { 868 ='))
    hint=next(l.strip() for l in section.splitlines() if l.strip().startswith('provinces_to_highlight'))
    updated=section.replace(old,'OR = { '+old+' '+survey+' }')
    updated=updated.replace(hint,'provinces_to_highlight = { '+candidates+' OR = { trade_goods = gold '+none+' } }')
    key='ad_v2_geology'
    label(key,'Pacific geological survey','Геологическая съёмка побережья')
    last=updated.rfind('            }\n        }')
    assert last>0
    updated=updated[:last]+'                else = { '+bonus(key,'prestige = 0.25',1825)+' }\n'+updated[last:]
    text=text.replace(section,updated)
    label(names[66]+'_desc','Register competing claims in a Californian gold town. If none of the five districts produces gold, survey three developed towns instead. No deposit is created.','Разберите споры старателей в золотоносном городе Калифорнии. Если золота нет ни в одном из пяти округов, проведите съёмку в трёх развитых городах. Новые месторождения не создаются.')
    files[p]=text
    # Collection vs field work, and antitrust enforcement vs negotiated access.
    p='events/ad_lab.txt'
    for event,choice,key,title,stat in [
        (31,0,'collection',('National collection','Национальная коллекция'),'prestige = 0.25'),
        (31,1,'exchange',('Scientific correspondence','Научная переписка'),'improve_relation_modifier = 0.05'),
        (32,0,'injunction',('Competition injunction','Судебный запрет монополии'),'trade_steering = 0.04 global_tax_modifier = -0.02'),
        (32,1,'licensing',('Open freight licences','Открытые лицензии на перевозки'),'global_tax_modifier = 0.01')]:
        k='ad_v2_'+key
        label(k,*title)
        prefix='option = { name = ad_lab_'+str(event)+'_opt'+str(choice)+' '
        assert prefix in files[p]
        files[p]=re.sub(re.escape(prefix)+r'[^}]+}',prefix+bonus(k,stat,3650)+' }',files[p])
    label('ad_lab_31_desc','A bequest from James Smithson has reached Washington. A permanent museum would put its treasures before the public. Naturalists argue that exchanging specimens would win collaborators abroad.','В Вашингтон поступило наследство Джеймса Смитсона. Музей откроет коллекции для публики. Натуралисты предлагают обмен образцами, чтобы привлечь зарубежных коллег.')
    label('ad_lab_32_desc','Independent refiners accuse the dominant trust of denying them freight space. An injunction may open the routes at a cost to the Treasury. A licensing settlement preserves receipts but leaves the combine intact.','Независимым заводам отказывают в перевозках по требованию треста. Судебный запрет откроет пути ценой расходов казны. Лицензионное соглашение сохранит доходы, но оставит трест в неприкосновенности.')
