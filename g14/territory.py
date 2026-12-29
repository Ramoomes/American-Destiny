"""Generate a single G12 war layer with a campaign-specific participation roll."""
from contextlib import ExitStack,contextmanager
from unittest.mock import patch
import union,conflict as c,peace,recovery,reconstruction
from common12 import flag,no,guard,province,any_of,holds,marked
from panel import ENTRY

NAMES=dict(sc='Южная Каролина',ga='Джорджия',fl='Флорида',ms='Миссисипи',
           al='Алабама',la='Луизиана',tx='Техас',va='Вирджиния',ar='Арканзас',
           tn='Теннесси',nc='Северная Каролина')
ROWS=reconstruction.registry()['states']
REG={r['state'].lower():tuple(r['candidate_anchors']) for r in ROWS}
IDS=sum(REG.values(),())
assert len(set(IDS))==len(IDS) and REG.keys()==NAMES.keys()
def joined(p):return flag('ad_14_join_'+str(p))
def eligible(s,p):
    return flag('ad_v09_anchor_'+s)+f' owns_core_province = {p} controls = {p} '+province(p,'is_city = yes is_capital = no')
def unless(p,condition):
    return 'OR = { '+no(joined(p))+' AND = { '+condition+' } }'
READY=' '.join(unless(p,'OR = { NOT = { owns = %d } AND = { %s %s } }'%(p,holds(p),marked(p))) for p in IDS)
RECOVER=' '.join(unless(p,f'owns_core_province = {p} controls = {p}') for p in IDS)
LOCAL=any_of(joined(p)+' owns = '+str(p) for p in IDS)
# 932 is the historical tag's fixed capital. A second state must participate.
START=' '.join([union.DOMESTIC,no('exists = ADS'),union.MONOPOLY,eligible('sc',932),
    any_of(eligible(s,p) for s,ids in REG.items() if s!='sc' for p in ids)])
DISTRICT='OR = { '+' '.join(f'province_id = {p}' for p in IDS)+' }'

def departure():
    add=fix=rollback=check=''
    for s,ids in REG.items():
        for p in ids:
            add+=guard(eligible(s,p),f'set_country_flag = ad_14_join_{p} '+province(p,'add_core = ADS'))+' '
            fix+=guard(joined(p),province(p,guard(no('is_core = USA'),'add_core = USA')))+' '
            rollback+=guard(joined(p),f'clr_country_flag = ad_14_join_{p} '+province(p,'remove_core = ADS'))+' '
            check+=unless(p,province(p,'owned_by = ADS is_core = USA is_core = ADS'))+' '
    # Validate both inclusions. A bad release is quarantined, never repaired by a blind transfer.
    exact=any_of(f'province_id = {p} USA = {{ {joined(p)} }}' for p in IDS)
    check+='ADS = { is_subject = no NOT = { any_owned_province = { NOT = { '+exact+' } } } }'
    setup='ADS = { change_government = republic set_country_flag = ad_12_constituted add_treasury = 80 infantry = 932 infantry = 932 }'
    success='set_country_flag = ad_g10_departed '+setup+' ad_12_open_war = yes'
    release=add+'release = ADS '+guard('exists = ADS',fix+guard(check,success)+' else = { set_country_flag = ad_12_quarantine }')+' else = { '+rollback+' }'
    return guard(c.BOUND+' '+c.SENT,guard(c.FINAL,release)+' clr_country_flag = ad_12_notice clr_country_flag = ad_12_bound')

def victory(data):
    path='common/peace_treaties/ad_12.txt'
    goals='common/wargoal_types/ad_12.txt'
    # Replace the legacy union proposal. Both principals can use their own terms.
    treaties=data[path]
    treaties=treaties[treaties.index('ad_12_independence = {'):]
    for win,lose,key,en,ru in [('USA','ADS','union','Restore the Union','Восстановить Союз'),
        ('ADS','USA','consolidate','Confederate unification (alternate)','Объединение под властью Юга (альтернатива)')]:
        k='ad_12_'+key
        for prefix in ('','CB_ALLOWED_','PEACE_'):c.label(prefix+k,en,ru)
        c.label(k+'_desc','85 war score, enemy capital and at least two occupied cities. No third-party occupation. All opposing lands pass to the victor.',
            'Счёт 85, столица врага и минимум два занятых города. Без оккупации третьими странами. Победитель получает все земли противника.')
        pair=f'tag = {win} is_subject = no FROM = {{ tag = {lose} is_subject = no }} USA = {{ {union.OPEN} }} ADS = {{ has_country_flag = ad_12_constituted }}'
        gate=pair+f''' war_score_against = {{ who = {lose} value = 85 }}
 {lose} = {{ capital_scope = {{ controlled_by = {win} }}
 num_of_owned_provinces_with = {{ value = 2 is_city = yes controlled_by = {win} }}
 NOT = {{ any_owned_province = {{ NOT = {{ OR = {{ controlled_by = {win} controlled_by = {lose} }} }} }} }} }}'''
        act=f'{lose} = {{ every_owned_province = {{ limit = {{ owned_by = {lose} }} cede_province = {win} }} }}'
        if win=='USA':act+=' ad_12_recover = yes'
        else:act+=' set_country_flag = ad_14_confederate_victory'
        treaties+=f'''
{k} = {{
 category = 6 requires_is_allowed = yes warscore_cost = {{ no_provinces = 85 }} warscore_cap = 85
 is_visible = {{ {pair} }} is_allowed = {{ {gate} }}
 effect = {{ {guard(gate,act)} }}
 ai_weight = {{ export_to_variable = {{ variable_name = ai_value value = 0 }} }}
}}'''
    options='ad_12_union ad_12_consolidate ad_12_independence'
    data[goals]=data[goals].replace('ad_12_union }','ALL_TERMS }').replace('ad_12_independence }','ALL_TERMS }').replace('ALL_TERMS',options)
    data[path]=treaties
    return data

@contextmanager
def expand():
    """Scope legacy module constants to one serial build. Restore even on exceptions."""
    with ExitStack() as scope:
        def bind(module,**values):
            scope.enter_context(patch.multiple(module,**values))
        guards=dict(union.GUARDS)
        for key in ('reconstruction','rights'):guards[key]=guards[key].replace(union.READY,READY)
        bind(union,REGIONS=REG,IDS=IDS,START=START,LOCAL=LOCAL,READY=READY,RECOVER=RECOVER,GUARDS=guards)
        bind(reconstruction,REGIONS=REG)
        bind(recovery,IDS=IDS)
        original=c.returns
        def recover():
            raw=original()
            for p in IDS:
                old=f'owns = {p} '+no(marked(p))
                assert raw.count(old)==1
                raw=raw.replace(old,joined(p)+' '+old)
            return raw
        desk=c.desk
        def regions():
            d,t,a,o=desk()
            for row in ROWS:
                s=row['state'].lower()
                c.label('ad_12_works_'+s,row['name']+' (50)',NAMES[s]+' (50)')
            old=no('AND = { '+' '.join('owns = '+str(p) for p in IDS)+' }')
            assert old in t
            t=t.replace(old,no('AND = { '+RECOVER+' }'))
            return d,t,a,o
        oldterms=peace.terms
        def terms():
            c.label('ad_12_e5201_d','Slaveholders seek secession to preserve slavery. Only eligible Union districts join. Choose a government.',
                    'Рабовладельцы добиваются отделения ради сохранения рабства. Участвуют только подходящие округа. Выберите правительство.')
            c.label('ad_12_debate','Hear the petitions. At strain 3 concessions cost stability. At 4 mobilisation may force a split.',
                    'Рассмотрите петиции. При расколе 3 уступки стоят стабильности. При 4 мобилизация может привести к отделению.')
            return victory(oldterms())
        bind(c,REGIONS=REG,IDS=IDS,START=START,FINAL=c.SEVERE+' '+START,DISTRICT=DISTRICT,
             RECOVER=RECOVER,READY=READY,departure=departure,returns=recover,desk=regions)
        bind(peace,IDS=IDS,DISTRICT=DISTRICT,terms=terms)
        yield
