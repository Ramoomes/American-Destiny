"""Joint appropriations tied to institutions already operating in the campaign."""
def apply(m):
    if m.off.intersection({'congress','communities','states','enterprise','west'}):return
    central=m.has('house',3)
    county='NOT = { '+m.has('house',2)+' }'
    works='is_core = ROOT is_city = yes continent = north_america has_province_flag = ad_21_centre '+m.work
    partner='any_owned_province = { '+works+' }'
    route='OR = { ad_21_live_pacific = yes ad_21_live_divide = yes ad_21_live_prairie = yes }'
    m.act('survey_bill',('Vote on the Pacific survey','Голосование о тихоокеанской съёмке'),('Congress must choose who will train the survey parties. A federal contract needs a chartered workshop. Counties can pool resources through a western route. Appropriate 125 ducats.','Конгресс решит, кто подготовит изыскателей. Центру нужна действующая компания и мастерская общины, округам — западный маршрут. Ассигнования составят 125 дукатов.'),m.flag('western_expeditions_rewarded')+' '+m.flag('patent_system_rewarded'),'treasury = 125 is_at_war = no '+m.flag('v04_expedition_completed')+' OR = { '+partner+' '+route+' }','add_treasury = -125 '+m.call(2700),'owned_by = ROOT '+works)
    industry='OR = { has_country_modifier = ad_exp_company_ford has_country_modifier = ad_exp_company_steel }'
    m.event(2700,('The Pacific surveys','Изыскания на Западе'),('Army engineers want interchangeable instruments. County surveyors favour local guides. College naturalists ask for specimens to compare the passes before a route is fixed.','Армейские инженеры просят стандартные приборы. Землемеры округов полагаются на местных проводников. Натуралисты хотят изучить образцы пород, прежде чем выбрать перевал.'),[
      (('Order instruments from the workshops','Заказать приборы у мастерских'),m.setf('22_factory')+' random_owned_province = { limit = { '+works+' } add_base_production = 1 }',central+' '+partner+' '+industry),
      (('Let counties survey the passes','Доверить перевалы округам'),m.setf('22_counties')+' '+m.move('rift',-1),county+' '+route),
      (('Send the specimens to the colleges','Отправить образцы в колледжи'),m.setf('22_science'),'')],m.flag('21_survey_bill_done'))
    p='decisions/ad_21.txt'
    # Defined in acts, before serialization.
    for i,row in enumerate(m.acts):
        if 'ad_21_junction = {' in row:
            m.acts[i]=row.replace('treasury = 240','OR = { treasury = 240 AND = { has_country_flag = ad_22_counties treasury = 180 } }').replace('add_treasury = -240','if = { limit = { has_country_flag = ad_22_counties } add_treasury = -180 } else = { add_treasury = -240 }')
        if 'ad_21_scale_steel = {' in row or 'ad_21_scale_ford = {' in row:
            m.acts[i]=row.replace('OR = { ad_21_live_', 'OR = { has_country_flag = ad_22_factory ad_21_live_')
    m.act('academy',('Publish the western atlas','Издать атлас Запада'),('After the college survey, pay 90 to publish the findings through the Smithsonian collections.','После университетской экспедиции выделите 90 дукатов на публикацию материалов через Смитсоновский институт.'),m.flag('22_science')+' '+m.flag('hist_smithsonian_rewarded'),'treasury = 90 capital_scope = { has_building = university }','add_treasury = -90 capital_scope = { add_base_tax = 1 }','is_capital_of = ROOT')
    m.label('ad_21_e2700_o0','Federal order — qualify steel and textile branches','Федеральный заказ — допуск к расширению металлургии и текстиля')
    m.label('ad_21_e2700_o1','County survey — save 60 on a future junction','Окружная съёмка — экономия 60 на будущем узле')
    m.label('ad_21_e2700_o2','Send specimens and unlock the atlas','Передать образцы и открыть издание атласа')
    if not m.SAFE:
        # Underwriting is suspended while the banks are under receivership.
        m.change('decisions/ad_v2_credit.txt','allow = { treasury = 600','allow = { NOT = { has_country_modifier = ad_21_receivership } treasury = 600')
        m.change('events/ad_v2_credit.txt','USA = { treasury = 600','USA = { NOT = { has_country_modifier = ad_21_receivership } treasury = 600')
