# Mission blueprint v0.2 — design only

| Phase | Slot / row | ID | Миссия | Предшественники | Historical IDs | Module |
|---|---|---|---|---|---|---|---|
| 1 | 1/1 | ad_colonial_charter | Колониальная хартия |  | HB-A01, HB-A02 | colonial_scope |
| 1 | 2/1 | ad_colonial_communities | Общины Нового Света |  | HB-A03, HB-A04, HB-A05, HB-J01 | colonial_scope |
| 1 | 3/1 | ad_atlantic_network | Атлантическая сеть |  | HB-A06 | colonial_scope |
| 1 | 4/1 | ad_colonial_frontier | Граница колоний |  | HB-A07, HB-A08, HB-A09, HB-F01 | colonial_scope |
| 1 | 1/2 | ad_colonial_assembly | Колониальные ассамблеи | ad_colonial_charter, ad_colonial_communities | HB-B01, HB-B02, HB-B03 | colonial_scope |
| 1 | 4/2 | ad_colonial_defence | Континентальная армия | ad_colonial_frontier | HB-B04, HB-B07, HB-I01 | colonial_scope |
| 1 | 2/3 | ad_independence_preparation | Свобода колоний | ad_colonial_assembly, ad_colonial_defence, ad_atlantic_network | HB-B06, HB-B08 | colonial_scope |
| 2 | 1/4 | ad_declaration | Декларация независимости |  | HB-B05 | native_pilot |
| 2 | 3/5 | ad_recognition | Признание республики | ad_declaration | HB-B06, HB-B08, HB-H01 | diplomacy |
| 2 | 4/5 | ad_republic_defence | Защитники республики | ad_declaration | HB-B04, HB-I01, HB-I02 | military |
| 3 | 1/5 | ad_articles | Статьи Конфедерации | ad_declaration | HB-C01, HB-C02 | native_pilot |
| 3 | 2/6 | ad_public_credit | Укрепление государственного кредита | ad_articles | HB-G01, HB-G02 | native_pilot |
| 3 | 1/6 | ad_constitution | Конституционный конвент | ad_articles | HB-C03 | native_pilot |
| 3 | 1/7 | ad_bill_of_rights | Билль о правах | ad_constitution | HB-C04 | native_pilot |
| 3 | 2/8 | ad_federal_compromise | Федеральный компромисс | ad_bill_of_rights, ad_public_credit | HB-C06 | native_pilot |
| 3 | 1/8 | ad_federal_district | Федеральный округ | ad_constitution | HB-C05 | states |
| 3 | 1/9 | ad_federal_laws | Верховенство закона | ad_federal_compromise, ad_federal_district | HB-E01, HB-E02 | government |
| 4 | 1/10 | ad_northwest_ordinance | Северо-Западный ордонанс | ad_federal_laws | HB-D01 | states |
| 4 | 2/10 | ad_western_expeditions | Экспедиции на Запад | ad_federal_compromise | HB-D02, HB-D03, HB-D04 | frontier |
| 4 | 1/11 | ad_native_relations | Договоры на границе | ad_northwest_ordinance | HB-D05 | frontier |
| 4 | 2/11 | ad_continental_routes | Пути к Тихому океану | ad_western_expeditions | HB-D06, HB-D07, HB-D08 | frontier |
| 4 | 2/12 | ad_gold_and_settlement | Золото и переселение | ad_continental_routes | HB-D09, HB-D10 | frontier |
| 4 | 1/13 | ad_continental_union | Континентальный союз | ad_native_relations, ad_continental_routes | HB-D11, HB-D12, HB-D13, HB-D14 | states |
| 3 | 3/7 | ad_early_industry | Первые мануфактуры | ad_public_credit | HB-G03, HB-G04 | economy |
| 4 | 3/10 | ad_inland_trade | Внутренние рынки | ad_early_industry | HB-G05, HB-G06 | economy |
| 4 | 3/12 | ad_corporate_charters | Корпоративные хартии | ad_inland_trade | HB-G07 | corporations |
| 5 | 3/15 | ad_financial_resilience | Устойчивые финансы | ad_corporate_charters | HB-G08, HB-G09, HB-E05, HB-E14 | economy |
| 4 | 4/10 | ad_union_tensions | Испытание Союза | ad_federal_laws | HB-E03, HB-E04, HB-E06, HB-E07 | crisis |
| 4 | 4/11 | ad_emancipation | Эмансипация | ad_union_tensions | HB-E08, HB-E09 | crisis |
| 4 | 4/12 | ad_reconstruction | Реконструкция | ad_emancipation | HB-E10 | crisis |
| 5 | 4/15 | ad_civil_rights | Гражданские права | ad_reconstruction | HB-E12, HB-E13 | government |
| 4 | 5/10 | ad_migration_centres | Культурные центры | ad_federal_laws | HB-F02, HB-F03 | culture |
| 4 | 5/12 | ad_melting_pot | Плавильный котёл | ad_migration_centres | HB-F04, HB-F05, HB-E11 | culture |
| 5 | 5/16 | ad_open_society | Открытое общество | ad_melting_pot, ad_civil_rights | HB-F06 | culture |
| 3 | 4/7 | ad_military_academies | Военные академии | ad_republic_defence | HB-I03 | military |
| 3 | 5/7 | ad_naval_foundations | Океанский флот | ad_republic_defence | HB-I02, HB-I04, HB-H03 | military |
| 5 | 4/14 | ad_mobilization | Национальная мобилизация | ad_reconstruction, ad_military_academies | HB-I05, HB-I06 | military |
| 5 | 2/14 | ad_blue_water_fleet | Флот двух океанов | ad_continental_routes, ad_naval_foundations | HB-I07 | military |
| 5 | 3/14 | ad_pacific_commerce | Тихоокеанская торговля | ad_continental_routes, ad_inland_trade | HB-H02, HB-H05, HB-H07 | trade |
| 5 | 1/15 | ad_hemisphere_policy | Политика полушария | ad_continental_union, ad_recognition | HB-H04, HB-H06, HB-H09 | diplomacy |
| 5 | 2/16 | ad_interoceanic_link | Межокеанская связь | ad_blue_water_fleet, ad_pacific_commerce | HB-H08 | trade |
| 3 | 5/6 | ad_patent_system | Патентная система | ad_articles | HB-J02 | science |
| 4 | 5/11 | ad_public_education | Образование и исследования | ad_patent_system | HB-J03, HB-J04 | science |
| 5 | 5/14 | ad_research_network | Научная сеть | ad_public_education, ad_melting_pot | HB-J05, HB-J06 | science |
| 6 | 4/17 | ad_allied_supply | Снабжение союзников | ad_mobilization, ad_blue_water_fleet | HB-K01, HB-K02 | diplomacy |
| 6 | 3/17 | ad_global_markets | Глобальные рынки | ad_financial_resilience, ad_interoceanic_link | HB-K03, HB-E15 | economy |
| 6 | 1/18 | ad_strategic_partnerships | Стратегические партнёрства | ad_hemisphere_policy, ad_allied_supply | HB-K04 | diplomacy |
| 6 | 2/19 | ad_global_competition | Мировая конкуренция | ad_global_markets, ad_strategic_partnerships, ad_research_network, ad_open_society | HB-K05, HB-K06 | capstone |
