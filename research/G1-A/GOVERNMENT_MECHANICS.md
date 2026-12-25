# C — Правление, законы и государственные механики
G1-A / 25.12.2026 / открытые источники и статическое исследование, **не GAME PASS**. [Навигация](README.md) · [Матрица](FEASIBILITY_MATRIX.csv). Пин источников и ограничения в ENGINE_REFERENCE/FINAL_REPORT.

## Основной вариант G2
Сохранить реальную республику и существующие elections/Republican Tradition. American Century сообщает gate American Dream для двух USA-specific reforms и событий, fallback oligarchy работает в её тестовом наборе. Локально проверить обе версии и правление, прежде чем создавать новую реформу. Свой Конгресс проектировать как Parliament, не ещё один глобальный UI. Common Sense в версии 1.37.5 интегрирован, но уникальный английский content имеет другие gates.
Официальный [dev diary 1.35](https://store.steampowered.com/news/posts/?appids=236850&enddate=1680012082&feed=steam_community_announcements) подтверждает унификацию специальных правительственных механик. CWT содержит `government_abilities` и структуру powers/interactions; комментарий в CWT упоминает также government_mechanic — это причина проверить фактический attach в локальном vanilla. Не выдавать полную фиктивную механику. Минимальный prototype: одна tier-правительственная реформа, одна шкала с верхом/низом, одна кнопка с cost/cooldown; проверить сохранение при reform change, AI, localization, disable/re-enable, reset on ruler, страну без USA и DLC OFF. Только потом выбирать между отдельной шкалой и States General. 
Законы — одна машина состояния на тему с взаимоисключающими flags, постоянным state и временным эффектом passed debate. Никаких бесконечных бонусов от repeals. 
Светский статус не новая конфессия: vanilla religion и province religion оставляются прежними. Прототип религиозной UI механики имеет высокий риск влияния на дипломатию; предпочтительный fallback уже достаточен. 
Holy orders — отдельный короткий тест; обычный эдикт имеет state/area scope и стоимость, не выдавать новый государственный аппарат без подтверждения.

## Технические карточки (8)
### C01 · Реформы и президентская республика — CONFIRMED
- **Поддержка:** Тип республики/реформы поддерживаются; US-specific reform gate требует локальной проверки.
- **Ванильный аналог:** American republic/federal republic; oligarchy
- **Пути:** common/government_reforms; governments; events
- **Проверенные ключи / кандидаты:** change_government = republic; add_government_reform; has_reform; has_term_election
- **DLC:** American Dream gate в 1.37.5.0 по US evidence; Base oligarchy tested elsewhere
- **Минимальный пример / граница:** change_government = republic; add_government_reform = oligarchy_reform (пример сторонней проверки; не применять автоматически).
- **Сложность:** Средняя. **Риск:** Реформа не включена в правильный tier; теряются выборы/ранг.
- **Тест:** Формирование и 2 выборных цикла; alternate form/missions; DLC on/off.
- **Рекомендация:** Сохранить vanilla republic; добавлять особую реформу и закон после проверки. **Fallback:** Флаги + модификаторы при vanilla oligarchy.
- **Источники:** [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) · [GOV](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/governments_and_reforms.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt)

### C02 · Конгресс / Parliament — CONFIRMED
- **Поддержка:** Парламент и скриптовые issues предусмотрены.
- **Ванильный аналог:** English/GB Parliament; Common Sense
- **Пути:** common/parliament_issues; parliament_bribes; government_reforms
- **Проверенные ключи / кандидаты:** has_parliament; start_debate; enact_issue; allow; effect; chance; ai_will_do; effect_duration
- **DLC:** Common Sense интегрирован в 1.37.5; эксклюзивные GB механики отдельно Domination
- **Минимальный пример / граница:** Issue с allow = { tag = USA } и явным effect; проверить actual debate lifecycle.
- **Сложность:** Средняя. **Риск:** Возможность бесплатного принятия/переизбрания, потеря других дебатов.
- **Тест:** Дебат принят/отклонён/истёк; другая страна не видит; reload.
- **Рекомендация:** Использовать vanilla Parliament как Конгресс; не новый UI. **Fallback:** Федеральные законы через решения и события.
- **Источники:** [PAR](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/parliaments.cwt) · [GOV](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/governments_and_reforms.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [PAR_DLC](https://store.steampowered.com/app/338163/) · [INTEGRATED](https://store.steampowered.com/news/posts/?appids=236850%2C241364%2C278711%2C241369%2C241370%2C295222%2C295221%2C279623%2C241372%2C278710%2C279621%2C279620&enddate=1726844611&feed=steam_community_announcements)

### C03 · Government Mechanics: bar/power/кнопки — PROTOTYPE REQUIRED
- **Поддержка:** Поддержка scriptable механик с 1.35 подтверждена официально и CWT; runtime UI новой механики нет.
- **Ванильный аналог:** Domination mechanics
- **Пути:** common/government_mechanics; government_reforms; interface; localisation
- **Проверенные ключи / кандидаты:** powers; interactions; base_monthly_growth; range_modifier; cost_type; cooldown_years; add_government_power; set_government_power; government_abilities (schema key; локально проверить)
- **DLC:** Free 1.35 движок; содержание DLC и UI проверить на наборе
- **Минимальный пример / граница:** Один ресурс 0..100 и одна кнопка; точный шаблон из локального vanilla.
- **Сложность:** Высокая. **Риск:** Неизвестный attach key, отсутствующий GFX, double spend, AI.
- **Тест:** Прикрепление только USA, max/min/cooldown, save/load, AI action.
- **Рекомендация:** Одна шкала при доказанном выигрыше UX, не несколько независимых ресурсов. **Fallback:** Переменная + решение с ценой и cooldown.
- **Источники:** [P35](https://store.steampowered.com/news/posts/?appids=236850&enddate=1680012082&feed=steam_community_announcements) · [GOV](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/governments_and_reforms.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt)

### C04 · Шкала федералисты/республиканцы — PROTOTYPE REQUIRED
- **Поддержка:** states_general_mechanic описана schema; две группы и их выборная связь требуют теста.
- **Ванильный аналог:** States General (оранжисты/республиканцы)
- **Пути:** common/government_reforms; government_mechanics; interface
- **Проверенные ключи / кандидаты:** states_general_mechanic; government_abilities; range_modifier
- **DLC:** Rule Britannia/Dharma/конкретный Netherlands референс уточнить
- **Минимальный пример / граница:** Не копировать голландский код; одна custom bar с противоположными диапазонами.
- **Сложность:** Средняя. **Риск:** Политические группы привязаны к hardcoded UI, election logic.
- **Тест:** Выборы, rollback, переход 49→50→51, обе стороны и крайние значения.
- **Рекомендация:** Предпочесть generic bar C03; не дублировать парламент. **Fallback:** Флаги двух политик, exclusive modifier, события выборов.
- **Источники:** [GOV](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/governments_and_reforms.cwt) · [P35](https://store.steampowered.com/news/posts/?appids=236850&enddate=1680012082&feed=steam_community_announcements)

### C05 · Законы, отмена, гражданские права — CONFIRMED
- **Поддержка:** Скриптовые решения и парламентские акты; постоянное состояние отдельно от временного debate bonus.
- **Ванильный аналог:** Parliament, reforms and decisions
- **Пути:** common/parliament_issues; common/event_modifiers; events; decisions
- **Проверенные ключи / кандидаты:** set_country_flag; clr_country_flag; add_country_modifier; remove_country_modifier; has_country_flag
- **DLC:** Base, парламент если доступен
- **Минимальный пример / граница:** Закон: mutually exclusive flags; эффект выдаётся только при переходе; исторический narrative G1-B.
- **Сложность:** Средняя. **Риск:** Реформа сменена, два закона одновременно, щелчок фарма.
- **Тест:** Принятие/отмена/reload/tag switch, совместимость старых законов.
- **Рекомендация:** 1 state machine law per policy; временные эффекты отдельно. **Fallback:** Одна цепочка событий + решение.
- **Источники:** [PAR](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/parliaments.cwt) · [DEC](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/decisions/decisions.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt)

### C06 · Многорелигиозный статус/религиозные аспекты — FALLBACK
- **Поддержка:** Новые religions и aspects скриптуемы, но одна state religion имеет последствия; не подтверждена нейтральная псевдорелигия.
- **Ванильный аналог:** Church aspects, Confucian harmony, tolerance
- **Пути:** common/religions; church_aspects; government_reforms; event_modifiers
- **Проверенные ключи / кандидаты:** tolerance_heretic; tolerance_heathen; religious_unity; can_have_secondary_religion; change_religion
- **DLC:** Аспекты зависят от религии/DLC; core не требует fake religion
- **Минимальный пример / граница:** Модификатор страны tolerance_heretic = 1 (число для smoke, не баланс).
- **Сложность:** Высокая. **Риск:** Смена религии ведёт к CB, AI, союзам, конверсии, UI.
- **Тест:** Разные реальные веры и unity, diplomacy, subjects, no conversion.
- **Рекомендация:** Светская реформа/законы и tolerance без смены province religion. **Fallback:** События/решения вместо religion mechanic.
- **Источники:** [REL](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/religions_and_related.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt) · [GOV](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/governments_and_reforms.cwt) · [P35](https://store.steampowered.com/news/posts/?appids=236850&enddate=1680012082&feed=steam_community_announcements)

### C07 · Местные организации / holy orders — PROTOTYPE REQUIRED
- **Поддержка:** Holy order schema даёт цену, локальные эффекты; существующие DLC/религия могут ограничивать UI.
- **Ванильный аналог:** Иберийские orders / local organizations
- **Пути:** common/holy_orders; interface; localisation; map/area.txt
- **Проверенные ключи / кандидаты:** trigger; cost; cost_type; per_province_effect; per_province_abandon_effect; modifier
- **DLC:** Golden Century/другие local organizations — точный gate проверить
- **Минимальный пример / граница:** Точный native механизм до G2 не кодировать.
- **Сложность:** Средняя. **Риск:** Дубли при уходе, ownership/area, переиспользование иконок.
- **Тест:** Установка/потеря area, повтор, refund, UI.
- **Рекомендация:** Один prototype if unlocked by vanilla; USA-only. **Fallback:** Решение об организации + локальные модификаторы.
- **Источники:** [ORD](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/holy_order.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt)

### C08 · State edicts — PROTOTYPE REQUIRED
- **Поддержка:** set_state_edict/has_state_edict в schema; новый эдикт и upkeep проверить.
- **Ванильный аналог:** Vanilla edicts
- **Пути:** common/state_edicts; government_reforms; localisation
- **Проверенные ключи / кандидаты:** set_state_edict; has_state_edict; is_state
- **DLC:** Исторически Mandate of Heaven; фактический gate проверить
- **Минимальный пример / граница:** Сначала существующий эдикт в тестовой state province.
- **Сложность:** Средняя. **Риск:** State vs province scope; повторный бесплатный switch; AI.
- **Тест:** Смена/отмена/стоимость, нет эдикта в territory, другая страна.
- **Рекомендация:** Не расширять глобальные правила; add USA-only edict только если подтверждён. **Fallback:** State decision с временным modifier.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [CWT](https://github.com/cwtools/cwtools-eu4-config/tree/a85622d368bbb7afca938ed70fdd5eda44aec769)
