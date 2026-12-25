# D — Территория, культура и миграция
G1-A / 25.12.2026 / открытые источники и статическое исследование, **не GAME PASS**. [Навигация](README.md) · [Матрица](FEASIBILITY_MATRIX.csv). Пин источников и ограничения в ENGINE_REFERENCE/FINAL_REPORT.

## D017/D018: контракт географии
Исторический штат — наш список существующих province IDs, НЕ новая province geometry и НЕ обязательная vanilla area. Для каждой будущей записи `state_id, historical_name, historical_date, province_ids, vanilla_area_ids, map_relation (exact/overlap/partial/unknown), trade_nodes, eligibility, reason, provenance_version, tests`. Исторические границы и даты — G1-B; local `map/definition.csv`, area/region, province history и доступные maps — G1-A локальный остаток. Не выдумывать province IDs. На G2 достаточно одной небольшой группы из точных ID с known overlap. Каждый province ID уникален в своём state-admission manifest; если реальная провинция граничит с двумя штатами — документировать способ назначения, не дублировать reward. 
Приём в союз: владелец USA и cores + реальный state status при необходимости; один country flag на принятие, local modifiers recalc при владении (потеря не оставляет бонус от чужой земли), сохранять историю и отдельный активный статус. Не применять effect для создания state без локального доказательства. Территория и state в игре не тождественны историческому штату. 
## M10: гибридный центр вместо фиктивной демографии
Основная культура province одна. D017 — prefer one real center when культура отсутствует; взять подходящий existing center если представлен. Использовать только исторически оправданную собственную подходящую province, без замены важной столицы/другого центра/коренной культуры по умолчанию. Одноразовая change_culture допустима как абстракция, не буквальная замена населения. Следующая волна увеличивает условные единицы общины (и ограниченный dev, только при balance approval). Второй центр после проверяемой capacity; потеря центра → freeze/перенос по определённой политике, не повтор grant. 
Определение доли: `q_g = units_g / sum(units)` при ненулевом знаменателе. Primary excluded from bonus cap. Если считать vanilla development, доля именно development, не население. Для threshold использовать effective share = min(actual share, cap) только для бонусов; raw shares должны суммироваться. Пример p=0.2 за 60 независимых месяцев дал бы ожидаемые 12 событий; это пример, не баланс. Сравнить ежемесячное событие без popup и укрупнённые waves; ограничить рост dev, cooldown, cap. Не поощрять удалять принятую культуру ради роста cap; quota от capacity или фиксированного stage, monotone, проверить. Принятые культуры и слоты отдельно, не угадывать условия. 
Mughal Diwan — аналог интерфейса и ассимиляции на основе владения, не механизм миграции. Не завоевывать родину общины. [Движок и Dharma](https://store.steampowered.com/app/827240/), [официальный разбор Diwan/Charter](https://store.steampowered.com/news/posts/?appids=236850&enddate=1527090864). 
American Frontier: CWT содержит may_establish_frontier, официальный Third Rome подтверждает native Siberian Frontier. Сперва доказать доступность для USA и географическую ограниченность без копии Russia; native issue с connected land и free colonies проверить. Иначе обычный colonist, ограниченные local advantages и event-based expedition.

## Технические карточки (9)
### D01 · Исторические штаты без изменения карты — PROTOTYPE REQUIRED
- **Поддержка:** Derived group IDs можно проверять скриптом; исторические границы ≠ vanilla area.
- **Ванильный аналог:** Vanilla areas/states
- **Пути:** map/area.txt; region.txt; definition.csv; history/provinces; decisions
- **Проверенные ключи / кандидаты:** area; owned_by; owns_core_province; is_state; set_province_flag
- **DLC:** Нет
- **Минимальный пример / граница:** В country scope проверять список own cores + отдельные province is_state; ID не выдумывать.
- **Сложность:** Средняя. **Риск:** Пересечение исторических штатов и EU4 provinces, области делят границы, потеря владения.
- **Тест:** Одна группа из 2–4 реальных ID, частичное/полное владение, повтор и потеря.
- **Рекомендация:** Логические исторические группы, без map geometry; state admission через решение. **Fallback:** Одна существующая vanilla area как агрегат, ясно маркировать.
- **Источники:** [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [CWT](https://github.com/cwtools/cwtools-eu4-config/tree/a85622d368bbb7afca938ed70fdd5eda44aec769) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)

### D02 · Создание vanilla states/ядра/территории — LIMITED
- **Поддержка:** is_state и структуры доступны; нет подтверждённого безопасного эффекта make state в schema проверке.
- **Ванильный аналог:** Ручное vanilla создание state
- **Пути:** map/area; history/provinces; decisions
- **Проверенные ключи / кандидаты:** is_state; owns_core_province; is_core; area; owned_by
- **DLC:** Нет; конкретная кнопка и governing capacity проверить
- **Минимальный пример / граница:** Требовать player/AI самостоятельно создать state; не фальсифицировать state flag.
- **Сложность:** Низкая. **Риск:** Границы vanilla area и governing capacity не совпадают с US state.
- **Тест:** Территория→state→full core→потеря; subjects исключить.
- **Рекомендация:** Проверять ванильное состояние, не подменять государственный интерфейс. **Fallback:** Требование просто own core для admission.
- **Источники:** [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [CWT](https://github.com/cwtools/cwtools-eu4-config/tree/a85622d368bbb7afca938ed70fdd5eda44aec769)

### D03 · Провинциальные модификаторы и ownership — CONFIRMED
- **Поддержка:** add_province_modifier и remove; очистка при смене владельца отмечена schema, проверить фактически.
- **Ванильный аналог:** Center bonuses
- **Пути:** common/event_modifiers; events; decisions
- **Проверенные ключи / кандидаты:** add_province_modifier; remove_province_modifier; has_province_flag; clr_province_flag
- **DLC:** Нет
- **Минимальный пример / граница:** В scope реальной province: add_province_modifier = { name = ad_port_test duration = 365 }
- **Сложность:** Низкая. **Риск:** Флаг остался после потери, modifier ушёл, бонус у противника.
- **Тест:** Loss/reconquest, expiry/reload, eligibility.
- **Рекомендация:** Короткий локальный бонус; owner check before renewal. **Fallback:** Одноразовая development награда с флагом.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt)

### D04 · Основная культура провинции — CONFIRMED
- **Поддержка:** change_culture предусмотрен; провинция хранит одну культуру. Несколько реальных этничностей не моделируются.
- **Ванильный аналог:** Vanilla culture conversion
- **Пути:** common/cultures; history/provinces; events
- **Проверенные ключи / кандидаты:** change_culture; culture; culture_group; owned_by
- **DLC:** Нет для script effect
- **Минимальный пример / граница:** Только в подтверждённой province scope и существующей culture ID.
- **Сложность:** Средняя. **Риск:** Стирание прежней primary culture, wrong owner, reward exploit.
- **Тест:** Один центр, сохранение, культура/владелец до/после, потеря центра.
- **Рекомендация:** D017 — один реальный центр при отсутствии культуры, затем grow; не массово. **Fallback:** Если нет подходящей провинции — условная community и local modifier.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt)

### D05 · Принятые культуры, доли и интеграция — PROTOTYPE REQUIRED
- **Поддержка:** add_accepted_culture и num_accepted_cultures проверены по схеме; доля развития не демография.
- **Ванильный аналог:** Vanilla culture conversion and promoted culture
- **Пути:** common/cultures; government_reforms; events; scripteds
- **Проверенные ключи / кандидаты:** add_accepted_culture; num_accepted_cultures (trigger vs modifier); accepted_culture; export_to_variable; variables
- **DLC:** Порог/ограничения UI/slots проверить; no required DLC для raw variable
- **Минимальный пример / граница:** Доля = units[group]/units[all]; denominator >0; threshold и cap только для бонуса.
- **Сложность:** Высокая. **Риск:** Авто-принятие переполняет слоты, удаление принятых ради роста cap, деление 0.
- **Тест:** Ни одной культуры, 1–3 пороги, слот меняется, полная сумма, mixed data.
- **Рекомендация:** Условный слой + реальный центр D017; не считать dev населением. **Fallback:** Принятие вручную, событийные пороги и временный бонус.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt) · [GOV](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/governments_and_reforms.cwt)

### D06 · Mughal Diwan — LIMITED
- **Поддержка:** assimilation_cultures schema подтверждает культурную группу и lifecycle; ванильный механизм связан с владением, не иммиграцией.
- **Ванильный аналог:** Mughal Diwan
- **Пути:** common/government_reforms; common/cultures; localisation
- **Проверенные ключи / кандидаты:** assimilation_cultures; effect; removed_effect
- **DLC:** Dharma
- **Минимальный пример / граница:** Не переносить владение всеми родными провинциями как условие США.
- **Сложность:** Средняя. **Риск:** Награда за завоевание других континентов, чужая культура UI gate.
- **Тест:** Проверить фактические условия полного assimilation и loss.
- **Рекомендация:** Использовать как архитектурную аналогию, а не готовую механику. **Fallback:** M10 variables/центры/принятые культуры.
- **Источники:** [GOV](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/governments_and_reforms.cwt) · [DHARMA](https://store.steampowered.com/app/827240/) · [MUGHAL](https://store.steampowered.com/news/posts/?appids=236850&enddate=1527090864)

### D07 · Миграционные волны/культурные центры — PROTOTYPE REQUIRED
- **Поддержка:** События и random + variables доступны; реальная миграция людей не моделируется.
- **Ванильный аналог:** Vanilla settlement events, Diwan analogue
- **Пути:** events; common/scripted_*; event_modifiers; country/province flags
- **Проверенные ключи / кандидаты:** random; country_event; change_variable; change_culture; add_base_production; add_base_tax; add_base_manpower
- **DLC:** Нет для событий
- **Минимальный пример / граница:** Одна ограниченная 60-месячная волна; p=0.2 лишь пример (E=12 arrivals).
- **Сложность:** Высокая. **Риск:** Повторная бесплатная конверсия через потерю центра; spam, бесконечный dev.
- **Тест:** 0/1/2 центры, full capacity, однократность, loss/recovery, AI и reload.
- **Рекомендация:** D017: выбрать исторически подходящий existing/новый центр; cap бонусной доли, не населения. **Fallback:** Единоразовый major event с условным культурным центром.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [ACT](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/on_actions.cwt) · [GOV](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/governments_and_reforms.cwt)

### D08 · American Frontier — PROTOTYPE REQUIRED
- **Поддержка:** Ключ may_establish_frontier = yes обнаружен в CWT; ванильный Siberian Frontier официально подтверждён. Точный DLC/eligibility новый USA требует G2.
- **Ванильный аналог:** Siberian Frontier (Russia), vanilla frontier
- **Пути:** common/government_reforms; ideas; modifiers; map regions
- **Проверенные ключи / кандидаты:** may_establish_frontier; create_colony; add_colonysize; discover_province
- **DLC:** Third Rome для штатного аналога; возможные иные gates проверить
- **Минимальный пример / граница:** may_establish_frontier = yes — modifier token, не гарантирует GUI/availability.
- **Сложность:** Средняя. **Риск:** Колонизация вне Америки, бесплатные чужие земли, bypass native societies.
- **Тест:** Adjacent own, coast/disconnected, occupied/unowned, no DLC, native neighbors.
- **Рекомендация:** Проверить ability в одной тестовой reform; ограничение географии; расходы. **Fallback:** Ванильная колонизация, ограниченный colonist/settler bonus.
- **Источники:** [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [ROME](https://store.steampowered.com/app/625050/)

### D09 · Экспедиции/открытие карты — PROTOTYPE REQUIRED
- **Поддержка:** discover_province в country scope подтверждён; маршруты и расширение ограничить.
- **Ванильный аналог:** Vanilla exploration; conquistador
- **Пути:** events; map/area; regions; decisions
- **Проверенные ключи / кандидаты:** discover_province; country_event; add_treasury; has_discovered
- **DLC:** El Dorado для конкретных explorer mechanics; script discovery проверить
- **Минимальный пример / граница:** Платное событие открывает один подтверждённый province ID, не весь мир.
- **Сложность:** Средняя. **Риск:** Бесплатное раскрытие земель другим игрокам; repeated event; native discovery.
- **Тест:** Неизвестная/известная цель, нет средств, задержка, повтор, reload.
- **Рекомендация:** Ограниченные региональные цели через события и мирную дипломатию. **Fallback:** Обычный исследователь/колонист и mission reward.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt)
