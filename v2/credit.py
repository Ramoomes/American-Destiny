"""Single export credit line, separate from the French diplomatic note."""
def apply(files,label):
    key='ad_v2_export_credit'
    label(key+'_title','Underwrite an allied export contract','Гарантировать экспортный контракт союзника')
    label(key+'_desc','The exchange can finance one allied order outside France. A randomly selected partner must agree. Advance 200 ducats now for 210 in three years. A default loses the principal.','Биржа готова финансировать один союзный заказ за пределами Франции. Случайно выбранный партнёр должен согласиться. Выдайте 200 дукатов под возврат 210 через три года. При дефолте основная сумма будет потеряна.')
    label(key+'_offer','Machinery on credit','Машины в кредит')
    label(key+'_terms','American exporters offer 200 ducats of credit for industrial imports. The Treasury expects 210 in three years. Refusal ends the negotiations without payment.','Американские экспортёры предлагают 200 дукатов на закупку оборудования. Через три года казначейство ожидает 210. Отказ завершит переговоры без выплат.')
    label(key+'_sign','Sign the order','Подписать заказ')
    label(key+'_due','The export bill falls due','Настал срок платежа по векселю')
    label(key+'_notice','The consignment arrived three years ago. Honouring the bill costs 210 ducats. Default cancels the contract and damages our standing.','Поставка состоялась три года назад. Погашение векселя стоит 210 дукатов. Дефолт закроет договор и ударит по репутации страны.')
    label(key+'_pay','Remit 210 ducats','Перечислить 210 дукатов')
    label(key+'_default','Write off the unpaid balance','Списать неоплаченный остаток')
    label(key+'_expiry','The export account is overdue','Экспортный счёт просрочен')
    label(key+'_expired','The grace period has expired. There is no settlement in the exchange ledger. Close the claim and absorb the loss.','Льготный срок истёк. В биржевом реестре нет записи об оплате. Закройте требование и признайте убыток.')
    eligible='alliance_with = USA NOT = { tag = FRA } is_at_war = no is_subject = no NOT = { has_country_flag = ad_v2_import_due }'
    solvent='treasury = 600 is_at_war = no NOT = { num_of_loans = 2 }'
    valid='exists = USA '+eligible+' USA = { '+solvent+' has_country_flag = ad_v2_export_open NOT = { has_country_flag = ad_v2_export_advanced } }'
    due='exists = USA treasury = 210 has_country_flag = ad_v2_import_due USA = { has_country_flag = ad_v2_export_due }'
    files['decisions/ad_v2_credit.txt']=f'''country_decisions = {{
    ad_v2_export_credit = {{
        potential = {{ tag = USA ai = no has_country_flag = ad_ext_buttonwood_exchange_rewarded has_country_flag = ad_strategic_partnerships_rewarded NOT = {{ has_country_flag = ad_v2_export_asked }} }}
        allow = {{ {solvent} any_country = {{ {eligible} }} }}
        effect = {{
            set_country_flag = ad_v2_export_asked
            set_country_flag = ad_v2_export_open
            random_country = {{ limit = {{ {eligible} }} country_event = {{ id = american_destiny.2030 }} }}
            country_event = {{ id = american_destiny.2033 days = 365 }}
        }}
        ai_will_do = {{ factor = 0 }}
    }}
}}
'''
    files['events/ad_v2_credit.txt']=f'''namespace = american_destiny
country_event = {{
    id = american_destiny.2030
    title = {key}_offer
    desc = {key}_terms
    is_triggered_only = yes
    option = {{
        name = {key}_sign
        trigger = {{ {valid} }}
        if = {{
            limit = {{ {valid} }}
            USA = {{
                clr_country_flag = ad_v2_export_open
                set_country_flag = ad_v2_export_advanced
                set_country_flag = ad_v2_export_due
                add_treasury = -200
                country_event = {{ id = american_destiny.2032 days = 1185 }}
            }}
            add_treasury = 200
            set_country_flag = ad_v2_import_due
            country_event = {{ id = american_destiny.2031 days = 1095 }}
        }}
        ai_chance = {{ factor = 60 }}
    }}
    option = {{
        name = ad_v2_refuse
        if = {{ limit = {{ exists = USA }} USA = {{ clr_country_flag = ad_v2_export_open }} }}
        ai_chance = {{ factor = 40 }}
    }}
}}
country_event = {{
    id = american_destiny.2031
    title = {key}_due
    desc = {key}_notice
    is_triggered_only = yes
    trigger = {{ has_country_flag = ad_v2_import_due }}
    option = {{
        name = {key}_pay
        trigger = {{ {due} }}
        if = {{
            limit = {{ {due} }}
            clr_country_flag = ad_v2_import_due
            add_treasury = -210
            USA = {{ clr_country_flag = ad_v2_export_due set_country_flag = ad_v2_export_paid add_treasury = 210 }}
        }}
        else = {{ clr_country_flag = ad_v2_import_due }}
        ai_chance = {{ factor = 90 }}
    }}
    option = {{
        name = {key}_default
        if = {{
            limit = {{ has_country_flag = ad_v2_import_due exists = USA USA = {{ has_country_flag = ad_v2_export_due }} }}
            add_prestige = -8
            USA = {{ clr_country_flag = ad_v2_export_due set_country_flag = ad_v2_export_loss }}
        }}
        clr_country_flag = ad_v2_import_due
        ai_chance = {{ factor = 10 }}
    }}
}}
country_event = {{
    id = american_destiny.2032
    title = {key}_expiry
    desc = {key}_expired
    is_triggered_only = yes
    trigger = {{ has_country_flag = ad_v2_export_due }}
    option = {{
        name = ad_v2_close_option
        if = {{
            limit = {{ has_country_flag = ad_v2_export_due }}
            clr_country_flag = ad_v2_export_due
            set_country_flag = ad_v2_export_loss
            every_country = {{ limit = {{ has_country_flag = ad_v2_import_due }} clr_country_flag = ad_v2_import_due }}
        }}
    }}
}}
country_event = {{
    id = american_destiny.2033
    title = {key}_offer
    desc = {key}_terms
    is_triggered_only = yes
    hidden = yes
    trigger = {{ has_country_flag = ad_v2_export_open }}
    immediate = {{ clr_country_flag = ad_v2_export_open }}
}}
'''
