"""Congress pages. Options are projections of live state, never clocks or stored votes."""
from domain import ACTIONS, ENTRY, HOUSE, factor
from package import LOC, localise
import states

SECTORS = {
 'fur': ('Fur posts','Меховые фактории','fur','меха','+5% trade steering','+5% к перенаправлению торговли'),
 'steel': ('Ironworks','Металлургия','iron','железо','-1% building cost','-1% к стоимости строительства'),
 'ford': ('Assembly shops','Сборочные цехи','cloth','сукно','+1% production efficiency','+1% к эффективности производства'),
 'standard': ('Naval stores','Морские склады','naval supplies','корабельные снасти','-5% naval maintenance','-5% к содержанию флота')}
ACTIONS_24 = {
 **ACTIONS, **{k:'ad_21_'+k for k in ['bond','compact','survey_bill']+[f'caucus_{i}' for i in range(5)]},
 **{k:f'ad_exp_law_{k}_adopt' for k in ['federal','commercial']},
 **{k:f'ad_v12_{k}_program' for k in ['federalist','republican']},
 **{k:'ad_v04_'+k for k in ['union_convention','union_settlement','emancipation','reconstruction','rights','migration_fund','migration_expand']},
 **{f'charter_{k}':f'ad_exp_company_{k}_charter' for k in SECTORS},
 **{f'invest_{k}':f'ad_v2_invest_{k}' for k in SECTORS}
}
RIFT = HOUSE.replace('house','rift')
def flag(k): return 'has_country_flag = '+k
def mod(k): return 'has_country_modifier = '+k
def no(test): return 'NOT = { '+test+' }'
def yes(k): return f'ad_24_can_{k} = yes'
def jump(n): return 'country_event = { id = american_destiny.%d }'%n


def generate():
    state_events, loc = states.generate()
    loc.update({
        'ad_24_congress_title': ('Open the Congressional Record','Открыть журнал Конгресса'),
        'ad_24_congress_desc': ('Review the balance of power, introduce bills and inspect the states. The clerk charges nothing. Regular sessions keep their own schedule.',
                                'Проверьте расстановку сил, внесите законопроект или откройте реестр штатов. Просмотр бесплатный. Очередные заседания идут своим чередом.'),
        'ad_24_close': ('Adjourn without action','Закрыть без решения'),
    })
    pages = ['namespace = american_destiny']
    def link(n,en,ru,test=''): return en,ru,test,jump(n)
    def act(k,en,ru): return en,ru,yes(k),f'ad_24_do_{k} = yes'
    def status(test,en,ru): return en,ru,test,''
    def page(n,en,ru,desc,info,opts,pic=2100,close=True):
        p = f'ad_24_{n}'
        assert p+'_t' not in loc
        loc[p+'_t'] = en,ru
        loc[p+'_d'] = desc,info
        lines = ['country_event = {',f'    id = american_destiny.{n}',
                 f'    picture = ad_21_event_{pic}_eventPicture',f'    title = {p}_t',
                 f'    desc = {p}_d','    is_triggered_only = yes','    trigger = { '+ENTRY+' }']
        for i,(a,b,gate,effect) in enumerate(opts):
            name = f'{p}_o{i}'
            loc[name] = a,b
            trigger = ' trigger = { '+gate+' }' if gate else ''
            lines.append(f'    option = {{ name = {name}{trigger} {effect} }}')
        if close:
            lines.append('    option = { name = ad_24_close }')
        lines.append('}')
        pages.append('\n'.join(lines))

    scales = r'Federal influence [Root.ad_21_house]/4   |   Sectional strain [Root.ad_21_rift]/4\n'
    bars = r'Влияние центра [Root.ad_21_house]/4   |   Раскол [Root.ad_21_rift]/4\n'
    resolved = flag('ad_v04_union_resolved')
    convention = flag('ad_v04_union_convention')
    warning = RIFT%3+' '+no(convention)+' '+no(resolved)
    page(4000,'Congress of the United States','Конгресс Соединённых Штатов',
         scales+'At 0 or 1 the counties lead. At 2 neither side commands the House. At 3 or 4 the federal bloc leads. At either extreme the next session opens in deadlock. Congress sits every 730 days.',
         bars+'При 0 или 1 перевес у штатов, при 2 Палата разделена, при 3 или 4 верх берёт центр. На краях шкалы следующее заседание начнётся с тупика. Созывы проходят раз в 730 дней.',
         [link(4001,'Bills and public credit','Законы и государственный кредит'),
          link(4002,'Warning! The convention may split the Union','Опасность раскола на конвенте',warning),
          link(4002,'Parties and the Union','Партии и судьба Союза',no('AND = { '+warning+' }')),
          link(4003,'States and federal programmes','Штаты и федеральные программы')])
    federal,commercial = (mod('ad_exp_law_'+k) for k in ['federal','commercial'])
    page(4001,'Order of business','Повестка Палаты',
         scales+'An annual act sets priorities. A road compact or bond issue consumes the current majority. Survey appropriations go to a separate hearing.',
         bars+'Годовой акт определит приоритет. Дорожный пакт или выпуск облигаций лишит победителей перевеса. Смету экспедиций рассмотрят отдельно.',
         [link(4010,'Annual acts','Годовые акты',no(federal)+' '+no(commercial)),
          link(4010,'In force · Federal administration','Действует акт об управлении',federal),
          link(4010,'In force · Commercial regulation','Действует торговый акт',commercial+' '+no(federal)),
          link(4011,'Roads and bonds','Дороги и облигации'),link(4012,'Survey appropriations','Смета экспедиций')])
    page(4010,'Annual appropriation','Годовые ассигнования',
         scales+'After Federal Laws, at peace with stability 1 or higher. Pay 25 for 365 days. Marshals reduce unrest by 0.15 and shift influence up one. Port rules add 2.5% trade efficiency and shift it down one. One act at a time.',
         bars+'После федеральных законов, в мирное время при стабильности от 1. Цена 25 на 365 дней. Маршалы снижают беспорядки на 0,15 и усиливают центр на 1. Портовые правила дают 2,5% к эффективности торговли и ослабляют центр на 1. Акты несовместимы.',
         [act('federal','Fund marshals · 25','Оплатить службу маршалов · 25'),
          act('commercial','Regulate port charges · 25','Упорядочить портовые сборы · 25'),
          link(4090,'No mandate for marshals · under 2','Маршалам нет поддержки · ниже 2',no(HOUSE%2)),
          link(4090,'Port bill opposed · above 2','Палата против сборов · выше 2',HOUSE%3),
          link(4091,'Annual business closed','Ассигнования недоступны',no(yes('federal'))+' '+no(yes('commercial')))])
    bond,compact = (flag(f'ad_21_{k}_done') for k in ('bond','compact'))
    page(4011,'Who will pay for the roads?','Кто заплатит за дороги?',
         scales+'After Federal Laws each bill costs 80 once and returns influence to 2. Bonds need 3+ and Public Credit. The Senate accepts a compact below 2 with 3 of the original 13 states registered and all their anchors owned and cored. Both last 1825 days.',
         bars+'После федеральных законов каждый проект стоит 80, проходит один раз и возвращает влияние к 2. Для облигаций нужны 3 и государственный кредит. Сенат согласует пакт при влиянии ниже 2 и регистрации 3 из первых 13 штатов. Все их опорные провинции должны принадлежать США и быть национальными. Срок каждого 1825 дней.',
         [link(4013,'Review bonds','Условия займа',no(bond)),link(4013,'Bonds · already issued','Облигации уже выпускались',bond),
          link(4014,'Review compact','Условия пакта',no(compact)),link(4014,'Compact · already signed','Пакт уже подписан',compact)])
    def bill(n,k,title,heading,desc,info,active):
        page(n,title,heading,desc,info,[act(k,'Pass the bill · 80','Принять закон · 80'),
            status(active,'In force. Close the record.','Закон действует. Закрыть журнал.'),
            link(4091,'No new appropriation','Новые выплаты недоступны',no(active)+' '+no(yes(k)))])
    bill(4013,'bond','Federal bonds','Федеральные облигации',
         'Faster construction comes at a price. Build time falls by 5%, interest rises by 0.25. The Treasury cannot issue these bonds twice.',
         'Срок строительства снизится на 5%, ставка по займам вырастет на 0,25. Второго выпуска не будет.',mod('ad_21_bond'))
    bill(4014,'compact','County road compact','Дорожный пакт округов',
         'Local crews keep the roads open. Armies move 4% faster, but federal tax income falls by 2%. The compact cannot be renewed.',
         'Местные бригады будут содержать дороги. Армии двигаются на 4% быстрее, налоговые поступления падают на 2%. Продления нет.',mod('ad_21_compact'))
    page(4012,'Survey bill','Закон об изысканиях',
         'After the expedition and patent milestones, a workshop in a community centre or a live western route can support a survey. At peace, pay 125 once. The historical hearing selects the sponsor.',
         'После экспедиции и патентной реформы нужны мастерская при общинном центре или действующий западный маршрут. В мирное время выделите 125 один раз. Исполнителя выберут на слушании.',
         [act('survey_bill','Appropriate 125','Выделить 125'),link(4091,'Funding unavailable','Смета недоступна',no(yes('survey_bill')))])
    page(4090,'Motion defeated','Палата отклонила проект',
         scales+'No money changed hands. A conference can restore the centre to 2. Otherwise wait for the next sitting and choose which authorities should carry out its orders.',
         bars+'Казна ничего не потеряла. Совещание вернёт влияние к 2. Можно дождаться созыва и выбрать, кому поручить исполнение решений.',
         [link(4021,'Seek a compromise','Искать компромисс')])
    page(4091,'Clerk’s return','Возврат из комитета',
         'No payment was authorised. Check the active term, Treasury, peace, mission record and prior appropriations in national decisions. An exhausted one-time grant cannot return.',
         'Платежа нет. В решениях проверьте срок закона, казну, мир, миссии и прежние выплаты. Использованное разовое право не возобновляется.',[])
    fed,rep = (flag(f'ad_v12_{k}_program') for k in ('federalist','republican'))
    page(4002,'The balance of power','Расстановка сил',
         scales+'Party allegiance records the programme you endorsed. The House can change hands at each sitting. At the convention, strain 3 or higher closes the peaceful route.',
         bars+'Партия указывает, чью программу вы поддержали. Перевес в Палате может меняться на каждом заседании. При расколе от 3 конвент закроет мирный путь.',
         [link(4020,'Federalist programme','Программа федералистов',fed),
          link(4020,'Democratic-Republican programme','Демократические республиканцы',rep+' '+no(fed)),
          link(4020,'Choose a programme','Выбрать программу',no(fed)+' '+no(rep)),
          link(4021,'Conference and Senate','Совещание и Сенат'),
          link(4022,'Slavery and the Union','Рабство и Союз',no(resolved)),
          link(4023,'Emancipation and rights','Освобождение и права',resolved)])
    page(4020,'The first party system','Первые партии',
         'After Federal Laws, at peace with stability 1+, choose once for 75. Federalists raise influence by one and open the mint. Democratic-Republicans lower it by one and open county banks. Programme bonuses last 3650 days. The choice endures.',
         'После федеральных законов в мирное время при стабильности от 1 выберите программу за 75. Федералисты усиливают центр на 1 и открывают монетный двор. Их соперники ослабляют центр на 1 и открывают банки округов. Бонусы длятся 3650 дней. Выбор окончательный.',
         [act('federalist','Support the Federalists · 75','Поддержать федералистов · 75'),
          act('republican','Back the Republicans · 75','Поддержать республиканцев · 75'),
          status(fed,'Federalists endorsed','Выбраны федералисты'),
          status(rep,'Democratic-Republicans endorsed','Выбраны демократические республиканцы')])
    page(4021,'A meeting behind closed doors','За закрытыми дверями',
         scales+'At peace a conference restores influence to 2, reduces strain by one and costs 60 plus 1% tax for 1825 days. Before the convention the Senate can reduce strain by two from 2+ and restore influence to 2, once for 90.',
         bars+'В мирное время совещание вернёт влияние к 2 и снизит раскол на 1. Цена 60 и 1% налогов на 1825 дней. До конвента Сенат один раз за 90 снизит раскол на 2 при значении от 2 и вернёт влияние к 2.',
         [act(f'caucus_{i}','Call a conference · 60','Созвать совещание · 60') for i in range(5)]+
         [act('mediation','Seek Senate mediation · 90','Посредничество Сената · 90'),
          status(mod('ad_21_conference'),'Conference in recess','Совещание на перерыве')])
    page(4022,'The price of compromise','Цена компромисса',
         scales+'Slavery divides the Union. Calling the convention at strain 3 or 4 permanently rules out a peaceful vote. Mediate first. The convention requires the party debate, peace, stability 1 and 100 ducats. A crisis settlement costs 150 after pressure subsides.',
         bars+'Рабство разделяет Союз. Созыв конвента при расколе 3 или 4 навсегда исключит мирное голосование. Сначала попробуйте посредничество. Нужны партийные дебаты, мир, стабильность 1 и 100 дукатов. Урегулирование стоит 150 после спада давления.',
         [link(4021,'Try mediation first','Сначала переговоры',no(convention)),
          act('union_convention','Call the convention · 100','Созвать конвент · 100'),
          act('union_settlement','Settle the crisis · 150','Урегулировать кризис · 150'),
          status(flag('ad_21_break'),'Peaceful vote lost','Мирное голосование исключено')],2110)
    page(4023,'Rebuilding the Union','Восстановление Союза',
         'At peace with stability 1+, pass emancipation after any delay. Strain falls to zero. After 730 days begin reconstruction. Complete the commission or school programme and the rolls before voting on rights.',
         'В мирное время при стабильности от 1 после отсрочки примите акт об освобождении. Раскол упадёт до нуля. Через 730 дней начинайте реконструкцию. Для закона о правах завершите программу комиссаров или школ и составьте списки.',
         [act('emancipation','Emancipation · 100','Освобождение · 100'),
          act('reconstruction','Begin reconstruction · 150','Начать реконструкцию · 150'),
          act('rights','Guarantee civil rights · 75','Гарантировать права · 75'),
          status(flag('ad_v04_rights_act'),'Rights act passed','Закон о правах принят')],2111)
    page(4003,'Federal administration','Федеральное управление',
         'Check whether registered states still meet territorial requirements. Finance industry through charters or support a community without changing its culture.',
         'Уточните, сохраняют ли зарегистрированные штаты свои земли. Поддержите производство через хартии или помогите общине сохранить её культуру.',
         [link(4500,'State register and routes','Реестр штатов и маршруты'),
          link(4030,'Charters and investment','Хартии и вложения'),
          link(4031,'Migration and religious liberty','Переселение и свобода совести')],2101)
    slots2,slots3 = flag('ad_exp_slots_2'),flag('ad_exp_slots_3')
    page(4030,'Public and private capital','Казна и частный капитал',
         'The Corporate Charters mission opens the register. Charters require peace, a free slot and a local supplier. Review comes after 270 days. Export credit remains a separate decision for qualified allies.',
         'Миссия о хартиях открывает доступ к компаниям. Для хартии нужны мир, свободное место и местный поставщик. Проверка через 270 дней. Экспортный кредит для союзника оформляется отдельным решением.',
         [link(4032,'Industry register · 1 slot','Отрасли · 1 место',no(slots2)+' '+no(slots3)),
          link(4032,'Industry register · 2 slots','Отрасли · 2 места',slots2+' '+no(slots3)),
          link(4032,'Industry register · 3 slots','Отрасли · 3 места',slots3),
          link(4033,'Check underwriting','Проверить вложения')],2101)
    conscience = flag('ad_v12_conscience_act')
    page(4031,'A place to worship','Право на богослужение',
         'The colonial charter protects dissenters. Manhattan must be our core. In peacetime fund relief for 80. An existing Irish centre with Irish culture and development 20 can expand for 120. Other waves retain their own petitions.',
         'Колониальная хартия защищает инакомыслящих. Манхэттен должен быть нашей национальной провинцией. В мирное время помощь стоит 80. Ирландский центр при сохранении культуры и развитии от 20 можно расширить за 120. Другие общины подают свои петиции.',
         [act('migration_fund','Finance relief · 80','Оплатить помощь · 80'),
          act('migration_expand','Expand the centre · 120','Расширить центр · 120'),
          status(conscience,'Colonial charter adopted','Колониальная хартия принята'),
          status(no(conscience),'No colonial charter recorded','Хартия не зарегистрирована')],2101)
    links = []
    for i,(k,(en,ru,goods,product,benefit,gain)) in enumerate(SECTORS.items()):
        n = 4040+i
        active = mod(f'ad_exp_company_{k}')
        cooling = mod(f'ad_exp_company_{k}_cooldown')
        links += [link(n,en+' · active',ru+' · действует',active),
                  link(n,en+' · waiting',ru+' · перерыв',no(active)+' '+cooling),
                  link(n,en+' · no charter',ru+' · нет хартии',no(active)+' '+no(cooling))]
        cost = 40 if k=='fur' else 50
        page(n,en,ru,
             f'A core city must supply {goods}. A charter lasts 365 days. With an active charter, invest 150 in one industry only for {benefit} over 3650 days. Three or more loans cause a credit squeeze instead and use up the investment.',
             f'Нужен город в национальной провинции. Товар — {product}. Хартия действует 365 дней. При действующей хартии вложите 150 в одну отрасль на 3650 дней. Эффект — {gain}. При трёх займах и более вложение уйдёт на кредитный кризис.',
             [act('charter_'+k,f'Issue charter · {cost}',f'Выдать хартию · {cost}'),
              act('invest_'+k,'Invest · 150','Вложить 150'),
              status(flag('ad_v2_invest_'+k+'_done'),'Investment recorded','Вложение зарегистрировано'),
              link(4033,'Review capital','Состояние капитала')],2101)
    page(4032,'Charter register','Реестр хартий',
         'Select an industry to review its supplier and financing. A listing is not a charter. Appropriations appear only when all conditions are met.',
         'Выберите отрасль, чтобы проверить поставщика и условия. Запись в реестре не даёт хартии. Расходы доступны только при выполнении всех условий.',links,2101,False)
    investments = [status(mod('ad_v2_'+k+'_capital'),v[0]+' · active',v[1]+' · активны') for k,v in SECTORS.items()]
    capital = 'OR = { '+' '.join(o[2] for o in investments)+' }'
    page(4033,'Treasury ledger','Книга казначейства',
         'One strategic commitment across all four industries. The record survives expiry of the capital bonus and the charter. A credit squeeze lasts 1095 days.',
         'На четыре отрасли предусмотрено одно стратегическое вложение. Оно остаётся в книге после окончания льгот и хартии. Кредитное сжатие длится 1095 дней.',
         investments+[status(mod('ad_v2_squeeze'),'Credit squeeze','Кредитное сжатие'),
         status(no(flag('ad_v2_underwritten')),'Capital uncommitted','Средства свободны'),
         status(flag('ad_v2_underwritten')+' '+no(capital)+' '+no(mod('ad_v2_squeeze')),'Investment closed','Срок вложения истёк')],2101)
    return '\n\n'.join(pages)+'\n'+state_events,loc


CLARIFICATIONS = {
 'ad_21_compact_desc': ('With influence below 2, register 3 of the original 13 states. Own and core all their anchor provinces. Pay 80 once. Influence returns to 2.',
                        'При влиянии ниже 2 зарегистрируйте 3 из первых 13 штатов. Владейте всеми их опорными провинциями и сделайте их национальными. Разовая выплата 80. Влияние вернётся к 2.'),
 'ad_exp_law_federal_adopt_desc': ('Influence 2 or higher. Pay 25 to fund marshals for 365 days. Influence rises by one, up to 4. Wait for any active annual act to expire.',
                                  'Влияние от 2. За 25 дукатов оплатите службу маршалов на 365 дней. Влияние вырастет на 1 до предела 4. Дождитесь окончания действующего годового акта.'),
 'ad_exp_law_commercial_adopt_desc': ('Influence 2 or lower. Pay 25 to set port charges for 365 days. Influence falls by one, down to 0. Wait for any active annual act to expire.',
                                     'Влияние не выше 2. За 25 дукатов введите единые сборы на 365 дней. Влияние снизится на 1 до предела 0. Дождитесь окончания действующего годового акта.')
}


def apply(files,lang):
    ledger = factor(files,ACTIONS_24)
    events,loc = generate()
    files['events/ad_24.txt'] = events.encode('ascii')
    files['decisions/ad_24.txt'] = ('''country_decisions = {
    ad_24_congress = {
        potential = { '''+ENTRY+''' }
        allow = { tag = USA }
        effect = { country_event = { id = american_destiny.4000 } }
        ai_will_do = { factor = 0 }
    }
}
''').encode('ascii')
    for key,pair in CLARIFICATIONS.items():
        previous, = [line for line in files[LOC].split(b'\n') if line.startswith(b' '+key.encode()+b':0 ')]
        files[LOC] = files[LOC].replace(previous,localise({key:pair},lang).rstrip(b'\n'))
    files[LOC] = files[LOC].rstrip(b'\n')+b'\n'+localise(loc,lang)
    return ledger
