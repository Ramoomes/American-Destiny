"""Source-level ledger. Never add all of these rows."""
import tempfile,contextlib,io,collections,re
from catalog import *
from stage12 import build
from check12 import synthetic
from balance import table
KEYS='colonists global_unrest tolerance_own tolerance_heretic tolerance_heathen administrative_efficiency core_creation development_cost diplomatic_reputation republican_tradition technology_cost idea_cost advisor_cost discipline land_morale global_trade_goods_size_modifier production_efficiency trade_efficiency'.split()
def flatten(node):
    return (node.key+' = ' if node.key else '')+('{ '+' '.join(map(flatten,node.children()))+' }' if node.group else node.value)
def assignments(root):
    gates={};rows=[];effects={}
    for p in sorted((root/'common/event_modifiers').glob('*.txt')):
        for item in parse(p.read_text()).children():
            assert item.key not in effects
            effects[item.key]=[(n.key,n.value) for n in item.children()]
    def visit(n,path,trail=(),conditions=()):
        if n.key in ('add_country_modifier','add_province_modifier','add_permanent_province_modifier'):
            k=n.scalar('name')
            days=n.scalar('duration','-1')
            source=' → '.join(trail)
            period='постоянный' if days=='-1' else 'временный'
            excl='не суммировать повторы ID'
            if any('ad_24_do_' in x for x in trail):
                period='программа P3'
                if 'charter_' in source:excl='слоты 1/2/3, ресурс и откат'
                if 'invest_' in source:excl='одна гарантия, при 3+ займах только squeeze'
                if source in ['ad_24_do_federal','ad_24_do_commercial']:excl='один закон'
                if source in ['ad_24_do_federalist','ad_24_do_republican']:excl='партийные программы по условию P3'
            if 'option' in source:excl='один ответ за вызов'
            if 'ad_12_do_' in source:excl='мера своего округа, администрация по выбору'
            cond=' '.join(conditions) or 'см. источник и вызывающий обработчик'
            gate=gates.setdefault(cond,'G%03d'%(len(gates)+1))
            for key,value in effects[k] or [('marker',0)]:
                rows.append([k,key,value,'страна' if n.key=='add_country_modifier' else 'провинция',period,days,source,gate,excl,path])
            return
        if not n.group:return
        name=n.scalar('id',n.key) if n.key=='country_event' else n.key
        if n.key=='option':name='option '+n.scalar('name','?')
        if n.key not in (None,'effect','country_decisions','immediate'):trail+= (name,)
        for g in n.children():
            if g.key in ('trigger','limit','potential','allow','required_missions','add_treasury','chance'):conditions+=(flatten(g),)
        if n.key and n.key.startswith('ad_24_do_'):
            conditions+=(' '.join(body((root/T).read_text(),n.key.replace('_do_','_can_')).split()),)
        if n.key and n.key.startswith('ad_12_do_'):
            conditions+=(' '.join(body((root/'common/scripted_triggers/ad_12.txt').read_text(),n.key.replace('_do_','_can_')).split()),)
        for g in n.children():visit(g,path,trail,conditions)
    for folder in ['missions','events','decisions','common/scripted_effects','common/on_actions']:
        for p in sorted((root/folder).glob('*.txt')):
            visit(parse(p.read_text()),str(p.relative_to(root)))
    seen={r[0] for r in rows}
    for k in sorted(effects.keys()-seen):
        for m,v in effects[k] or [('marker',0)]:
            rows.append([k,m,v,'?','без прямой выдачи','','','','исключено','common/event_modifiers'])
    table(DOC/'conditions.csv',['Код','Условия, стоимость и ограничения в области выдачи'],[(v,k) for k,v in gates.items()])
    table(DOC/'sources.csv',['ID','Ключ','Ед. EU4','Область','Класс','Дней','Путь вызова','Условия','Совместимость','Файл стенда'],rows)
    print('assignments',len(rows),'gates',len(gates),'issued',len(seen),'unlinked',sorted(effects.keys()-seen))
    return effects

def compare():
    data=read(ROOT/'docs/g11/countries.csv')
    obs=collections.defaultdict(list)
    for row in data:
        m=re.fullmatch(r'(.+?)([-+]\d+)(%?)',row['public_display_effect'])
        if not m:continue
        k,v,p=m.groups()
        if k=='global_trade_goods_size':k+='_modifier'
        if k in KEYS:obs[row['tag']].append((int(row['step0to8']),k,float(v)/(100 if p else 1)))
    for r in read(ROOT/'g11/balance.csv'):
        if r['source']=='NI' and r['modifier'] in KEYS:
            obs['USA G11 '+r['variant']].append((int(r['slot']),r['modifier'],float(r['Strong'])))
    rows=[]
    for formation in [1600,1700,1776]:
        for years,step in [(0,0),(50,3),(100,6),(150,8)]:
            if years+formation>1821:continue
            for tag,o in sorted(obs.items()):
                val=collections.Counter()
                for i,k,v in o:
                    if i<=step:val[k]+=v
                rows.append([formation,years,years+formation,step,tag,*[round(val[k],4) for k in KEYS]])
    table(DOC/'campaign.csv',['Условное образование','Возраст США','Год','Этап NI','Страна']+KEYS,rows)
    print(len(obs),len(rows))
def stress(effects):
    # A witness for each simultaneous set, not a budget to spend.
    inputs=[
      ('Промышленность','US-G03 + US-J04','ad_g11_foundries','shop mint','',{'production_efficiency':.20,'global_trade_goods_size_modifier':.20}),
      ('Закон и рынок','US-H02','ad_g11_customhouse','wharf','ad_exp_law_commercial ad_exp_company_standard',{'trade_efficiency':.20}),
      ('Кредит','US-G01','ad_v2_treasury_reform','clearing','ad_21_bond',{'interest':-.5}),
      ('Порядок','US-C03','ad_v2_joint_reform','schools','ad_exp_law_federal',{'global_unrest':-2}),
      ('Традиция','US-C06','ad_v2_joint_reform','county','',{'republican_tradition':.3}),
      ('Советник','US-J01','ad_g10_appointments','college archives','ad_v2_schools',{'advisor_cost':-.1}),
      ('Допуск культур','US-F02','ad_v2_county_reform','relief','',{'num_accepted_cultures':2}),
      ('Инфраструктура','US-G05','ad_v2_treasury_reform','clearing','ad_v2_steel_capital',{'build_cost':-.15}),
      ('Дипломатия','US-H01','ad_g10_appointments','county','',{'diplomatic_reputation':2})]
    rows=[]
    for case,ni,ref,est,tmp,base in inputs:
        fixed=collections.Counter(base)
        fixed.update(reform(ref))
        for name in est.split():
            rec,=[r for r in PRIV if r[0]==name]
            assert rec[-2] not in est.split()
            fixed.update(rec[-1])
        extra=collections.Counter()
        for item in tmp.split():extra.update({k:float(v) for k,v in effects[item]})
        for k in sorted(set(fixed)|set(extra)):
            rows.append([case,ni,ref,est,tmp,k,round(fixed[k],4),round(extra[k],4),round(fixed[k]+extra[k],4)])
    table(DOC/'stress.csv',['Сценарий','Только проверяемые идеи','Реформа','Права','Временные','Ключ','Без временных','Добавка','Окно совпадения'],rows)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d)
        with contextlib.redirect_stdout(io.StringIO()):build(next(iter(PINS)),synthetic(tmp),tmp/'out')
        effects=assignments(tmp/'out'/MOD)
    compare();stress(effects)
