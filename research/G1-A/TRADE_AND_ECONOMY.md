# E — Экономика и торговля
G1-A / 25.12.2026 / открытые источники и статическое исследование, **не GAME PASS**. [Навигация](README.md) · [Матрица](FEASIBILITY_MATRIX.csv). Пин источников и ограничения в ENGINE_REFERENCE/FINAL_REPORT.

## E1. Новое фактическое исследование, не гипотеза
Нашёл опубликованный извлечённый граф 1.37.5.0: [nodes.json](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/nodes.json), blob `e0ce7e4a9dfd0de6d6faf0817e4db60c5cdc2fd3`; источник [авторский extractor](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/nodes.py) читает vanilla common/tradenodes/00_tradenodes.txt, [README](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/README.md) указывает EU4 1.37.5.0 Inca. Это сторонняя фиксация, не проверка local install пользователя. Не публикуем массивы province IDs, coordinates или оригинальный файл. Рассчитали самостоятельно только агрегаты графа, число рёбер, ацикличность, достижимость и изменения. Исходный граф 80 nodes, 159 directed edges, 7 sources, 3 end nodes (genua, venice, english_channel); все 80 в топологическом порядке; ни одной обратной дуги относительно исходного declaration order. Обе отрицательные проверки добавления route обработали только 22/80: цикл по Kahn. [Квитанция](TRADE_GRAPH_RECEIPT.json).
### Важное открытие
Уже достижимы Чесапик из Индонезии и Тихого океана, не нужно радикально перестраивать Атлантику.
- the_moluccas → malacca → cape_of_good_hope → ivory_coast → carribean_trade → chesapeake_bay.
- brazil → ivory_coast → carribean_trade → chesapeake_bay.
- philippines → polynesia_node → panama → carribean_trade → chesapeake_bay.
- california → mexico → carribean_trade → chesapeake_bay.
Chesapeake принимает также Ohio; outgoing st_lawrence и english_channel. California принимает Rio Grande, James Bay; outgoing Mexico, Mississippi River, Girin и Polynesia. Поэтому новая обратная дуга Polynesia→California без удаления существующих ведёт к циклу (CA→Polynesia→CA и CA→Mexico→Polynesia→CA). Nippon→CA без изменений также циклична, CA→Girin→Nippon.
### Сценарии и измерения
Предки — число других узлов, из которых существует хоть один направленный путь, **не доля дохода**, не тоннаж и не число merchants. Доход зависит от контрольной доли, сборов, range, steering и политики AI.

| Вариант | Edges | Kahn обработано | End nodes | Предки CA / Ches | Предки Channel / Genoa / Venice | Без достижимого европейского end |
|---|---:|---:|---:|---:|---:|---|
| V0 | 159 | 80/80 | 3 | 2 / 43 | 73 / 71 / 48 | — |
| T1 Ches end | 157 | 80/80 | 4 | 2 / 43 | 72 / 70 / 48 | chesapeake_bay |
| T2 one end with Philippines→CA | 158 | 80/80 | 4 | 8 / 43 | 72 / 70 / 48 | chesapeake_bay |
| T3 two ends Pol→CA | 154 | 80/80 | 5 | 14 / 41 | 71 / 69 / 46 | california, chesapeake_bay |
| T4 one end Pol→CA (remove two arcs) | 156 | 80/80 | 4 | 14 / 43 | 72 / 70 / 48 | chesapeake_bay |
| Negative control Pol→CA raw | 160 | 22/80 | 3 | 14 / 43 | 73 / 71 / 48 | — |
| Negative control Nippon→CA raw | 160 | 22/80 | 3 | 16 / 43 | 73 / 71 / 48 | — |
**T1** удалить Chesapeake→St Lawrence и Chesapeake→English Channel, поставить end=yes. Сохраняются все прочие 157 рёбер, 43 reachable upstream Chesapeake; у двух европейских end nodes число предков уменьшается на один (Channel 73→72, Genoa 71→70; Venice 48). Только сам Ches становится полностью отрезан от европейских end points, но путь европейцам по альтернативным узлам не гарантирует величину дохода. Это лучший первый graph prototype, четыре конечных узла мира. Новые пути необязательны.
**T2** T1 + Philippines→California (1 new edge) даёт CA 8 vs 2 upstream, не увеличивает Ches ancestor count 43; добавляет управляемый западный маршрут. **T4** T1 + Polynesia→CA с удалением CA→Mexico и CA→Polynesia: 156 edges, CA 14 ancestors, Ches 43; меняет больше маршрутов. **T3** два разных US end nodes: -6 +1, CA 14/Ches 41; CA перестаёт питать Ches, собирать отдельно, стоимость торговли и opportunity cost. 
Не рекомендуется новый Cape→Brazil (достижимость уже есть); проверять любую дополнительную дугу через граф и реальный экономический эффект, не ради красивые стрелок. Во всех T1–T4 PASS только математическая ацикличность; не PASS EU4. Утверждение назначения trade map только после G2.
### Как воспроизвести
Получить локально (только когда владелец предоставит игру/разрешение) свой parsed directed list `{node: [outgoing targets]}` из точного tradenodes.txt, не плоским regex: повторяющиеся outgoing blocks существенны. Проверить unique node, target exists, no duplicates/self loops, end flag matches no outgoing, one membership for each valid land province expected (исключения sea/wasteland сверить). Для каждого candidate применить только дельты remove/add из JSON; считать in-degree, очередь из нулевых, извлекать и decrement; число извлечённых=80, иначе reject. Реальная последовательность declarations — topological sort, сохранить однократные fields. Чтобы получить upstream count, выполнить DFS из каждого другого узла к цели (можно reverse BFS). Не копировать исходный graph. Source data и Kahn test executed in Dot JS; no external requests beyond read. Нативный path/control (координаты/маршрут стрелки) должен быть рассчитан в G2 по настоящей карте и проверен визуально; не менять geometry, не подставлять фиктивные coordinates.
### Протокол наблюдателя
V0 vanilla vs core (vanilla graph) vs T1 optional; T2 only if needed; same exact version, DLC, playset, default start 1444, 1500/1600/1700/1821 checkpoints. Сначала один короткий smoke и проверка arrow UI/trade panel. Позднее ≥3 runs каждого выбранного варианта, с согласованным бюджетом; не требовать deterministic seed. Метрики: количество и развитие колоний в NA, Caribbean; England/France/Spain/Portugal/Netherlands revenue, Genoa/Venice/channel share, total world trade income, US formation and trade income, merchant routes, downstream alternatives, bankruptcy, induced wars, CPU time/year, logs/CTD. Strong drift → fallback. Пороги с G1-B/владельцем, не выдумывать.
## E2. Fallback без правки графа (обязательная часть core)
Ванильный home node collect и merchants steer уже достижимыми маршрутами. Усиление `province_trade_power_modifier` (правильное имя из [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt), не придуманный local_trade_power), CoT, рынки, лёгкие корабли, traders и actual node share trigger. `share = P/(P+R)` условно иллюстрирует масштаб: 99% требует P=99R при прочих равных, не 99% local modifier. В игре реальные правила и penalty collection outside home и trade steering усложняют доход; не гарантировать. [WoN](https://store.steampowered.com/app/279620/) описывает отдельный trading capital. Не менять глобальные defines. 
## E3. Корпорации и финансы
Штатный trade_company не бизнес-корпорация. Один slot stage открывает одну категорию компании; активность флаг, число активных пересчитывается, не доверять одному счётчику; debit before reward, upkeep finite, проверять банкротство/потерю условного производства, cooldown и exclusive flag, no repeated grant. Потом 1→2→3, не добавлять extra slots мимо D010. На первом G2 одна Fur Company: действительная fur province/мануфактура + локальный production effect, не глобальная цена. Не кодировать исторические параметры сейчас; G1-B и M02 supply balance. 
Финансовая система: проценты/инфляция/производство/торговля как vanilla modifiers и Congressional budget acts. Ваниль add_loan внутренний (кредитор не произвольное государство), не выдавать кредитный доход из воздуха. См. [DIPLOMACY](DIPLOMACY.md).

## Технические карточки (12)
### E01 · Ванильный торговый граф — CONFIRMED
- **Поддержка:** На опубликованном извлечении 1.37.5.0: 80 nodes, 159 edges, topology 80/80. Не текущая локальная карта.
- **Ванильный аналог:** Vanilla nodes
- **Пути:** common/tradenodes/00_tradenodes.txt
- **Проверенные ключи / кандидаты:** location; members; outgoing.name; path; control; end
- **DLC:** Без DLC для графа
- **Минимальный пример / граница:** См. собственный offline graph receipt, без публикации ванильных файлов.
- **Сложность:** Средняя. **Риск:** Смены маршрутов глобальны с 1444.
- **Тест:** Сверить локальные узлы/edges, end flags/порядок, parse; reachability.
- **Рекомендация:** V0 сначала: уже есть путь Азии/Африки в Chesapeake. **Fallback:** Усилить local trade share, не менять граф.
- **Источники:** [GRAPH](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/nodes.json) · [GRAPH_PROV](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/README.md) · [GRAPH_SCRIPT](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/nodes.py) · [TRADE](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/trade_consolidated.cwt)

### E02 · Конечный Chesapeake Bay — PROTOTYPE REQUIRED
- **Поддержка:** Удаление двух outgoing даёт DAG 80/80 и 4 end nodes на опубликованных данных; ещё не загружено в игру.
- **Ванильный аналог:** English Channel/Genova/Venice
- **Пути:** common/tradenodes; optional map addon
- **Проверенные ключи / кандидаты:** end = yes; remove outgoing to st_lawrence and english_channel; reorder
- **DLC:** Без DLC для графа; WoN trade capital отдельно
- **Минимальный пример / граница:** Дельта T1: удалить 2 edges; не готовый мод.
- **Сложность:** Высокая. **Риск:** Часть товаров недоступна Европе через Chesapeake уже при 1444, AI может меньше колонизовать.
- **Тест:** T1 vs V0 core; observer, замеры Британии/Испании/Франции, 3 runs each после одобрения.
- **Рекомендация:** Первый приоритетный риск-прототип; только opt-in addon после проверки. **Fallback:** V0 контроль в Chesapeake, trade power & merchants.
- **Источники:** [GRAPH](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/nodes.json) · [TRADE](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/trade_consolidated.cwt) · [WON](https://store.steampowered.com/app/279620/)

### E03 · Тихоокеанские маршруты к California — PROTOTYPE REQUIRED
- **Поддержка:** T2 Philippines→California без цикла при T1; прямой Pol→California без удаления рёбер цикличен.
- **Ванильный аналог:** Vanilla Philippines/Polynesia/Panama
- **Пути:** common/tradenodes; path/control
- **Проверенные ключи / кандидаты:** outgoing.name; path/control; Kahn DAG; order
- **DLC:** Нет для graph; WoN collection
- **Минимальный пример / граница:** T2 добавить Philippines→California; T4 Pol→CA требует remove CA→Mexico, CA→Polynesia.
- **Сложность:** Высокая. **Риск:** География стрелки, перераспределение Asia колонизации, обход Panama, stacking.
- **Тест:** Path/nudge GUI, valid adjacency; graph and observer; no geometry.
- **Рекомендация:** T2 только если T1 не решает потребность в западном пути; T4 запасной. **Fallback:** Vanilla Philippines→Polynesia→Panama→Caribbean.
- **Источники:** [GRAPH](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/nodes.json) · [TRADE](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/trade_consolidated.cwt)

### E04 · Два американских конечных узла — PROTOTYPE REQUIRED
- **Поддержка:** T3 DAG 80/80; два US termini, Chesapeake теряет 2 reach ancestors, California не течёт в Chesapeake.
- **Ванильный аналог:** Три vanilla end nodes
- **Пути:** common/tradenodes; optional addon
- **Проверенные ключи / кандидаты:** end = yes; remove six edges, add one
- **DLC:** WoN для main trading city, иные commerce gates
- **Минимальный пример / граница:** T3 -6 +1 edges; два узла требуют отдельного сбора/купца, не обещать единый поток.
- **Сложность:** Высокая. **Риск:** Перенаправление всех потоков из California, изоляция от Европы, штраф сбора вне home.
- **Тест:** Сравнить T1/T2/T3 только при доказанной необходимости; income/merchant range.
- **Рекомендация:** Не начинать с этого; один end node предпочтительнее по D018. **Fallback:** Собрать California отдельно без graph changes.
- **Источники:** [GRAPH](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/nodes.json) · [TRADE](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/trade_consolidated.cwt) · [WON](https://store.steampowered.com/app/279620/)

### E05 · Атлантика Cape→Brazil и Европа — FALLBACK
- **Поддержка:** Cape→Ivory Coast→Caribbean→Chesapeake и Brazil→Ivory Coast уже существуют; прямые дуги не нужны для reachability.
- **Ванильный аналог:** Vanilla Cape/Brazil/Ivory
- **Пути:** common/tradenodes; graph receipt
- **Проверенные ключи / кандидаты:** outgoing; reachability; no claims about income
- **DLC:** Нет
- **Минимальный пример / граница:** Не добавлять Cape→Brazil ради уже достижимой Chesapeake.
- **Сложность:** Низкая. **Риск:** Дополнительные переходы увеличивают steering multipliers, world balance.
- **Тест:** Включение новой дуги только при конкретной иной цели.
- **Рекомендация:** Оставить ванильную Атлантику; T1 при необходимости end. **Fallback:** V0 без overlays.
- **Источники:** [GRAPH](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/nodes.json) · [TRADE](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/trade_consolidated.cwt)

### E06 · Локальная trade power/99% peak — CONFIRMED
- **Поддержка:** province_trade_power_modifier и province-scope trade_share country+share подтверждены; процент владения не гарантируется.
- **Ванильный аналог:** Centers, markets, mercantilism, fleets
- **Пути:** common/event_modifiers; missions; decisions; common/centers_of_trade
- **Проверенные ключи / кандидаты:** province_trade_power_modifier; province_trade_power_value; global_trade_power; trade_efficiency; trade_share; center_of_trade; add_center_of_trade_level
- **DLC:** WoN/конкретные center upgrading mechanics проверить
- **Минимальный пример / граница:** trade_share = { country = ROOT share = 70 } в province scope; 70 лишь smoke.
- **Сложность:** Средняя. **Риск:** Бонусы притягивают чужую долю бесконечно; 99% не hardcode.
- **Тест:** Порог 69/70/71, чужой флот/embargo, потеря порта, cap.
- **Рекомендация:** Достижимые trade power bonuses при инвестициях; не считать end node. **Fallback:** Обычные рынки, light ships, merchants и сбор.
- **Источники:** [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt) · [WON](https://store.steampowered.com/app/279620/)

### E07 · Торговые центры, купцы, trade companies — CONFIRMED
- **Поддержка:** Скриптовые CoT effects и company defs/инвестиции schema; eligibility и DLC отдельно.
- **Ванильный аналог:** WoN trade capital, Dharma investments
- **Пути:** common/centers_of_trade; trade_companies; tradecompany_investments; event_modifiers
- **Проверенные ключи / кандидаты:** center_of_trade; add_center_of_trade_level; merchants; add_to_trade_company
- **DLC:** WoN/Dharma в официальных описаниях, актуальные альтернативные gate проверить
- **Минимальный пример / граница:** CoT только на существующей province, не поднимать выше 3.
- **Сложность:** Средняя. **Риск:** CoT лимит/локальные центры, AI и trade company регионы чужие.
- **Тест:** Ниже/выше лимита, потеря, DLC, wrong continent.
- **Рекомендация:** Ванильный инструмент, не новый тип компании. **Fallback:** Локальные provincial modifiers.
- **Источники:** [TRADE](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/trade_consolidated.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt) · [WON](https://store.steampowered.com/app/279620/) · [DHARMA](https://store.steampowered.com/app/827240/)

### E08 · Товары, цены и производство — LIMITED
- **Поддержка:** Скриптовые goods, change_trade_goods, prices; одно trade good per province, цена глобальная; нет доказанного per-good route.
- **Ванильный аналог:** Vanilla price events, TGE
- **Пути:** common/tradegoods; common/prices; common/buildings; history/provinces
- **Проверенные ключи / кандидаты:** change_trade_goods; trade_goods_size_modifier; global_trade_goods_size_modifier
- **DLC:** Нет для базового формата; DLC-specific goods проверить
- **Минимальный пример / граница:** Локальная production награда для существующего товара, без изменения глобальной цены.
- **Сложность:** Средняя. **Риск:** Price event влияет на все страны; подмена товара уничтожает прежний.
- **Тест:** Не первичный товар, gold, random good; мировой эффект и совместимость.
- **Рекомендация:** Оставить vanilla goods; финансовые и национальные бонусы. **Fallback:** Миссионный local goods produced.
- **Источники:** [TRADE](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/trade_consolidated.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt) · [TRE](https://steamcommunity.com/workshop/filedetails/?id=1770950522) · [MARE](https://github.com/rdavislee/eu4-per-good-trade/tree/b54d922afcfd5634a22b16e01b1a427be06e9af4)

### E09 · Корпорации: слоты 1→2→3 — PROTOTYPE REQUIRED
- **Поддержка:** Составной механизм из flags/variables, modifiers и решений; не нативные trade companies.
- **Ванильный аналог:** Vanilla companies/decisions; government powers
- **Пути:** common/scripted_triggers; scripted_effects; event_modifiers; decisions; events
- **Проверенные ключи / кандидаты:** set_variable; check_variable; has_country_flag; add_treasury; add_country_modifier; remove_country_modifier
- **DLC:** Никакого нового DLC для fallback
- **Минимальный пример / граница:** slots=max_stage; active=count flags; cost debit before grant; проверить active<slots.
- **Сложность:** Высокая. **Риск:** Повторное основание, бесплатная subsidy, downgrade, просроченное содержание.
- **Тест:** 1/2/3 slots, 4-я запрещена; upkeep/банкротство; закрытие/reload; один bonus.
- **Рекомендация:** Один company G2 (локальный товар), фиксированное содержание и lockout, без глобальной экономики. **Fallback:** Одна национальная временная политика или events.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt) · [GOV](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/governments_and_reforms.cwt) · [TRADE](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/trade_consolidated.cwt)

### E10 · Здания и мануфактуры — FALLBACK
- **Поддержка:** Schema поддерживает новые buildings, build_trigger/keep_trigger и manufacture; product chains не поддержаны доказанно.
- **Ванильный аналог:** Vanilla workshop/manufactory/university
- **Пути:** common/buildings; common/technologies; interface; localisation
- **Проверенные ключи / кандидаты:** build_trigger; keep_trigger; one_per_country; on_built; add_building; trade_goods_size_modifier
- **DLC:** Доступность tech и building зависит от версии
- **Минимальный пример / граница:** Сначала existing manufactory; собственный modifier в mission (не новое building).
- **Сложность:** Средняя. **Риск:** ИИ, слоты GUI, tech gates, сохранение, asset licensing.
- **Тест:** Build/destroy/obsolete, ownership, AI ROI, UI.
- **Рекомендация:** D018 low priority: vanilla buildings и локальные модификаторы. **Fallback:** Награда за наличие здания.
- **Источники:** [BUILD](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/buildings.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt) · [TRE](https://steamcommunity.com/workshop/filedetails/?id=1770950522)

### E11 · Национальная финансовая система — CONFIRMED
- **Поддержка:** Встроенные treasury, loans, interest/inflation, taxes/production/trade modifiers, parliament.
- **Ванильный аналог:** Vanilla loans, national bank, reforms
- **Пути:** common/event_modifiers; government_reforms; parliament_issues; events
- **Проверенные ключи / кандидаты:** add_treasury; add_inflation; interest; num_of_loans; trade_efficiency; add_loan
- **DLC:** Нет для basic financial script; estates/DLC уточнить
- **Минимальный пример / граница:** Страна получает ограниченную временную льготу interest; не выдавать реальные loans от другой страны.
- **Сложность:** Средняя. **Риск:** Стэкинг min interest, инфляция, отрицательные расходы, loop.
- **Тест:** Бедная/богатая страна, inflation, loan, bankrupcy/reload.
- **Рекомендация:** Hamilton-like institutions as decisions/reforms, M02 total stacks. **Fallback:** Ванильные fiscal/production reforms.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt) · [PAR](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/parliaments.cwt)

### E12 · Динамический торговый граф и per-good simulation — DROP
- **Поддержка:** Авторская native DLL демонстрирует иной движок, но D018 исключает EXE/DLL, не доказан vanilla script route switching.
- **Ванильный аналог:** Mare Liberum
- **Пути:** Не включать native plugin; graph analytics only
- **Проверенные ключи / кандидаты:** No runtime edge changes; no DLL
- **DLC:** Не применимо
- **Минимальный пример / граница:** —
- **Сложность:** Высокая. **Риск:** Инвазивное вмешательство, version lock, общий баланс.
- **Тест:** Не выполнять.
- **Рекомендация:** Исключить из core; не запускать DLL. **Fallback:** Статический opt-in graph / vanilla fallback.
- **Источники:** [MARE](https://github.com/rdavislee/eu4-per-good-trade/tree/b54d922afcfd5634a22b16e01b1a427be06e9af4) · [GRAPH](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/nodes.json)
