from deck import *
from territory import REG,NAMES,joined
from union import REGIONS,SPLIT,REUNION,TREATY,marked,holds
from v24.states import INDEX
import zipfile
def _inputs():
    def rows(path):
        return [s.split('|') for s in (ROOT / path).read_text(encoding='utf8').splitlines()]

    states = json.loads((ROOT / 'data/state-anchors-v03.json').read_text(encoding='utf8'))['states']
    anchors = {x['postal'].lower(): tuple(map(str, x['anchor_ids'])) for x in states}
    names = {x['postal'].lower(): (x['name'], x['name_ru']) for x in states}
    names['dc'] = ('Federal District', 'Федеральный округ')
    projects = {s.lower(): (en, ru) for s, _, en, ru in rows('data/ad_projects.psv')[1:]}
    corridors = {k: (codes.split(), en, ru) for k, codes, _, en, ru, *_ in rows('v21/corridors.tsv')}
    keys = [s for _, _, areas in INDEX for _, _, groups in areas for group in groups for s in group.split()]
    if len(keys) != 51 or set(keys) != names.keys() or names.keys() != projects.keys():
        raise ValueError('Expected each of the 50 states and DC exactly once')
    # Draft geography must exactly match the four frozen deliveries. Stop on drift.
    for lang in ('EN', 'RU_GEKS'):
        for edition in ('Safe', 'Experimental'):
            stem = f'American_Destiny_2.4_IP1_{lang}_{edition}'
            with zipfile.ZipFile(ROOT / 'g13/dist' / (stem + '.zip')) as z:
                source = z.read(stem + '/american_destiny_g13/common/scripted_triggers/ad_21_states.txt').decode('utf-8-sig')
            shipped = {s: tuple(re.findall(r'owns_core_province\s*=\s*(\d+)', body))
                       for s, body in re.findall(r'ad_21_member_(\w+) = \{ has_country_flag = ad_v2_integrated_\1 ([^}]+)\}', source)}
            pairs = {k: re.findall(r'ad_21_member_(\w+) = yes', body)
                     for k, body in re.findall(r'^ad_21_pair_(\w+) = (.*)$', source, re.M)}
            if shipped != anchors or pairs != {k: v[0] for k, v in corridors.items()}:
                raise ValueError(f'{stem}: state list, integration, anchors or corridor mismatch')
    return anchors, names, projects, corridors
def regions(layers):return REG if 'south' in layers else REGIONS if 'war' in layers else {}
def damaged(p):
    return f'{p} = {{ OR = {{ has_province_modifier = ad_g11_ruin has_province_modifier = ad_g11_devolution }} }}'
def receipt(p):return flag('ad_13_works_'+str(p))
def eligible(p):return allof(holds(p),marked(p),damaged(p),no(receipt(p)))
def lands(add,layers):
    reg=regions(layers)
    anchors,names,projects,routes=_inputs()
    add(2,'lands','Federal territories|Земли Союза',
        link('State register|Реестр штатов','50 states · key districts|50 штатов · опорные округа','states_0'),
        link('District of Columbia|Федеральный округ','Archives and hearings|Архивы и слушания',4600),
        link('The West|Освоение Запада','Expeditions and settlement|Экспедиции и поселения','west'),
        link('Reconstruction|Реконструкция','Review the Union|Кризис Союза','recovery' if reg else 'union',states=(('war_with = ADS','War of secession|Война за отделение'),(REUNION,'Readmitted|Воссоединение'),(TREATY,'Partition|Раздел'),(SPLIT,'Secession|Отделение'))))
    add(2,'west','Western frontier|Освоение Запада',
        act('survey_bill','Survey bill|Землемерный закон','Congressional appropriation|Ассигнования Конгресса',4012),
        act('journals','Lewis and Clark|Льюис и Кларк','After the expedition · peace|После экспедиции · мир',6140),
        link('Land and transport|Земля и сообщение','Post, settlement and mines|Почта, наделы и прииски','mail'),
        link('Negotiations|Переговоры','Sale requires consent|Нужно согласие владельца','deals' if 'foreign' in layers else 4500))
    add(2,'mail','Land and transport|Земля и сообщение',*[act(k,name,tip,6140,((f(k),'Funded · once|Уже оплачено'),)) for k,name,tip in [
        ('mail','Overland mail|Сухопутная почта','Oregon · 872|Орегон · 872'),('homestead','Homesteads|Наделы','Texas · 884|Техас · 884'),('assay','Assay office|Пробирная палата','California · 868|Калифорния · 868')]],link('Trade corridors|Коридоры','Integrated states and cores|Интеграция и нац. провинции','routes_0'))
    if 'foreign' in layers:add(2,'deals','Territorial offers|Покупка земель',*[act('buy_'+k,title,'Pay on consent only|Платёж при согласии',6140,((f(k+'_paid'),'Transferred|Передано'),(f('offer_'+k),'Negotiating|Переговоры')),button='Offer|Заявка',price=amount) for k,title,amount in [('texas','Texas · 884|Техас · 884',325),('california','California · 868|Калифорния · 868',375),('hawaii','Hawaii · 1240|Гавайи · 1240',300)]])
    cards=[]
    for i,(s,ids) in enumerate(anchors.items()):
        complete='AND = { '+' '.join('owns_core_province = '+p+' controls = '+p for p in ids)+' }'
        modes=[]
        if s in reg:
            pp=reg[s]
            joined_here=lambda p:joined(p) if 'south' in layers else SPLIT
            modes.extend([(join(*(joined_here(p)+f' {p} = {{ owned_by = ADS }}' for p in pp)),'Seceded districts|Есть отделившиеся округа'),
                (join(*(eligible(p) for p in pp)),'Repairs pending|Идёт восстановление'),
                (join(*(receipt(p) for p in pp)),'Repairs recorded|Есть квитанции работ')])
        modes.extend([(no(flag('ad_v09_anchor_'+s)),'Unregistered|Нет регистрации'),(no(complete),'Incomplete control or cores|Нет контроля или прав на земли'),(flag('ad_v2_integrated_'+s),'Integrated · full control|Интеграция · полный контроль')])
        cards.append(link('|'.join(names[s]),'Registered · full control|В реестре · полный контроль',4550+i,'Record|Дело',modes))
    assert len(cards)==50
    for i in range(0,50,4):add(2,'states_'+str(i),'States|Штаты',*cards[i:i+4])
    cards=[link(en+'|'+ru.replace('Треугольник тихоокеанского снабжения','Тихоокеанское снабжение'),'Review route quorum|Проверить кворум',4660+i) for i,(_,en,ru) in enumerate(routes.values())]
    for i in range(0,len(cards),4):add(2,'routes_'+str(i),'Corridors|Коридоры',*cards[i:i+4])
    if not reg:return
    add(2,'recovery','Reconstruction|Реконструкция',
        act('district_command','District command|Военная администрация','Garrisons and administration|Гарнизоны и администрация',5202,((flag('ad_g11_garrison'),'Garrisons active|Гарнизоны размещены'),)),
        act('state_courts','State courts|Суды штатов','Civil administration|Гражданская администрация',5202),
        link('Returned districts|Возвращённые округа','Eligible group · 50 per order|Группа округов · 50 за заказ','repair_'+next(iter(reg))),
        link('Rights and withdrawal|Права и вывод войск','Reunion and recognition|Воссоединение и признание','peace'))
    add(2,'peace','Rights and withdrawal|Права и вывод войск',
        act('emancipation','Emancipation|Освобождение','Review the convention|Условия конвента',4000),
        act('reconstruction','Reconstruction Act|Акт о восстановлении','Administration and registers|Администрация и реестры',4000),
        act('rights','Civil rights|Гражданские права','Commission and courts|Комиссия и суды',4000),
        act('withdraw','Withdraw troops|Вывод войск','Check district receipts|Проверить квитанции',5202))
    for s,ids in reg.items():
        cards=[]
        for p in ids:
            assert eligible(p) in TX['works_'+s]['requirements']
            states=[(no('owns = '+str(p)),'Not owned|Нет владения'),(no('controls = '+str(p)),'Not controlled|Нет контроля'),(no(marked(p)),'Outside return roll|Вне реестра возврата'),(receipt(p),'Works paid|Работы оплачены'),(eligible(p),'In current repair group|В группе ремонта')]
            cards.append(act('school_'+str(p),'District '+str(p)+'|Округ '+str(p),'School · peace and core|Школа · мир и нац. провинция',6200,states,'School|Школа'))
        groups=[]
        for j in range(0,len(ids),3):
            pp=ids[j:j+3]
            sets=[]
            for mask in range(1,2**len(pp)):
                chosen=[p for b,p in enumerate(pp) if mask & (1<<b)]
                cond='AND = { '+' '.join('AND = { '+eligible(p)+' }' if p in chosen else no('AND = { '+eligible(p)+' }') for p in pp)+' }'
                text=', '.join(map(str,chosen))
                sets.append((cond,text+'|'+text))
            groups.append(link('Eligible districts|Округа в заказе','None|Нет','schools_'+s,'Details|Подробнее',sets))
        add(2,'repair_'+s,'|'.join(names[s]),*groups,act('works_'+s,'Repair listed districts|Ремонт по списку','One charge for both lists|Разовая оплата за все списки',5202,button='Repair|Ремонт'))
        for j in range(0,len(cards),4):
            add(2,'schools_'+s+(str(j) if j else ''),'|'.join(names[s]),*cards[j:j+4])
