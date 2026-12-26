"""Optional continuations of the existing historical timeline. No date gates."""
import csv
from ad_content import event

def history(c):
    with open('research/G1-B/HISTORICAL_TIMELINE.csv',encoding='utf-8-sig') as f:
        known={r['id'] for r in csv.DictReader(f)}
    def leaf(hb,key,slot,row,parents,cost,trigger,effect,en,ru,why,why_ru):
        assert 'HB-'+hb in known
        key='ad_hist_'+key
        c.layout[key]=dict(slot=slot,row=row)
        c.mission(key,['ad_'+p for p in parents.split()],trigger,effect,cost,(en,ru),
          (why+f' Appropriation: {cost} ducats.',why_ru+f' Расход — {cost} дукатов.'))
        c.nodes[key]=c.nodes[key].replace('        icon =','        # HB-'+hb+'\n        icon =')
    leaf('I04','convoys',5,8,'naval_foundations recognition',60,
        'num_of_light_ship = 10 num_of_owned_provinces_with = { value = 3 is_core = ROOT has_port = yes development = 10 }',
        'add_navy_tradition = 5','Escort the merchant fleet','Конвои для торгового флота',
        'The Barbary conflicts exposed the cost of relying on foreign escorts. Base our cruisers in three substantial ports.',
        'Войны с берберийскими государствами показали цену зависимости от чужого флота. Подготовим три порта для эскортов.')
    leaf('H03','neutrality',5,9,'hist_convoys',75,
        'OR = { AND = { is_at_war = no num_of_allies = 2 prestige = 25 } AND = { is_at_war = yes navy_tradition = 30 NOT = { war_exhaustion = 3 } } }',
        'if = { limit = { is_at_war = yes } add_war_exhaustion = -1 } else = { add_dip_power = 20 }',
        'Neutral shipping rights','Права нейтрального судоходства',
        'Settle the seizure of merchant ships through allies in peace or sustain patrols in war. The outcome depends on the route.',
        'Защитить торговые суда от захвата через союзников в мирное время или патрули в войну. От пути зависит награда.')
    leaf('J03','smithsonian',5,15,'public_education patent_system',100,
        'capital_scope = { development = 20 has_building = university } prestige = 20',
        event(c,31,('The Smithson bequest','Завещание Смитсона'),
          ('Should the new institution catalogue collections or send naturalists abroad?',
           'Посвятить средства описанию коллекций или отправить натуралистов за рубеж?'),
          [('Catalogue the collections','Описать коллекции','add_adm_power = 25'),
           ('Exchange specimens abroad','Наладить обмен образцами','add_dip_power = 15 add_prestige = 3')]),
        'Smithsonian Institution','Смитсоновский институт',
        'Give the bequest a permanent home at a university in the capital. Choose how to share its collections.',
        'Предоставить коллекциям место при столичном университете и определить программу института.')
    leaf('I06','guard',4,8,'military_academies',80,
        'manpower_percentage = 0.6 army_tradition = 25 num_of_owned_provinces_with = { value = 4 is_core = ROOT OR = { has_building = barracks has_building = training_fields } }',
        'add_mil_power = 25','State armouries','Арсеналы Национальной гвардии',
        'Coordinate state militia training through four recruiting districts while preserving the reserve.',
        'Согласовать подготовку ополчений в четырёх округах и сохранить резерв новобранцев.')
    leaf('G06','banknotes',1,14,'ext_federal_revenue corporate_charters',100,
        'NOT = { inflation = 3 } NOT = { num_of_loans = 2 } num_of_owned_provinces_with = { value = 3 is_core = ROOT has_building = stock_exchange }',
        'add_inflation = -1','Uniform national banknotes','Единые банковские билеты',
        'Establish common standards for bank notes in three financial centres after bringing debt under control.',
        'После стабилизации долга ввести единые требования к банкнотам в трёх финансовых центрах.')
    leaf('G07','trusts',3,19,'ext_industrial_standards hist_banknotes',120,
        'num_of_owned_provinces_with = { value = 4 is_core = ROOT base_production = 6 OR = { has_building = weapons has_building = textile has_building = farm_estate } }',
        event(c,32,('A case against the trusts','Дело против трестов'),
          ('Enforce a court order or negotiate open access to distribution?','Исполнить решение суда или договориться об открытом доступе к сбыту?'),
          [('Enforce the ruling','Исполнить решение','add_prestige = 6 add_adm_power = 10'),
           ('Negotiate access','Открыть сбыт конкурентам','add_dip_power = 25')]),
        'Restrain the trusts','Ограничить тресты',
        'Industrial concentration has made market access a political question. Decide how to enforce competition.',
        'Крупные производители контролируют сбыт. Выберите способ защиты конкуренции.')
    leaf('E13','ballot',4,16,'civil_rights',90,
        'government = republic republican_tradition = 65 stability = 2 NOT = { num_of_rebel_controlled_provinces = 1 }',
        'add_republican_tradition = 3','Broaden the franchise','Расширить избирательное право',
        'Secure the legitimacy of direct elections and extend the vote to women across the republic.',
        'Заручиться поддержкой прямых выборов сенаторов и распространить избирательное право на женщин.')
    leaf('F05','cities',5,17,'civil_rights melting_pot',100,
        'num_of_owned_provinces_with = { value = 4 is_core = ROOT continent = north_america development = 20 base_production = 6 }',
        'add_country_modifier = { name = ad_housing duration = 1095 }',
        'Cities of the Great Migration','Города Великой миграции',
        'As Black families move from the South, fund housing in growing industrial cities.',
        'С переездом афроамериканских семей с Юга растёт спрос на жильё. Выделим средства промышленным городам.')
    c.modifier('ad_housing','build_cost = -0.025','Municipal housing','Муниципальное жильё')
    leaf('J06','fellows',5,18,'hist_smithsonian research_network open_society',150,
        'num_of_owned_provinces_with = { value = 6 is_core = ROOT has_building = university development = 15 } num_of_allies = 3',
        'add_adm_power = 15 add_dip_power = 15','Visiting scholars','Приглашённые учёные',
        'Use academic ties abroad to bring displaced researchers to six university towns.',
        'Через зарубежные связи пригласить учёных, вынужденных покинуть родину, в шесть университетских городов.')
    leaf('I07','cruise',4,18,'blue_water_fleet hist_neutrality',125,
        'is_at_war = no num_of_heavy_ship = 20 navy_tradition = 35 num_of_total_ports = 12',
        'add_prestige = 8','A fleet on world tour','Кругосветный поход флота',
        'Follow the example of the Great White Fleet. Assemble a peacetime squadron and a chain of supply ports.',
        'По примеру Великого белого флота собрать в мирное время эскадру и подготовить сеть портов снабжения.')
