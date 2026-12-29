from deck import *
from lands15 import regions,eligible,marked
from republic import reward
def awards(add,layers):
    rows=[]
    for k,name,one,two,desc in [
        ('charter','Written charter|Писаная хартия',reward('constitution'),f('confirmed'),'Constitution and judges|Конституция и судьи'),
        ('equal','Equal standing|Равноправие',reward('emancipation'),reward('civil_rights'),'Emancipation and rights|Освобождение и права'),
        ('map','Passes and posts|Перевалы и почта',f('compact'),f('mail'),'Guides and mail|Проводники и почта'),
        ('schools','A place to study|Право учиться',reward('public_education'),f('college'),'Schools and engineers|Школы и инженеры'),
        ('markets','Two oceans|Два океана',reward('pacific_commerce'),reward('global_markets'),'Pacific and markets|Тихий океан и рынки'),
        ('peace','Continental accord|Согласие',reward('hemisphere_policy'),f('summit'),'Doctrine and summit|Доктрина и саммит')]:
        if k=='peace' and 'foreign' not in layers:continue
        modes=[(f('award_'+k),'Earned · 2/2|Получено · 2/2'),(allof(one,two),'Ready · 2/2|Готово · 2/2'),(join(one,two),'In progress · 1/2|В работе · 1/2'),(YES,'Locked · 0/2|Закрыто · 0/2')]
        rows.append(link(name,desc,6240,'Journal|Журнал',modes))
    add(4,'history','History · Distinctions|История · Достижения',*rows[:4])
    add(4,'alternate','Alternate · Distinctions|Иной путь · Достижения',*rows[4:])
def provincial(panel,layers):
    panel.host='province_window'
    panel.page='province'
    for s,ids in regions(layers).items():
        for p in ids:
            base=f'province_id = {p} owned_by = USA controlled_by = USA FROM = {{ {ENTRY} }} owner = {{ {ENTRY} {marked(p)} }}'
            for i,(k,label,tip,cost) in enumerate([
                ('school_'+str(p),'District school · 35|Школа округа · 35','Peace, core city, administration, no withdrawal. Once.|Мир, национальный город, администрация до вывода войск. Один раз.',35),
                ('works_'+s,'Regional repairs · 50|Ремонт группы · 50','Pays once for all eligible districts in '+s.upper()+'.|Оплачивает все подходящие округа штата '+s.upper()+' за один раз.',50)]):
                r=TX[k]
                vis=base+(' owner = { '+eligible(p)+' }' if i else '')
                panel.put('local_'+k+('_'+str(p) if i else ''),'button',15,95+36*i,216,32,vis,label,'GFX_ad_15_bill','owner = { '+r['guard']+' = yes }','owner = { '+r['handler']+' = yes }',tip,cost,5202 if i else 6200)
