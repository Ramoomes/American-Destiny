from deck import act,link,mod,has,flag,f,join,YES
from overseas import TAGS
COMPANIES=[
 ('fur','Fur posts|Меховые фактории','Fur · trade power +2.5%|Меха · влияние в торговле +2,5%','warehouse','Trading houses|Торговые дома'),
 ('steel','Ironworks|Сталелитейные заводы','Iron · production +1%|Железо · производство +1%','armaments','Arsenals|Арсеналы'),
 ('ford','Assembly shops|Сборочные мастерские','Cloth · production +1%|Сукно · производство +1%','tools','Canal equipment|Оснастка каналов'),
 ('standard','Naval stores|Морские припасы','Naval goods · trade +2.5%|Судовые товары · торговля +2,5%','yards','Shipyards|Верфи')]
def active(k):return mod('ad_exp_company_'+k)
def economy(add,layers):
    foreign='foreign' in layers
    add(1,'economy','Treasury|Казначейство',
        link('Corporate register|Реестр хартий','One charter slot|Одно место','slots',states=((flag('ad_exp_slots_3'),'Three slots|Три места'),(flag('ad_exp_slots_2'),'Two slots|Два места'))),
        link('Federal finance|Финансы США','Bonds and supervision|Облигации и надзор','bank'),
        link('Industrial orders|Промышленные заказы','One order per term|Один действующий заказ','industry'),
        link('Foreign notes|Международные займы','Separate from domestic debt|Отдельно от долга США','notes' if foreign else 4033))
    add(1,'slots','Charter capacity|Места для хартий',
        link('First licence|Первая лицензия','One base slot|Одно базовое место','companies'),
        act('slots_2','Second licence|Вторая лицензия','Stability 1 · treasury 200|Стабильность 1 · казна 200',4030,((flag('ad_exp_slots_2'),'Unlocked|Открыта'),)),
        act('slots_3','Third licence|Третья лицензия','Standards · treasury 400|Стандарты · казна 400',4030,((flag('ad_exp_slots_3'),'Unlocked|Открыта'),)),
        link('All charters|Все хартии','Renew after expiry · 365 days|Новая хартия через год','companies'))
    add(1,'companies','Companies|Корпорации',*[
        link(name,goods,'firm_'+k,states=((active(k),'Active · 365 days|Действует · 365 дней'),(mod('ad_exp_company_'+k+'_cooldown'),'Closed · waiting|Закрыта · перерыв'))) for k,name,goods,*_ in COMPANIES])
    for i,(k,name,goods,order,_) in enumerate(COMPANIES):
        n=4040+i
        add(1,'firm_'+k,name,
            act('charter_'+k,'Annual charter|Годовая хартия',goods,n,((active(k),goods),),'Charter|Выдать'),
            act('invest_'+k,'Capital investment|Вложить капитал','Need an active charter|Нужна действующая хартия',n,((flag('ad_v2_invest_'+k+'_done'),'Funded|Оплачено'),)),
            act('scale_'+k,'Expansion|Расширение','Future charters · debt check|При продлении · проверка долга',n,((flag('ad_21_scale_'+k+'_done'),'Expanded|Расширено'),)),
            act('cancel_'+k,'Revoke the charter|Отозвать хартию','No refund · waiting period|Без возврата · перерыв',n,button='Revoke|Закрыть'))
    add(1,'industry','Industrial orders|Промышленные заказы',*[act(order,name,goods,6180,((has('m_'+order),'5 years · tax −1.5%|5 лет · налог −1,5%'),)) for k,_,goods,order,name in COMPANIES])
    add(1,'bank','Domestic finance|Финансы США',
        act('bond','Federal bonds|Облигации США','Credit, laws and influence|Кредит, законы, влияние',4013,((mod('ad_21_bond'),'In force|В силе'),(flag('ad_21_bond_done'),'Issued|Выпущены'))),
        act('reserve','Reserve bank|Резервный банк','Public credit and peace|Госкредит и мир',6120,((has('m_reserve'),'Redemption fund · 10 years|Фонд погашения · 10 лет'),)),
        act('audit','Bank examiners|Банковский надзор','Reserve bank and peace|Резервный банк и мир',6120,((has('m_audit'),'Inspections · 6 years|Надзор · 6 лет'),)),
        act('works','Recovery payroll|Антикризисные работы','Slump, peace, influence 1|Спад, мир, влияние 1',6120,((has('m_recovery'),'Recovering · 2 years|Восстановление · 2 года'),(f('panic'),'Bank run|Паника'))))
    if not foreign:return
    add(1,'notes','Foreign notes|Внешние займы',
        link('Export portfolio|Экспортный портфель','Limit 2 · principal 0|Лимит 2 · выдано 0','debt_GBR',states=(('ad_15_capital400 = yes','Limit 2 · principal 400|Лимит 2 · выдано 400'),(join(*(f('note_'+t+'_due') for t in TAGS)),'Limit 2 · principal 200|Лимит 2 · выдано 200'),)),
        *[link(' / '.join(tags)+'|'+' / '.join(tags),'Select an ally · peace|Союзник · требуется мир','debt_'+tags[0]) for tags in (TAGS[:3],TAGS[3:5],TAGS[5:])])
    for t in TAGS:
        key='note_'+t
        add(1,'debt_'+t,'Export credit · '+t+'|Внешний заём · '+t,
            act('offer_'+t,'Three years · 5% total|Три года · всего 5%','Ally · treasury 600 · peace|Союз · казна 600 · мир',6300,((f(key+'_late'),'Extended · 365 days|Отсрочка · 365 дней'),(f(key+'_due'),'Receivable · 210|К возврату · 210'),(f(key+'_open'),'Awaiting consent|Ожидается согласие'),(f(key+'_paid'),'Repaid · 210|Возвращено · 210'),(f(key+'_loss'),'Default or write-off|Дефолт или списание'),(f('offer_'+t),'Refused or expired|Отказ или истечение'),('ad_15_full = yes','Two slots taken|Заняты оба места')),button='Offer|Предложить',price=200),
            link('Maturity|Погашение','Default or one extension|Дефолт или одна отсрочка',6300),
            act('forgive_'+t,'Write off principal|Списание долга','Lose the entire principal|Потеря всей суммы',6300,button='Write off|Списать'),
            link('Portfolio|Портфель','Other borrowers|Другие заёмщики','notes'))
