"""Unapproved tag and native disaster prototypes. Never part of either distribution."""
def apply(m):
    if not m.labs:return
    if m.SAFE or 'crisis' in m.off:raise ValueError('Lab requires Experimental and crisis')
    if 'disaster' in m.labs:
        m.tr('ad_21_sectional',('Sectional rupture','Раскол Союза'))
        m.files['common/disasters/ad_21.txt']='''ad_21_sectional = {
    potential = { tag = USA has_country_flag = ad_g2_federal_act_done }
    can_start = { NOT = { has_country_flag = ad_v04_union_resolved } check_variable = { which = ad_21_rift value = 3 } }
    can_stop = { OR = { has_country_flag = ad_v04_union_resolved NOT = { check_variable = { which = ad_21_rift value = 3 } } } }
    can_end = { OR = { NOT = { tag = USA } has_country_flag = ad_v04_union_resolved NOT = { check_variable = { which = ad_21_rift value = 2 } } } }
    progress = { modifier = { factor = 4 check_variable = { which = ad_21_rift value = 3 } } }
    modifier = { global_unrest = 1 global_tax_modifier = -0.08 }
    on_start = american_destiny.2600
    on_end = american_destiny.2601
}
'''
        m.event(2600,('State delegations walk out','Делегации покидают зал'),('The Senate cannot agree on slavery in the territories. A convention or mediation can end the walkout.','Сенат не пришёл к согласию о рабстве на территориях. Созовите съезд или проведите переговоры.'),[(('Prepare the chambers','Подготовить палаты'),'add_stability = -1','')])
        m.event(2601,('Delegates return','Возвращение делегатов'),('The walkout is over. Emancipation still requires legislation.','Бойкот завершён. Для отмены рабства потребуется отдельный закон.'),[(('Resume hearings','Возобновить слушания'),m.put('rift',1),'')])
    if 'secession' not in m.labs:return
    # Arbitrary lab tag, no assertion about the vanilla tag catalogue.
    m.files['common/country_tags/ad_21.txt']='ADS = "countries/AD_Separation.txt"\n'
    m.files['common/countries/AD_Separation.txt']='graphical_culture = westerngfx\ncolor = { 109 112 128 }\n'
    m.files['history/countries/ADS - Separation.txt']='government = republic\ngovernment_rank = 1\ntechnology_group = western\nprimary_culture = american\nreligion = protestant\ncapital = 932\n'
    m.label('ADS','Confederate States','Конфедеративные Штаты')
    m.label('ADS_ADJ','Confederate','Конфедеративн.')
    area=(932,2542,2537)
    owns=' '.join(f'owns_core_province = {n}' for n in area)
    eligible=owns+' '+' '.join(f'{n} = {{ is_capital = no is_city = yes }}' for n in area)
    eligible+=' NOT = { exists = ADS } is_at_war = no is_subject = no'
    m.act('secede',('LAB — secession vote','LAB — голосование об отделении'),('A slaveholding bloc secedes in three experimental districts. Use only a disposable save.','Сторонники рабовладения отделяют три экспериментальных округа. Только для одноразового сохранения.'),m.flag('v04_union_crisis'),eligible,' '.join(f'{n} = {{ add_core = ADS }}' for n in area)+' release = ADS '+m.call(2610,7),'OR = { province_id = 932 province_id = 2542 province_id = 2537 }')
    m.event(2610,('The arsenals change hands','Арсеналы переходят из рук в руки'),('The secessionists claim the coastal arsenals. Contest the break or recognise separation without surrendering the emancipation bill.','Сепаратисты захватили береговые арсеналы. Оспорьте раскол или признайте отделение, сохранив законопроект об освобождении.'),
      [(('Fight for reunion','Начать войну за воссоединение'),'declare_war_with_cb = { who = ADS casus_belli = cb_reconquest war_goal_province = 932 }','ADS = { is_subject = no owns = 932 } 932 = { is_core = USA } is_at_war = no'),
       (('Recognise separation','Признать отделение'),m.setf('21_partition')+' add_prestige = -10','')],'exists = ADS')
    m.act('restore',('Readmit the breakaway districts','Вернуть отделившиеся округа'),('Recover all three districts by a peace treaty before restoring the courts.','Верните три округа по мирному договору до восстановления судов.'),m.flag('21_secede_done')+' '+m.notf('21_partition'),owns+' is_at_war = no NOT = { exists = ADS } treasury = 100','add_treasury = -100 '+m.put('rift',1)+' '+m.setf('v04_union_resolved')+' clr_country_flag = ad_v04_union_crisis '+' '.join(f'{n} = {{ remove_core = ADS }}' for n in area))
