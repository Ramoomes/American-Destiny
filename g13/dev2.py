"""Live explanations from actual guards, never duplicate a payment or store state."""
import re
from context import *
from collections import OrderedDict

# A stable diagnostic event namespace; 5300–5399 is unused by G09–G12.
SECTORS={'fur':('Fur posts','Меховые фактории','fur','меха'), 'steel':('Ironworks','Металлургия','iron','железо'), 'ford':('Assembly shops','Сборочные цеха','cloth','сукно'), 'standard':('Naval stores','Морские склады','naval_supplies','корабельные снасти')}
NAMES={'bond':('Federal bonds','Федеральные облигации'),'compact':('Road compact','Дорожный пакт'),'commercial':('Port charges','Портовые сборы'),'federal':('Federal marshals','Федеральные маршалы'),'federalist':('Federalist programme','Программа федералистов'),'republican':('Republican programme','Программа республиканцев'),'mediation':('Senate mediation','Посредничество Сената'),'migration_expand':('Expand the Irish centre','Расширить ирландский центр'),'migration_fund':('Migrant relief','Помощь переселенцам'),'survey_bill':('Survey bill','Закон об изысканиях'),'union_convention':('Convention','Конвент'),'union_settlement':('Crisis settlement','Урегулирование кризиса'),'emancipation':('Emancipation','Освобождение'),'reconstruction':('Reconstruction','Реконструкция'),'rights':('Civil rights','Гражданские права')}
for i in range(5):NAMES['caucus_'+str(i)]=('Conference, influence '+str(i),'Совещание, влияние '+str(i))
for k,(en,ru,_,_) in SECTORS.items():
    for prefix,a,b in [('charter','Charter','Хартия'),('invest','Investment','Вложения'),('cancel','Cancel charter','Отзыв хартии'),('scale','Expansion','Расширение')]: NAMES[prefix+'_'+k]=(a+' · '+en,b+' · '+ru)
NAMES.update({'slots_2':('Second charter slot','Второй слот хартий'),'slots_3':('Third charter slot','Третий слот хартий'),'export_credit':('Export credit','Экспортный кредит')})
CULTURES={'english':('English','Английская'),'scots':('Scots','Шотландская'),'irish':('Irish','Ирландская'),'german':('German','Немецкая'),'french':('French','Французская'),'dutch':('Dutch','Нидерландская'),'spanish':('Spanish','Испанская'),'italian':('Italian','Итальянская'),'chinese':('Chinese','Китайская'),'nordic':('Nordic','Скандинавская'),'polish':('Polish','Польская'),'jewish':('Jewish','Еврейская'),'japanese':('Japanese','Японская'),'freed':('Freedpeople','Вольноотпущенники'),'native':('Native communities','Коренные общины'),'ocean':('Pacific communities','Тихоокеанские общины')}
for k,(en,ru) in CULTURES.items():NAMES['petition_'+k]=(en+' petition',ru+' петиция')

def serialize(n):
    if n.group:return (f'{n.key} {n.op} ' if n.key else '')+'{ '+' '.join(serialize(c) for c in n.children())+' }'
    value=n.value
    # Actual guards in this project are identifiers/numbers. Preserve quoted text if any.
    if not re.fullmatch(r'[^\s{}="#]+',value):value='"'+value.replace('"','\\"')+'"'
    return (f'{n.key} {n.op} ' if n.key else '')+value

def reason(n,k):
    # All displayed tests are copied from the parsed current actual handler/decision.
    a,v=n.key,n.value
    if a=='treasury':return f'Treasury below {v} ducats',f'В казне меньше {v} дукатов'
    if a=='is_at_war':return 'Peace is required','Требуется мирное время'
    if a=='stability':return f'Stability below {v}',f'Стабильность ниже {v}'
    if a=='tag':return 'Only the United States','Только для США'
    if a=='ai':return 'Player action only','Только действие игрока'
    if a=='has_country_flag':
        if v=='ad_g2_federal_act_done':return 'Federal Act not adopted','Федеральный акт не принят'
        if v.endswith('_rewarded'):return 'Required mission not completed; see original decision','Не выполнена необходимая миссия; смотрите исходное решение'
        return 'Required programme or record missing','Не выполнена обязательная программа или регистрация'
    if a=='has_country_modifier':return 'Required programme is not active','Не действует необходимая программа'
    if a=='any_owned_province' or a=='num_of_owned_provinces_with':
        if k.startswith(('charter_','invest_','scale_')):
            sec=SECTORS[k.split('_')[-1]];return f'No owned core city producing {sec[2]}',f'Нет своего национального города с товаром: {sec[3]}'
        return 'No eligible province or supplier','Нет подходящей провинции или поставщика'
    if a=='owns_core_province':return f'Required owned core province {v}','Не принадлежит необходимая национальная провинция '+v
    if a=='check_variable':
        label=('Federal influence','Влияние центра') if n.scalar('which')=='ad_21_house' else ('Union strain','Раскол Союза')
        return f'{label[0]} below {n.scalar("value")}',f'{label[1]} ниже {n.scalar("value")}'
    if a=='OR' and k.startswith('charter_'):return 'All available charter slots are occupied','Все доступные слоты хартий заняты'
    if a=='NOT' and len(n.children())==1:
        child=n.children()[0]
        if child.key=='has_country_modifier':
            if child.value.endswith('_cooldown'):return 'Charter cooldown has not expired','Перерыв после хартии ещё не закончился'
            if child.value.startswith('ad_exp_company_'):return 'Charter already active','Хартия уже действует'
            return 'Conflicting active modifier or waiting period','Действует несовместимый эффект или срок ожидания'
        if child.key=='has_country_flag':
            if child.value=='ad_v2_underwritten':return 'The single strategic investment is already recorded','Единственное стратегическое вложение уже зарегистрировано'
            return 'One-time action already recorded or incompatible route chosen','Разовое действие уже записано или выбран несовместимый путь'
        if child.key=='num_of_loans':return 'Too many outstanding loans','Слишком много действующих займов'
        if child.key=='check_variable':return 'Political threshold exceeded','Превышен допустимый политический порог'
    if a=='OR':return 'None of the alternative political, territorial or reform conditions is satisfied','Не выполнено ни одно из альтернативных политических, территориальных условий или условий реформ'
    if a and a.isdigit():return 'Required conditions in province '+a,'Не выполнены условия в провинции '+a
    return 'Additional condition not satisfied; see the national decision tooltip','Не выполнено дополнительное условие; смотрите подсказку государственного решения'

def replace_event(s,eid,option_lines):
    # Identify the top-level event by its unique id, then splice before its closing brace.
    hit=re.search(r'(?m)^\s*id = american_destiny\.'+str(eid)+r'\s*$',s)
    if not hit:raise ValueError(f'event {eid} absent')
    start=s.rfind('country_event = {',0,hit.start());assert start>=0
    at=start+len('country_event = {');depth=1
    while depth:
        depth+=(s[at]=='{')-(s[at]=='}');at+=1
    return s[:at-1]+'\n'+'\n'.join(option_lines)+'\n'+s[at-1:]

def apply(files,lang):
    pages=files[H].decode('ascii')
    pages=re.sub(r'(?m)^    option = \{ name = ad_13_check_[^\n]*\}\n','',pages)
    base=parse(files[T].decode('ascii'))
    src=OrderedDict();links={}
    for page in parse(pages).children('country_event'):
        eid=int(page.scalar('id').split('.')[-1])
        for opt in page.children('option'):
            for ch in opt.children():
                if ch.key and ch.key.startswith('ad_24_do_'):
                    k=ch.key.removeprefix('ad_24_do_');assert k not in src
                    src[k]=base.first('ad_24_can_'+k).children();links[k]=eid
    assert set(src)==set(LEDGER)
    extra={}
    for k in SECTORS:
        extra['cancel_'+k]=('decisions/ad_institutions.txt','ad_exp_company_'+k+'_cancel',4040+list(SECTORS).index(k))
        extra['scale_'+k]=('decisions/ad_21.txt','ad_21_scale_'+k,4040+list(SECTORS).index(k))
    extra.update({'slots_2':('decisions/ad_institutions.txt','ad_exp_unlock_slots_2',4030),'slots_3':('decisions/ad_institutions.txt','ad_exp_unlock_slots_3',4030),'export_credit':('decisions/ad_v2_credit.txt','ad_v2_export_credit',4030)})
    for k in CULTURES: extra['petition_'+k]=('decisions/ad_21.txt','ad_21_petition_'+k,None)
    for k,(path,name,eid) in extra.items():
        if path not in files and k=='export_credit':continue # original Safe lacks export credit
        d=parse(files[path].decode()).first('country_decisions').first(name)
        if d is None:raise ValueError(name)
        src[k]=d.first('potential').children()+d.first('allow').children();links[k]=eid
    assert len(src) in (54,55),len(src)
    labels={'ad_13_close':('Close without spending','Закрыть без расходов'),'ad_13_eligible':('All displayed conditions are met; use the original action','Все показанные условия выполнены; используйте исходное действие'),'ad_13_info':('The first unmet condition is shown. Viewing changes nothing. Reopen after fixing it; the real action rechecks the whole guard.','Показано первое невыполненное условие. Просмотр ничего не меняет. После устранения причины откройте заново; действие повторно проверяет все условия.')}
    events=['namespace = american_destiny'];options={};index={};catalog={}
    for i,(k,clauses) in enumerate(src.items()):
        eid=5300+i;index[k]=eid;name='ad_13_'+k;clause=[serialize(n) for n in clauses]
        labels[name]=NAMES[k]; labels['ad_13_check_'+k]=('Requirements · '+NAMES[k][0],'Условия · '+NAMES[k][1]);
        ev=[f'country_event = {{ id = american_destiny.{eid} title = {name} desc = ad_13_info picture = ad_21_event_2101_eventPicture is_triggered_only = yes trigger = {{ {ENTRY} }}']
        guards=[]
        for j,(n,expr) in enumerate(zip(clauses,clause)):
            label=name+'_r'+str(j);labels[label]=reason(n,k)
            # At most one condition status is visible; no effects, state, cost or timers.
            test=' '.join(guards+[no(expr)]);ev.append(f' option = {{ name = {label} trigger = {{ {test} }} }}');guards.append(expr)
        ev.append(' option = { name = ad_13_eligible trigger = { '+' '.join(guards)+' } }')
        ev.append(' option = { name = ad_13_close }\n}');events.append('\n'.join(ev));catalog[k]={'event':eid,'guard':clause,'original_decision':LEDGER.get(k,{}).get('decision',extra.get(k,('','',None))[1])}
        if links[k] is not None:
            gate=''
            if k in LEDGER:
                gate=no('ad_24_can_'+k+' = yes')
                if k.startswith('caucus_'):
                    h=int(k[-1]);gate+=' '+f'check_variable = {{ which = ad_21_house value = {h} }} '+no(f'check_variable = {{ which = ad_21_house value = {h+1} }}')
            expr=f' trigger = {{ {gate} }}' if gate else ''
            options.setdefault(links[k],[]).append(f'    option = {{ name = ad_13_check_{k}{expr} country_event = {{ id = american_destiny.{eid} }} }}')
    # Two pages, eight petitions per page. All entries link to the same read-only predicate inspector.
    for i,keys in enumerate([list(CULTURES)[:8],list(CULTURES)[8:]]):
        eid=5380+i;title=f'ad_13_petitions_{i}';labels[title]=(f'Migration petitions {i+1}/2',f'Миграционные петиции {i+1}/2')
        ev=[f'country_event = {{ id = american_destiny.{eid} title = {title} desc = ad_13_info picture = ad_21_event_2101_eventPicture is_triggered_only = yes trigger = {{ {ENTRY} }}']
        for culture in keys:
            k='petition_'+culture;ev.append(f' option = {{ name = ad_13_check_{k} country_event = {{ id = american_destiny.{index[k]} }} }}')
        ev.append(' option = { name = ad_13_close }\n}');events.append('\n'.join(ev));labels[f'ad_13_check_petitions_{i}']=labels[title];options.setdefault(4031,[]).append(f'    option = {{ name = ad_13_check_petitions_{i} country_event = {{ id = american_destiny.{eid} }} }}')
    for eid,lines in options.items():pages=replace_event(pages,eid,lines)
    files[H]=pages.encode('ascii');files['events/ad_13_explain.txt']=('\n'.join(events)+'\n').encode('ascii');files['localisation/ad_13_explain_l_english.yml']=loc(labels,lang)
    return catalog
