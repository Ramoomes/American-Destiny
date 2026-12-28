"""G10-A. Country view projection. No game timers or UI state."""
from pathlib import Path
import json, re, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT/'v24'))
from package import localise
from domain import ENTRY, HOUSE
from congress import RIFT, flag, mod, no

LEDGER = json.loads((ROOT/'v24/transactions.json').read_text())
FED, REP = [flag('ad_v12_'+p+'_program') for p in ('federalist','republican')]
LAWS = flag('ad_federal_laws_rewarded')
MARS, PORT = [mod('ad_exp_law_'+k) for k in ('federal','commercial')]
CONV = flag('ad_v04_union_convention')
DONE = flag('ad_v04_union_resolved')
CRISIS = flag('ad_v04_union_crisis')
TOGETHER = 'AND = { %s }'
ASSETS = {'board':(480,512), 'bill':(216,32), 'link':(144,32)}
for prefix in ('house','rift'):
    ASSETS.update({prefix+str(i):(216,12) for i in range(5)})


def exact(expr, i):
    return expr%i+' '+no(expr%(i+1))


def loc(rows,lang):
    return b'\xef\xbb\xbfl_english:\n'+localise(rows,lang)


def panel(x=535,y=64):
    rows, controls, custom, layout = {}, [], [], []
    def put(key,kind,pos,size,when='',pair=None,texture=None,tip=None,guard='',action=''):
        name='ad_g10_'+key
        assert name not in {v[0] for v in layout}
        layout.append((name,kind,*pos,*size,texture))
        typ={'text_box':'instantTextBoxType','icon':'iconType','button':'guiButtonType'}[kind]
        props=f'name = "{name}" scripted = yes position = {{ x = {pos[0]} y = {pos[1]} }}'
        rule=f'name = {name} potential = {{ {when or "always = yes"} }}'
        if pair:rows[name+'_label']=pair
        if tip:
            rows[name+'_tt']=tip
            rule+=f' tooltip = {name}_tt'
        if kind=='icon':
            props+=f' spriteType = "GFX_ad_g10_{texture}"'
        elif kind=='text_box':
            props+=f' font = "vic_18" text = "{name}_label" maxWidth = {size[0]} maxHeight = {size[1]} format = centre'
        else:
            props+=f' quadTextureSprite = "GFX_ad_g10_{texture}" buttonText = "{name}_label" buttonFont = "vic_18"'
            rule+=f' trigger = {{ {guard} }} effect = {{ if = {{ limit = {{ {ENTRY} }} {action} }} }}'
        controls.append(f'    {typ} = {{ {props} }}')
        custom.append(f'custom_{kind} = {{ {rule} }}')
    def line(k,x,y,w,choices):
        # Ordered, mutually exclusive. Multiple true predicates never overprint.
        previous=[]
        for i,(condition,en,ru) in enumerate(choices):
            when=' '.join(previous+[condition])
            put(k+str(i),'text_box',(x,y),(w,21),when,(en,ru))
            if condition:previous.append(no(TOGETHER%condition))
    put('title','text_box',(80,15),(320,22),pair=('CONGRESS','КОНГРЕСС США'),
        tip=('One sitting every 730 days. At either extreme the next sitting opens in deadlock.',
             'Созыв каждые 730 дней. При влиянии 0 или 4 следующее заседание начнётся с тупика.'))
    for k,col,expr,en,ru in [('house',20,HOUSE,'Federal power','Влияние центра'),('rift',244,RIFT,'Union strain','Раскол Союза')]:
        for i in range(5):
            test=exact(expr,i)
            put(k+str(i),'icon',(col,69),(216,12),test,texture=k+str(i))
            put(k+'value'+str(i),'text_box',(col,46),(216,21),test,(f'{en}   {i}/4',f'{ru}   {i}/4'))
    line('majority',20,87,216,[(mod('ad_21_impasse'),'House in deadlock','Тупик в Палате'),
        (HOUSE%3,'Federal majority','Перевес центра'),(HOUSE%2,'Divided House','Равновесие'),('','State majority','Перевес штатов')])
    line('party',244,87,216,[(FED,'Federalists','Федералисты'),(REP,'Dem. Republicans','Республиканцы'),('','No programme','Нет программы')])
    line('warning',16,114,448,[(DONE,'Union settlement reached','Кризис урегулирован'),
        (CRISIS,'Crisis in progress. Review the settlement.','Кризис Союза. Проверьте условия мира.'),
        (flag('ad_21_break'),'The convention has locked in the split','Конвент закрепил раскол'),
        (CONV,'Convention convened','Конвент созван'),
        (RIFT%3,'Danger of rupture at the convention','На конвенте грозит раскол'),
        ('','A compromise is still possible','Компромисс ещё возможен')])
    line('law',16,140,448,[(MARS,'In force · Federal marshals','В силе · Маршалы'),(PORT,'In force · Port duties','В силе · Портовые сборы'),
        ('','No annual act in force','Годовой акт не принят')])
    for k,col,en,ru in [('bond',20,'Bonds','Облигации'),('compact',244,'Road pact','Пакт о дорогах')]:
        line(k+'term',col,161,216,[(mod('ad_21_'+k),en+' · active',ru+' · в силе'),
            (flag('ad_21_'+k+'_done'),en+' · expired',ru+' · истёк'),('',en+' · pending',ru+' · проект')])

    # Each reason is derived from an actual prerequisite and suppressed on success.
    laws=(no(LAWS),'Pass federal laws','Нужны законы')
    peace=('is_at_war = yes','At war','Идёт война')
    stab=(no('stability = 1'),'Stability below 1','Стабильность ниже 1')
    annual=('OR = { '+MARS+' '+PORT+' }','Annual act in force','Уже есть акт')
    chosen=('OR = { '+FED+' '+REP+' }','Already chosen','Выбор сделан')
    def bill(k,index,en,ru,why,tip,when=''):
        col=20+224*(index%2)
        top=192+57*(index//2)
        tx=LEDGER[k]
        price,=re.findall(r'add_treasury = -(\d+)',tx['effect'])
        assert re.search(r'\btreasury = '+price+r'\b',tx['allow'])
        gate='ad_24_can_'+k+' = yes'
        put('pay_'+k,'button',(col,top),(216,32),when,(en+' · '+price,ru+' · '+price),
            'bill',tip,gate,'ad_24_do_'+k+' = yes')
        if index==6 and k!='caucus_0':return
        if index==6:gate='OR = { '+' '.join(f'ad_24_can_caucus_{i} = yes' for i in range(5))+' }'
        line('reason'+str(index)+'_',col,top+33,216,[(gate,'Ready','Доступно'),*why,
             (no('treasury = '+price),'Short of funds','Мало денег'),('','Check requirements','См. условия')])
    bill('federal',0,'Marshals','Маршалы',[laws,annual,peace,stab,(no(HOUSE%2),'Power below 2','Влияние ниже 2')],
         ('Power +1. Lower unrest for 365 days.','Влияние +1. Меньше беспорядков на 365 дней.'))
    bill('commercial',1,'Port duties','Сборы',[laws,annual,peace,stab,(HOUSE%3,'Power above 2','Влияние выше 2')],
         ('Power -1. Trade efficiency +2.5% for 365 days.','Влияние -1. Эффективность торговли +2,5% на 365 дней.'))
    bill('bond',2,'Issue bonds','Заём',[laws,(flag('ad_21_bond_done'),'Already issued','Уже выпущены'),
         (no(flag('ad_public_credit_rewarded')),'Need public credit','Нужен госкредит'),(no(HOUSE%3),'Power below 3','Влияние ниже 3')],
         ('Faster construction at higher interest for 1825 days. Power returns to 2.','На 1825 дней ускоряет стройку и повышает ставку. Влияние вернётся к 2.'))
    bill('compact',3,'Road pact','Пакт о дорогах',[laws,(flag('ad_21_compact_done'),'Already signed','Уже подписан'),
         (HOUSE%2,'Need power 0 or 1','Нужно 0 или 1'),(no('ad_v09_registered_3 = yes'),'Check three states','Проверьте 3 штата')],
         ('Three qualifying original states. Faster movement, lower tax for 1825 days. Power returns to 2.',
          'Нужны три первых штата с национальными опорами. На 1825 дней движение быстрее, налог ниже. Влияние вернётся к 2.'))
    for j,k,en,ru,tip in [(4,'federalist','Federalists','Федералисты',('One choice. Power +1.','Один выбор. Влияние +1.')),
                           (5,'republican','Republicans','Республиканцы',('One choice. Power -1.','Один выбор. Влияние -1.'))]:
        bill(k,j,en,ru,[chosen,laws,peace,stab],tip)
    for i in range(5):
        bill('caucus_'+str(i),6,'Conference','Совещание',[peace,(mod('ad_21_conference'),'In recess','Перерыв'),
             (exact(HOUSE,2)+' '+no(RIFT%1),'No dispute','Спора нет')],
             ('Power returns to 2. Strain -1, tax -1% for 1825 days.','Влияние вернётся к 2. Раскол -1, налог -1% на 1825 дней.'),exact(HOUSE,i))
    bill('mediation',7,'Mediation','Посредничество',[(CONV,'Too late','После конвента'),
        (flag('ad_21_mediation_done'),'Already used','Уже проведено'),peace,(no(RIFT%2),'Strain below 2','Раскол ниже 2')],
        ('Once before the convention. Power returns to 2, strain -2.','Один раз до конвента. Влияние вернётся к 2, раскол -2.'))
    for j,(event,en,ru) in enumerate([(4000,'Record','Журнал'),(4012,'Surveys','Изыскания'),(4002,'Union','Союз'),
                                       (4500,'States','Штаты'),(4030,'Charters','Хартии'),(4031,'Migration','Миграция')]):
        put('go_'+str(event),'button',(16+152*(j%3),431+36*(j//3)),(144,32),'',(en,ru),'link',
            ('Open the record at no cost.','Открыть раздел бесплатно.'),ENTRY,f'country_event = {{ id = american_destiny.{event} }}')
    gui=f'''windowType = {{
    name = "ad_g10_panel" scripted = yes
    position = {{ x = {x} y = {y} }} size = {{ x = 480 y = 512 }}
    iconType = {{ name = "ad_g10_board" spriteType = "GFX_ad_g10_board" position = {{ x = 0 y = 0 }} }}
'''+ '\n'.join(controls)+'\n}\n'
    root=f'custom_window = {{ name = ad_g10_panel potential = {{ {ENTRY} }} }}'
    gfx='spriteTypes = {\n'+''.join(f'    spriteType = {{ name = "GFX_ad_g10_{k}" texturefile = "gfx/interface/ad_g10_{k}.dds" }}\n' for k in ASSETS)+'}\n'
    return gui,root+'\n'+'\n'.join(custom)+'\n',gfx,rows,layout
