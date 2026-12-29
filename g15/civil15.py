from deck import *
from overseas import TAGS
GROUPS=dict(english='Английская',irish='Ирландская',scots='Шотландская',german='Немецкая',french='Французская',dutch='Нидерландская',spanish='Испанская',italian='Итальянская',polish='Польская',jewish='Еврейская',japanese='Японская',chinese='Китайская',ocean='Островная',nordic='Скандинавская',freed='Вольноотпущенники',native='Коренные народы')
def civil(add,layers):
    add(4,'society','Civil society|Общество',
        link('Melting Pot|Общины','Centres and petitions|Центры и петиции','migration',states=((has('m_wave'),'Community programme|Помощь общинам'),(has('m_invitation'),'Invitation open|Открыт приём'))),
        link('Education|Образование','Colleges and public service|Колледжи и госслужба','education'),
        link('Civil liberties|Гражданские свободы','Freedom of conscience|Свобода совести','belief'),
        link('Defence|Оборона','Guard and merchant fleet|Гвардия и торговый флот','defence'))
    add(4,'migration','Melting Pot|Общины',
        act('migration_fund','Migration fund|Миграционный фонд','Federal appropriation|Федеральные ассигнования',4030,((flag('ad_v04_migration_funded'),'Funded|Оплачено'),)),
        act('migration_expand','Expand reception|Расширить приём','Requires funding|Требуется финансирование',4030),
        link('Community register|Реестр общин','16 groups · not census data|16 групп · без переписи','groups_0'),
        link('Cultural centres|Культурные центры','Petitions and higher education|Петиции и университеты',6220))
    cards=[]
    for k,ru in GROUPS.items():
        name=k.title()+'|'+ru
        key='group_'+k
        done=flag('ad_21_petition_'+k+'_done')
        wave=allof(has('m_invitation'),f('invite_wave_'+k))
        center='any_owned_province = { has_province_flag = ad_21_centre has_province_flag = ad_21_'+k+' }'
        modes=((f('welcome_'+k),'Programme funded|Программа оплачена'),(center,'Centre established|Есть центр'),(done,'Petition granted|Петиция принята'),(wave,'Invitation · 1 year|Приглашение · год'))
        cards.append(link(name,'No recorded petition|Нет петиции',key,states=modes))
        add(4,key,name,
            act('petition_'+k,'Petition|Петиция','City on a continental route|Город на маршруте',4030,modes),
            act('welcome_'+k,'Legal aid|Правовая помощь' if k in ('native','freed') else 'Family passage|Переезд семей','Centre, peace, stability 1|Центр, мир, стабильность 1',6220,((f('welcome_'+k),'Registry · 3 years|Реестр · 3 года'),)),
            link('Community register|Реестр общин','Return to this group|К списку общин','groups_'+str((len(cards)-1)//4*4)),
            link('Education|Образование','Lecturers and colleges|Лекторы и колледжи','education'))
    for i in range(0,16,4):add(4,'groups_'+str(i),'Communities|Общины',*cards[i:i+4])
    add(4,'education','Education|Образование',
        act('college','Engineering college|Инженерный колледж','Patents and university|Патенты и университет',6160),
        act('staff','Civil service exams|Экзамены для чиновников','Education and courthouse|Образование и суд',6160),
        act('fellows','Visiting lecturers|Приглашённые лекторы','University in a service centre|Университет при центре',6220),
        link('District schools|Окружные школы','Returned districts|Возвращённые округа',6200 if layers&{'war','south'} else 6000))
    add(4,'belief','Civil liberties|Гражданские свободы',
        link('Freedom of conscience|Свобода совести','Legislative record|Законодательные акты',4031,states=((flag('ad_v12_conscience_act'),'Act in force|Закон принят'),)),
        act('worship','Freedom of worship|Свобода веры','Conscience act and rights|Свобода совести и права',6100,((f('separation'),'Civil affirmation|Гражданская клятва'),)),
        link('Judiciary|Судебная власть','Appeals and appointments|Апелляции и назначения','bench'))
    add(4,'defence','Defence|Оборона',
        act('depot','Guard depots|Склады гвардии','Academies and barracks|Академии и казармы',6160),
        act('patrol','Coastal patrols|Береговая охрана','Port with a shipyard|Порт с верфью',6160),
        act('pilots','Merchant pilots|Торговый флот','Port with a market|Порт с рынком',6160),
        link('Naval contracts|Заказы верфей','Shipbuilding and supplies|Суда и припасы','industry'))
    if 'foreign' not in layers:return
    from extensions import add_tx
    for t in TAGS:add_tx('council_'+t,85)
    add(3,'embassy','Foreign affairs|Дипломатия',
        link('Commercial treaties|Торговые договоры','One active partner|Один действующий партнёр','partners'),
        link('Maritime policy|Морская политика','Logistics and arbitration|Снабжение и арбитраж','summit'),
        link('Export finance|Внешний кредит','Bilateral notes|Двусторонние займы','notes'),
        link('Intelligence|Разведка','Agents and workshops|Агенты и мастерские','intel'))
    for i in (0,4):
        add(3,'partners'+('2' if i else ''),'Treaty partners|Партнёры',*[link(t+'|'+t,'Trade and naval stores|Торговля и снабжение','partner_'+t,states=((f('partner_'+t),'Treaty in force|Договор в силе'),(f('proposal_'+t),'Awaiting reply|Ожидание ответа'),(f('declined_'+t),'Refused|Отказ'),(has('m_term_'+t),'Cooling off|Срок ожидания'),(no('exists = '+t),'Absent|Страна отсутствует'))) for t in TAGS[i:i+4]])
    for t in TAGS:
        add(3,'partner_'+t,'Relations · '+t+'|Отношения · '+t,
            act('invite_'+t,'Trade convention|Торговая конвенция','Consent · opinion 50 · peace|Согласие · мнение 50 · мир',6260,((f('partner_'+t),'Trade +2.5% · 5 years|Торговля +2,5% · 5 лет'),(f('proposal_'+t),'Awaiting reply|Ожидание ответа'),(f('declined_'+t),'Refused|Отказ'),(has('m_term_'+t),'Cooling off|Срок ожидания')),'Propose|Заявка',70),
            act('port_'+t,'Naval stores|Морские склады','Treaty and port · 3 years|Договор и порт · 3 года',6280),
            act('end_'+t,'End the convention|Расторгнуть договор','Both sides lose benefits|Обе стороны теряют льготы',6260,button='End pact|Разорвать'),
            act('council_'+t,'Strategic consultations|Совет союзников','Alliance, treaty, opinion 75|Союз, договор, мнение 75',6280))
    add(3,'summit','Maritime policy|Морская политика',
        act('summit','Regional summit|Встреча стран Америки','Treaty with MEX or BRA|Договор с MEX или BRA',6280),
        act('maritime_congress','Maritime congress|Морской конгресс','Active partner and markets|Партнёр и рынки',6280),
        act('canal','Panama pilots|Лоцманы Панамы','Partner and canal|Партнёр и канал',6280))
    add(3,'intel','Intelligence|Разведка',*[act('spy_'+t,t+' · Workshops|'+t+' · Мастерские','Network 40 · risk of discovery|Сеть 40 · риск раскрытия',6280,((has('m_agents'),'Recalled · 5 years|Отзыв · 5 лет'),)) for t in ('GBR','SPA')])

    for t in ('GBR','SPA'):
        cards=[]
        for k,title in [('counter','Counterintelligence|Контрразведка'),('pressure','Trade pressure|Торговое давление'),('delegates','Support delegates|Поддержать делегатов')]:
            key=k+'_'+t
            add_tx(key,50)
            cards.append(act(key,title,'Network 40 · exposure 35%|Сеть 40 · риск 35%',6280,((has('m_agents'),'Recalled · 5 years|Отзыв · 5 лет'),)))
        add(3,'intel_'+t,'Agents · '+t+'|Агенты · '+t,*cards)
