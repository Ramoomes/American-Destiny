# Изменения v2.2 → v2.3 по содержимому игровых ZIP

Основание: контрольные суммы самих архивов, их CRC, оригинальные игровые скрипты и попарная побайтовая сверка EN/RU для каждого издания. Не игровое тестирование и не архитектура v2.4.

| Издание | Миссии | Решения | События | Модификаторы | Scripted triggers | Флаги/переменные (мест употребления) | Блоки эффектов |
|---|---:|---:|---:|---:|---:|---:|---:|
| Safe | 78 → 78 | 215 → 215 | 104 → 104 | 204 → 204 | 77 → 77 | 410 (2000) | 587 |
| Experimental | 78 → 78 | 224 → 224 | 116 → 116 | 204 → 204 | 77 → 77 | 437 (2140) | 618 |

### Что перенести из G08 и что пересверить

**Safe.**

* Отличия объявлений: decision/presentation_only: 8; decision/script_change: 8; event/art_only: 89; event/script_change: 2; mission/layout_or_prerequisites: 13; mission/script_change: 28; modifier/script_change: 6.
* Изменённых верхнеуровневых условий (доступность, событие, предпосылка или подсветка): 2; пары условий с путями и строками в [gate-delta.tsv.gz](gate-delta.tsv.gz).
* Ветви выдачи/расходов с изменившимся полным телом: decision: 16; event: 4; mission: 28. Национальные и провинциальные эффекты, расход и будущие события перечислены отдельно в [дельте эффектов](effect-delta.tsv.gz).
* Сопоставление операций с флагами и переменными: 0 строк разницы множества (не число новых флагов). Расчёт различает контекст и значение, но не моделирует движок.
* Конгресс: Congress .2100 → .2101: 730 дней; Congress .2101 → .2102: 730 дней; Congress .2102 → .2100: 730 дней. Шкалы: ad_21_house: 168 → 168; 0 added / 0 removed; ad_21_rift: 45 → 45; 0 added / 0 removed.
* Скриптовые операции передачи провинции в телах эффектов: cede_province=0, secede_province=0. Это количество мест в коде, не число реальных передач.

Объявления с изменениями помимо картинки, простых подсказок или раскладки по файлам (имена перечислены для поиска исходной ветви):

* `common/event_modifiers/ad_21.txt`, modifier: `ad_21_works_steel`.
* `common/event_modifiers/ad_v2.txt`, modifier: `ad_v2_customs`, `ad_v2_deputies`, `ad_v2_power`, `ad_v2_union`, `ad_v2_yards`.
* `decisions/ad_v04_frontier.txt`, decision: `ad_v04_frontier_settlement`.
* `decisions/ad_v12_programmes.txt`, decision: `ad_v12_college_fund`, `ad_v12_conscience_act`.
* `decisions/ad_v2_domestic.txt`, decision: `ad_v2_atlantic`, `ad_v2_interior`, `ad_v2_land`, `ad_v2_mint`, `ad_v2_west`.
* `events/ad_lab.txt`, event: `american_destiny.31`, `american_destiny.32`.
* `missions/ad_v2.txt`, mission: `ad_blue_water_fleet`, `ad_civil_rights`, `ad_colonial_charter`, `ad_early_industry`, `ad_ext_buttonwood_exchange`, `ad_ext_erie_link`, `ad_ext_federal_administration`, `ad_ext_federal_revenue`, `ad_ext_freedom_of_conscience`, `ad_ext_harbour_defences`, `ad_ext_industrial_standards`, `ad_ext_land_grant_colleges`, `ad_ext_louisiana_agreement`, `ad_ext_oregon_boundary`, `ad_ext_valley_forge`, `ad_federal_laws`, `ad_financial_resilience`, `ad_global_competition`, `ad_global_markets`, `ad_gold_and_settlement`, `ad_hemisphere_policy`, `ad_patent_system`, `ad_public_education`, `ad_recognition`, `ad_reconstruction`, `ad_republic_defence`, `ad_research_network`, `ad_western_expeditions`.

**Experimental.**

* Отличия объявлений: decision/presentation_only: 8; decision/script_change: 8; event/art_only: 92; event/script_change: 10; mission/layout_or_prerequisites: 13; mission/script_change: 28; modifier/script_change: 6.
* Изменённых верхнеуровневых условий (доступность, событие, предпосылка или подсветка): 2; пары условий с путями и строками в [gate-delta.tsv.gz](gate-delta.tsv.gz).
* Ветви выдачи/расходов с изменившимся полным телом: decision: 16; event: 12; mission: 28. Национальные и провинциальные эффекты, расход и будущие события перечислены отдельно в [дельте эффектов](effect-delta.tsv.gz).
* Сопоставление операций с флагами и переменными: 0 строк разницы множества (не число новых флагов). Расчёт различает контекст и значение, но не моделирует движок.
* Конгресс: Congress .2100 → .2101: 730 дней; Congress .2101 → .2102: 730 дней; Congress .2102 → .2100: 730 дней. Шкалы: ad_21_house: 168 → 168; 0 added / 0 removed; ad_21_rift: 45 → 45; 0 added / 0 removed.
* Скриптовые операции передачи провинции в телах эффектов: cede_province=18, secede_province=0. Это количество мест в коде, не число реальных передач.

Объявления с изменениями помимо картинки, простых подсказок или раскладки по файлам (имена перечислены для поиска исходной ветви):

* `common/event_modifiers/ad_21.txt`, modifier: `ad_21_works_steel`.
* `common/event_modifiers/ad_v2.txt`, modifier: `ad_v2_customs`, `ad_v2_deputies`, `ad_v2_power`, `ad_v2_union`, `ad_v2_yards`.
* `decisions/ad_v04_frontier.txt`, decision: `ad_v04_frontier_settlement`.
* `decisions/ad_v12_programmes.txt`, decision: `ad_v12_college_fund`, `ad_v12_conscience_act`.
* `decisions/ad_v2_domestic.txt`, decision: `ad_v2_atlantic`, `ad_v2_interior`, `ad_v2_land`, `ad_v2_mint`, `ad_v2_west`.
* `events/ad_21.txt`, event: `american_destiny.2500`, `american_destiny.2501`, `american_destiny.2502`, `american_destiny.2503`.
* `events/ad_lab.txt`, event: `american_destiny.31`, `american_destiny.32`.
* `events/ad_v2_external.txt`, event: `american_destiny.2010`, `american_destiny.2011`, `american_destiny.2012`, `american_destiny.2013`.
* `missions/ad_v2.txt`, mission: `ad_blue_water_fleet`, `ad_civil_rights`, `ad_colonial_charter`, `ad_early_industry`, `ad_ext_buttonwood_exchange`, `ad_ext_erie_link`, `ad_ext_federal_administration`, `ad_ext_federal_revenue`, `ad_ext_freedom_of_conscience`, `ad_ext_harbour_defences`, `ad_ext_industrial_standards`, `ad_ext_land_grant_colleges`, `ad_ext_louisiana_agreement`, `ad_ext_oregon_boundary`, `ad_ext_valley_forge`, `ad_federal_laws`, `ad_financial_resilience`, `ad_global_competition`, `ad_global_markets`, `ad_gold_and_settlement`, `ad_hemisphere_policy`, `ad_patent_system`, `ad_public_education`, `ad_recognition`, `ad_reconstruction`, `ad_republic_defence`, `ad_research_network`, `ad_western_expeditions`.

### Как читать причинные изменения

Выборки ниже приведены только если тело действительно различается. Полные эффекты показывают, что получает игрок, при каком условии и как исключается повтор. Простая строка custom_tooltip сама по себе не прибавляет ресурс.

**ad_g2_federal_act** — `decisions/ad_g2_decisions.txt:10`.

• v2.2: `effect = { set_country_flag = ad_g2_federal_act_done set_variable = { which = ad_21_rift value = 0 } set_variable = { which = ad_21_house value = 2 } country_event = { id = american_destiny.2100 days = 730 } add_prestige = 2 }`

• v2.3: `effect = { set_country_flag = ad_g2_federal_act_done custom_tooltip = ad_v23_note_federal_act set_variable = { which = ad_21_rift value = 0 } set_variable = { which = ad_21_house value = 2 } country_event = { id = american_destiny.2100 days = 730 } add_prestige = 2 }`

**ad_v12_conscience_act** — `decisions/ad_v12_programmes.txt:31`.

• v2.2: `effect = { add_treasury = -50 set_country_flag = ad_v12_conscience_act }`

• v2.3: `effect = { add_treasury = -50 set_country_flag = ad_v12_conscience_act add_prestige = 3 custom_tooltip = ad_v23_note_conscience }`

**ad_blue_water_fleet** — `missions/ad_v2.txt:1367`.

• v2.2: `effect = { if = { limit = { NOT = { has_country_flag = ad_blue_water_fleet_rewarded } } set_country_flag = ad_blue_water_fleet_rewarded add_country_modifier = { name = ad_v2_sea duration = 1825 } } }`

• v2.3: `effect = { if = { limit = { NOT = { has_country_flag = ad_blue_water_fleet_rewarded } } set_country_flag = ad_blue_water_fleet_rewarded add_navy_tradition = 8 add_country_modifier = { name = ad_v2_sea duration = 1825 } } }`

**ad_civil_rights** — `missions/ad_v2.txt:924`.

• v2.2: `effect = { if = { limit = { NOT = { has_country_flag = ad_civil_rights_rewarded } } set_country_flag = ad_civil_rights_rewarded add_country_modifier = { name = ad_v2_courts duration = 1825 } } }`

• v2.3: `effect = { if = { limit = { NOT = { has_country_flag = ad_civil_rights_rewarded } } set_country_flag = ad_civil_rights_rewarded add_country_modifier = { name = ad_v2_courts duration = 3650 } } }`

**ad_ext_buttonwood_exchange** — `missions/ad_v2.txt:499`.

• v2.2: `effect = { if = { limit = { tag = USA treasury = 100 NOT = { has_country_flag = ad_ext_buttonwood_exchange_rewarded } } set_country_flag = ad_ext_buttonwood_exchange_rewarded add_treasury = -100 965 = { add_province_modifier = { name = ad_broker_network duration = 3650 } } } }`

• v2.3: `effect = { if = { limit = { tag = USA treasury = 100 NOT = { has_country_flag = ad_ext_buttonwood_exchange_rewarded } } set_country_flag = ad_ext_buttonwood_exchange_rewarded if = { limit = { owns_core_province = 965 } 965 = { add_base_production = 1 } } add_treasury = -100 965 = { add_province_modifier = { name = ad_broker_network duration = 3650 } } } }`

### Издания и файлы

| ZIP v2.3 | SHA-256 | Элементы v2.2→v2.3 | Новые / изменённые / удалённые файлы |
|---|---|---:|---:|
| EN_Safe | `84c2a179967ed2c2fa1429743fc07b0e3fbab23e45b17de53a29e461a4ed69b6` | 128 → 156 | 28 / 18 / 0 |
| RU_GEKS_Safe | `c19a0a680f8f3600df197928da076e898d5b31edb26d34e6f72e58f110f559ae` | 128 → 156 | 28 / 18 / 0 |
| EN_Experimental | `2d220cb7eee0926b97fe0994995cfd686f6cd7cbdfc98f28cd2e050804ba786d` | 130 → 158 | 28 / 19 / 0 |
| RU_GEKS_Experimental | `a4a370e2a51693e011c4cde8a895186e10e112cecfa02d5ac13d2b6a66349e81` | 130 → 158 | 28 / 19 / 0 |

Полный перечень [путей/хешей](file-delta.tsv), [определений](definitions.tsv), [операций состояния](state-uses.tsv.gz), [мест изменения](state-changes.tsv), [тела модификаторов](modifier-bodies.tsv), [контрактов](contracts.tsv) и [зависимостей](references.tsv.gz). Для сохранений, локальной установки GEKS, действующих DLC и отображения GUI машинные таблицы не заменяют будущую проверку в EU4.

Порядок продолжения, H01–H12 и нерешённый выбор P1/P2/P3 — в [паспорте](../README.md).
