"""Regenerate the public review tables without a game directory."""
import csv,statistics
from common12 import *
from domestic import PRIV,estate_gate,reform,institution_data,mods,samples,ROUTES
from balance import table
DOC=ROOT/'docs/g12'
def read(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def ideas():
    hist={r['id'][3:]:r for r in read(ROOT/'research/G1-B/HISTORICAL_TIMELINE.csv')}
    data=samples()
    out=[]
    aliases={'global_tax_modifier':'global_tax','improve_relation_modifier':'improve_relation'}
    for row in (HERE/'candidates.psv').read_text().splitlines():
        ref,ru,en,d,e,why,key,rng,play=row.split('|')
        h=hist[ref]
        obs=data['NI',aliases.get(key,key)]
        assert obs
        values=sorted(obs.values(),key=abs)
        v=lambda x:f'{x:+.4g}'
        analog=' / '.join(k+' '+v(z) for k,z in obs.items())
        out.append(['US-'+ref,ru,en,key,rng,play,d,e,h['date'],h['cause_consequence'],why,analog,
          v(values[0]),v(statistics.mean(values)),v(values[round(.75*(len(values)-1))]),v(values[-1]),h['id'],h['source']])
    assert len({r[0] for r in out})==len(out)==35
    table(DOC/'ideas.csv',['ID','Название','English','Ключ EU4','Диапазон','Стиль, связь с AD и ограничения','История','History','Период','Предпосылки','Почему постоянно','Аналоги NI · тег@этап и значение','Мин.','Среднее','P75','Макс.','G1-B','Источник'],out)
def domestic():
    rows=[]
    for k,who,ru,en,d,e,req,l,i,a,land,rival,v in PRIV:
        rows.append(['ad_12_'+k,ru,en,'estate_'+who,d,mods(v),l,i,a,land,estate_gate(who)+' ai = no '+req,
         'can_revoke = yes · общие правила сословия','ad_12_'+rival if rival else 'нет',e])
    table(DOC/'estates.csv',['ID','Название','English','Сословие','Назначение','Эффекты','Лояльность, п.п.','Влияние, п.п.','Макс. абсолютизм','Земля, п.п.','Выдача','Отзыв','Исключает','Rationale'],rows)
    names={r['key']:r['RU'] for r in read(ROOT/'g11/balance.csv')}
    notes=[
    ('Republicanism','Финансирование внутренних улучшений через заём. Остаётся цена кредита.'),
    ('Noble principle','Округа привлекают новые общины и резерв. +15% резерва выше найденных +10%.'),
    ('Authoritarianism / Republicanism','Коалиция проводит бюджет при равенстве. −2 выше найденного −1.'),
    ('Formalized reelection','Суды дают раннее посредничество и сокращают срок сопротивления.'),
    ('Frequent elections','Чиновники ведут переговоры о приёме штатов. +1 репутации не подтверждена в T3.'),
    ('Republicanism','Таможенный доход обеспечивает заём. Сила торговли поднята до +10% по T2 ARA.'),
    ('Noble principle','Арсеналы заказывают продукцию фабрик. Сохранены параметры G11.'),
    ('Noble principle','Списки ускоряют сбор. +15% и −10% превышают найденные +10% и −5%.'),
    ('Noble principle','Береговая служба казначейства готовит экипажи. Специализация для портов.')]
    out=[]
    for (t,k,gate,*_), (ref,note) in zip(institution_data(),notes,strict=True):
        routes=', '.join(x for x,(_,s) in ROUTES.items() if k in s)
        out.append([k,t,names[k],mods(reform(k)),routes or 'только модификаторы',ref,gate,note])
    table(DOC/'reforms.csv',['ID','T','Реформа','Стенд','Расширение P3','Сравнение в обычной республике','Доступ после акта','Обоснование и границы'],out)
if __name__=='__main__':ideas();domestic()
