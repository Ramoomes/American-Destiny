"""Country events invoked only by decisions. Local interventions require current control."""
from panel import ENTRY,flag,no
from union import IDS,holds,marked,SPLIT,REVIEW

def timed(key,days):
    return f'add_province_modifier = {{ name = ad_g11_{key} duration = {days} }}'

def local(action):
    return ' '.join(f'if = {{ limit = {{ {holds(p)} {marked(p)} }} {p} = {{ {action} }} }}' for p in IDS)

MODS={
 'ruin':('Damaged bridges','Разрушенные мосты','local_tax_modifier = -0.20 local_production_efficiency = -0.25 local_unrest = 3'),
 'garrison':('Military district','Военный округ','local_tax_modifier = -0.10 local_unrest = 1 local_production_efficiency = -0.10'),
 'devolution':('County administration','Власть округов','local_production_efficiency = -0.15 local_unrest = 2'),
 'codes':('Discriminatory labour codes','Дискриминация в трудовых законах','local_unrest = 3 local_production_efficiency = -0.10'),
 'survey':('Land petitions','Земельные тяжбы','local_tax_modifier = -0.10 local_unrest = 1'),
 'protection':('Federal election observers','Наблюдатели на выборах','local_unrest = -1'),
 'withdrawal':('Intimidation at the polls','Запугивание на выборах','local_unrest = 2 local_tax_modifier = -0.10')}
def content():
    labels={'ad_g11_'+k:v[:2] for k,v in MODS.items()}
    mods=''.join(f'ad_g11_{k} = {{ {v[2]} }}\n' for k,v in MODS.items())
    events=['namespace = american_destiny']
    def add(n,title,desc,gate,actions):
        key='ad_g11_e'+str(n)
        labels[key+'_t']=title
        labels[key+'_d']=desc
        enabled=' '.join([ENTRY,SPLIT,gate,no(flag(key+'_done'))])
        parts=[f'country_event = {{ id = american_destiny.{n} title = {key}_t desc = {key}_d picture = ad_21_event_2111_eventPicture is_triggered_only = yes trigger = {{ {enabled} }}']
        for i,(text,req,action) in enumerate(actions):
            name=key+'_'+str(i)
            labels[name]=text
            parts.append(f' option = {{ name = {name} trigger = {{ {req} }} if = {{ limit = {{ {enabled} {req} }} set_country_flag = {key}_done {action} }} }}')
        events.append('\n'.join(parts)+'\n}')
    close='clr_country_flag = ad_g11_pending set_country_flag = ad_g11_hearing '
    add(5110,('A contract signed under guard','Договор под конвоем'),
        ('Freed families challenge labour codes that punish leaving a plantation. Teachers have copied the contracts. The Bureau can take testimony, but who will hear claims to the land?',
         'Семьи вольноотпущенников оспаривают законы, по которым за уход с плантации полагается наказание. Учителя сняли копии договоров. Бюро может собрать показания, но кто рассмотрит права семей на землю?'),
        flag('ad_g11_pending')+' '+no(REVIEW),[
        (('Use the Bureau and fund land hearings for 60','Поручить Бюро земельные слушания за 60'),flag('ad_freedmen_done')+' treasury = 60',close+'add_treasury = -60 set_country_flag = ad_g11_reviewed '+local(timed('survey',730))),
        (('Send circuit judges for 100','Послать окружных судей за 100'),'treasury = 100',close+'add_treasury = -100 set_country_flag = ad_g11_reviewed '+local(timed('survey',1095))),
        (('Leave enforcement to county sheriffs','Оставить исполнение шерифам'),'always = yes',close+local(timed('codes',2190)))])
    clear='remove_province_modifier = ad_g11_garrison remove_province_modifier = ad_g11_devolution '
    add(5111,('The last detachment','Последний отряд'),
        ('Election workers report armed threats. State officials promise order, yet segregated schools and voter intimidation could outlast the garrison. School registers help identify excluded families.',
         'Члены избирательных комиссий сообщают об угрозах. Власти штатов обещают порядок, но сегрегация школ и запугивание избирателей могут пережить гарнизон. По школьным спискам можно найти семьи, лишённые голоса.'),
        flag('ad_g11_withdrawn')+' '+flag('ad_v04_rights_act'),[
        (('Protect voters through school networks for 40','Защитить избирателей через школы за 40'),flag('ad_schools_done')+' '+flag('ad_g11_reviewed')+' treasury = 40','add_treasury = -40 '+local(clear+timed('protection',3650))),
        (('Retain civilian observers for 80','Оставить гражданских наблюдателей за 80'),'treasury = 80','add_treasury = -80 '+local(clear+timed('protection',1825))),
        (('Withdraw without monitors','Вывести войска без наблюдателей'),'always = yes',local(clear+timed('withdrawal',1825)))])
    return '\n'.join(events)+'\n',mods,labels
