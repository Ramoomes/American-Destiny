# Optional expansion — v1.0 design

| Mission | Phase | Prerequisite | Condition | Candidate reward |
|---|---:|---|---|---|
| Колониальные колледжи | 1 | ad_colonial_communities | Столица развития 25; 2 города с подходящими учебными учреждениями или оплаченный образовательный акт | temporary: advisor_cost -0.05 (1825 days) |
| Свобода совести | 1 | ad_colonial_communities | Мир; стабильность +1; принятие добровольной политики веротерпимости | temporary: global_unrest -0.5 (730 days) |
| Защита атлантических гаваней | 1 | ad_atlantic_network | 3 национализированных порта с фортами или верфями | temporary: naval_morale 0.05 (1825 days) |
| Уроки Вэлли-Фордж | 2 | ad_republic_defence | Армейские традиции 30; резервы 25%; казна 100 | temporary: manpower_recovery_speed 0.1 (1825 days) |
| Федеральные доходы | 3 | ad_public_credit | Казна 200; не более двух займов; оплаченный акт об управлении доходами | temporary: interest -0.25 (1825 days) |
| Соглашение Buttonwood | 3 | ad_public_credit | Национализированный Манхэттен и центр торговли; рыночное здание | temporary: province_trade_power_modifier 0.15 (3650 days) |
| Федералисты и республиканцы | 3 | ad_federal_laws | Выбрать одну из двух политических программ; мир | temporary: diplomatic_reputation 0.5 (1825 days) |
| Акцизный компромисс | 3 | ad_federal_laws | Оплаченный правовой акт; стабильность +1; разрешён спор о налогах | one_time: ADM 30 (0 days) |
| Луизианское соглашение | 4 | ad_western_expeditions | Согласованная сделка или уже национализированная утверждённая группа Луизианы | one_time: DIP 40 (0 days) |
| Флоридское урегулирование | 4 | ad_western_expeditions | Мирная сделка или владение утверждённой группой Флориды | one_time: DIP 30 (0 days) |
| Орегонская граница | 4 | ad_continental_routes | Добровольное соглашение или утверждённая национализированная группа Орегона | one_time: DIP 35 (0 days) |
| Калифорнийские прииски | 4 | ad_gold_and_settlement | Реальная золотая провинция в утверждённой группе Калифорнии; оплаченная инфраструктура | temporary: local_production_efficiency 0.15 (1825 days) |
| Связь Великих озёр | 4 | ad_inland_trade | Контроль утверждённого торгового маршрута и 3 рынка; инвестиция | sustained: global_trade_power 0.05 (-1 days) |
| Промышленные стандарты | 5 | ad_corporate_charters | 5 промышленных провинций; оплаченный стандарт конкуренции | sustained: global_trade_goods_size_modifier 0.05 (-1 days) |
| Банковские резервы | 5 | ad_financial_resilience | Казна 500; не более одного займа; стабильность +1 | temporary: interest -0.25 (1825 days) |
| Прикладные колледжи | 5 | ad_public_education | 3 университета и 5 производственных провинций | temporary: development_cost -0.05 (1825 days) |
| Сеть военно-морских баз | 5 | ad_blue_water_fleet | Порты обоих океанов с верфями; 15 тяжёлых кораблей | sustained: naval_forcelimit_modifier 0.1 (-1 days) |
| Открытые торговые двери | 5 | ad_pacific_commerce | Торговец в азиатском узле; мир; 3 торговых центра | sustained: trade_efficiency 0.05 (-1 days) |
| Партнёрство восстановления | 6 | ad_strategic_partnerships | Согласованная помощь союзнику; дополнительные 250 дукатов на собственные институты | sustained: diplomatic_reputation 0.5 (-1 days) |
| Управление мировой державой | 6 | ad_global_competition | 1000 развития; стабильность +2; казна 500 | sustained: governing_capacity 50 (-1 days) |

No release, no new backbone dependencies; see JSON for adaptations.
