# Статус разработки

## 29.12.2026 · G4-D / M09: библиотека интерфейса EU4
[Как найти оригинал](EU4_ASSET_LIBRARY.md). Поиск по трём каталогам проверен в облаке. Это инструмент разработки, не новая сборка мода. Для игровой разработки см. [текущую контрольную точку G13](https://github.com/Ramoomes/American-Destiny/blob/f6f9042941c62c1aaed91becd8c316d94df315d6/docs/WORK-CHECKPOINT.md). Отображение и взаимодействие в EU4/GEKS не проверялись.

## 26.12.2026 · American Destiny 1.7 LAB
[Контрольная точка](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/WORK-CHECKPOINT.md) · [Версия 3c83919](https://github.com/Ramoomes/American-Destiny/tree/3c839190ee5768a0438c316a15844073cdf0d0de) · [Сборки](https://github.com/Ramoomes/American-Destiny/tree/3c839190ee5768a0438c316a15844073cdf0d0de/releases/lab) · [Испытания](https://github.com/Ramoomes/American-Destiny/blob/3c839190ee5768a0438c316a15844073cdf0d0de/docs/LAB-17.md) · [Бюджет](https://github.com/Ramoomes/American-Destiny/blob/3c839190ee5768a0438c316a15844073cdf0d0de/data/ad_bounds.csv)

78 миссий (68 США и 10 колониальных), 154 решения, 64 события, 95 модификаторов, 867 ключей EN/RU. Игровые прототипы остаются в dev/g2-static. Проверена структура 32 профилей. Испытания EU4 1.37.5 и GEKS ещё не проводились. Сначала запустить G2.1 на отдельном сохранении.

## Предыдущие этапы

# Статус — 2026-12-25
G0: фиксация требований. Документация создана, код мода отсутствует, игровых испытаний не проводилось. Все технические механики пока кандидаты.
Ближайшие задачи: согласовать G0; получить точную версию EU4, DLC и редакцию GEKS; G1 — инвентаризация ванильных миссий/реформ, баланс великих держав, маршруты торговли, дипломатия и механики, архитектурные референсы и лицензии; затем G2 — минимальный вертикальный срез.
Не начинать массовую генерацию миссий/иконок, изменение торговой карты или внедрение стороннего фреймворка до проверки. 
Навигация: [INDEX](INDEX.md), [GATES](GATES.md), [DECISIONS](DECISIONS.md).

## Дополнение
G0 продолжен: согласованы ограничения корпораций, приоритет торговой сети и кредитования, двусторонние партнерства, новый M10 Melting Pot, R02 исследование полного AI-перевода, низкоприоритетный M11 здания. G1 сначала определить реальные ограничения, цену и архитектуру. Не считать ни одну из новых механик реализованной. GEKS остается обязательным baseline. Полный перевод не запускать до оценки затрат и разрешения владельца.

M10 уточнен: Mughal Diwan как референс, условные демографические доли, пассивные исторические миграционные волны, низкие пороги и культурная терпимость. Детали в design/M10-melting-pot.md; код и тесты отсутствуют.

M10: D017 уточняет архитектуру — реальные культурные центры с постепенным расширением, индивидуальные исторические вероятности миграции, исследование ограничения эффективной доли неосновных культур в зависимости от принятия/слотов. Реализация и тесты не начаты.

G0: сохранены комментарии владельца к аудиту и варианты реализации (docs/G0-IMPLEMENTATION-OPTIONS.md). Штаты, политика, кризисы, фронтир, религия/законы, финансы, наука и армия требуют выбора архитектуры/проверки. G0 еще не закрыт; код/тесты отсутствуют.

G0: предметная концепция согласована владельцем с ограничениями D018. Подготовлен [технический генеральный план v1.0](ROADMAP.md). Следующий шаг G1 — исследование по открытым источникам, затем локальная read-only инвентаризация точной версии EU4/DLC/GEKS, до G2 ни один прототип не считается работоспособным. Код мода отсутствует, тесты не проводились. Доступ к ПК сейчас не требуется; позже необходимы реальные игровые файлы/запуски. Календарь, количественные параметры и технический выбор остаются открыты.

G1-B: [историко-балансовый реестр v0.1](../research/G1-B/README.md), 95 исторических точек, 50 штатов, 78 выборочных числовых ориентиров. Статус В работе; G1-A не изменён. Нужны проверка оставшихся стран, миссии/реформы, локальная версия и баланс стека. XLSX не синхронизирован.

G1-B v0.2: 224 числовых строк по идеям и выбранным миссиям; 12 прежних пробелов разобраны, MGE наследует идеи, LAN исправлен. [Доказательства](../research/G1-B/BALANCE_V02_EVIDENCE.md). Статус В работе; нужна версия/DLC, сверка v0.1, миссии и реформы остальных держав. XLSX не обновлён. G1-A без изменений.

G1-B v0.3: 301 числовых строк; 78 исходных ориентиров сверены с публичными версиями; USA vanilla/PRU/FRA и фазовый бюджет. [Аудит](../research/G1-B/BALANCE_V03_AUDIT.md). В работе. XLSX не синхронизирован, G1-A не затронут.

G1-B v0.4: 383 числовых строк; морские/торговые державы, условные привилегии и T8 реформы, примеры для USA. [Отчёт](../research/G1-B/BALANCE_V04_MARITIME.md). В работе, локальная версия/DLC не подтверждены. G1-A не затронут, XLSX не синхронизирован.

G1-B v0.5: 470 числовых строк, континентальные/северные державы, MGE Frontier прецедент 1.37, локальные и условные эффекты. [Отчёт](../research/G1-B/BALANCE_V05_CONTINENTAL.md). В работе. Не утверждены числовые награды USA; локальная версия/DLC и полный каталог остаются открыты. G1-A не затронут, XLSX не синхронизирован.

G1-B v0.6: 532 числовых строк, последние семь стран рассмотрены, [матрица покрытия](../research/G1-B/BALANCE_COVERAGE.csv). В работе: пробелы реформ и миссий, точечная историческая и локальная сверка, бюджет. [Отчёт](../research/G1-B/BALANCE_V06_FINAL_COUNTRIES.md). XLSX не синхронизирован, G1-A не затронут.

G1-B v0.7: 649 числовых строк, реформы 26/29 тегов, выборки миссий 29/29 с оговоркой MGE. [Отчёт](../research/G1-B/BALANCE_V07_REFORMS.md). В работе: риск-аудит, историческая/локальная сверка, сценарный бюджет. XLSX не синхронизирован; G1-A не изменён.

G1-B v0.8: 657 числовых строк, риск-регистр, фазовые гипотезы, [аудит](../research/G1-B/BALANCE_V08_AUDIT.md), [handoff](../research/G1-B/G1A_HANDOFF.md). В работе; G1-A не изменён, XLSX не синхронизирован.

G1-B v0.8 history: 50/50 дат штатов сверены с CRS, 15/95 исторических точек получили точечные источники, [отчёт](../research/G1-B/HISTORICAL_SOURCE_AUDIT.md). В работе: оставшиеся исторические профили и локальная сверка. G1-A без изменения, XLSX не синхронизирован.

G1-B v0.9: 56/95 основных исторических сюжетов имеют точечное подтверждение, 7 частично; 50 дат ранее проверены, 11 штатов получили уточнения отдельных аспектов, Ford/GE дополнены. [Источники](../research/G1-B/HISTORICAL_V09_EVIDENCE.md). Баланс 657 числовых строк без изменений. В работе; G1-A не затронут, XLSX не синхронизирован.

G1-B v0.10: все 95 точек с конкретными источниками (90 основные сюжеты, 5 частично), 50 дат штатов, 19/50 хозяйственных аспектов; 657 числовых ориентиров без изменений. [Итоговый публичный пакет](../research/G1-B/PUBLIC_RESEARCH_HANDOFF.md). В работе до локальной и исторической приёмки. XLSX не синхронизирован, G1-A не затронут.

G1-B v0.11: публичная обзорная база закрыта по покрытию (95/95 основных сюжетов, 50 дат и хозяйственных аспектов, 16 общин, 8 компаний, 657 чисел). [Заключительный обзор](../research/G1-B/HISTORICAL_V011_EVIDENCE.md). Не полная проверка: G1-B остаётся В работе до локальной приёмки; G1-A без изменения; XLSX не синхронизирован. Не запускать новые массовые веб-итерации без необходимости.

## Актуальное состояние — объединение G1/G2
[G1-G2-INTEGRATION](G1-G2-INTEGRATION.md) имеет приоритет над предыдущими статусами. G1-A/A.2 и G1-B v0.11 публичные исследования завершены; локальный инвентарь получен. G1-A и G1-B На проверке; G2 В работе (6 миссий, событие, генератор и 10 статических тестов в dev/g2-static). T1 локальный граф 80/157, без циклов, не runtime. Следующий шаг — точечная проверка ванильной USA grid, tier/potential reform, GEKS format и выбранных P1 keys, затем G2-1 тестовый ZIP. Не повторять общие исследования. Main и dev не слиты; актуальные исторические данные читать из main v0.11. XLSX обновлён локально, загрузка в GitHub не подтверждена.

G2.1: preflight получен и проанализирован, 4 vanilla USA missions slot1, обе реформы одного уровня, GEKS English-header BOM. [Native pilot](https://github.com/Ramoomes/American-Destiny/tree/dev/g2-static/prototype/g2-native): 6 миссий slot5, 2 решения, событие, локальный модификатор, два тестовых ZIP (EN/RU), исходники сверены по SHA, архивы CRC OK. Не GAME PASS. G1-A/B На проверке, G2 В работе; следующий шаг реальный запуск. XLSX v1.5 экспортирован в чате; загрузка бинарника в GitHub не подтверждена.

## Offline v0.2 — по разрешению владельца
[Результаты и следующий пакет](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V02.md). 48 mission blueprint, 62 edges, 95 historical IDs; 50 state registry (candidate areas, no approved IDs), 9 module contracts, guarded T1 and state generators, frozen pilot reproducible. G3 and G5-A–E В работе (draft/tools only); G2 remains untested; no gate waived. No changes to G2.1 archives. XLSX v1.6 exported separately, not uploaded to GitHub.

Offline v0.3: [48 typed specs, state anchors and isolated law/charter lab](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V03.md); 95 conditions, 64 reward entries, 118 unique local candidate IDs (not approved boundaries), 8 experimental decisions, 256 logical slot cases. G2.1 unchanged, no game PASS; XLSX v1.7 exported separately, GitHub binary not synced. 🟢 Можно продолжать.

Offline v0.4: [migration/frontier/Union lab and adapter catalog](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V04.md). 9 decisions, 4 events, 7 modifiers, 40 loc keys per language, 303 model assertions (not native execution). 45 semantic keys catalogued, 28 unresolved, all new mission emission disabled. G2.1 unchanged. XLSX v1.8 supplied separately if export succeeds; no GitHub binary upload. 🟢 Можно продолжать.

Offline v0.5: [compiler, diplomacy and charter lifecycle](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V05.md). 6 frozen pilot missions, 42 blocked adapters; 7 compiler assertions, 352 independent credit model assertions. Native loan not implemented; lab builder written, actual archive not built. G2.1 unchanged. XLSX v1.9 separate, GitHub binary not synced. 🟢 Можно продолжать.

Offline v0.6: [G2.6 expanded candidate](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V06.md). 13 missions, 7 new, 35 remaining un-emitted; EN/RU mission-only ZIPs locally built and hash/CRC checked. G2.1 frozen. No native pass; integrated lab not built. 🟢 Можно продолжать.

[Offline v0.7](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V07.md) — 27/48 миссий-кандидатов (20 USA, 7 колонии); 21 не выгружена. G2.1/G2.6 неизменны; без игрового PASS. 🟢 Можно продолжать.

[Offline v0.8](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V08.md) — 35 базовых миссий-кандидатов, 41 с политическим модулем, 7 остаются. Границы штатов не утверждены; G2.1/G2.6 неизменны; без игрового PASS. 🟢 Можно продолжать.

[Offline v0.9](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V09.md) — 48/48 миссий-кандидатов (41 USA, 7 колонии), 50 тестовых территориальных регистраций и согласованная помощь. Полный пакет зависит от лабораторий; границы не утверждены; без игрового PASS. 🟢 Можно продолжать.

[Offline v1.0](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V10.md) — G2.9 единая лаборатория в GitHub, 48 миссий-кандидатов и 20 новых проектов (68 всего). Статические проверки ссылок пройдены; исправлены скобки дипломатического события. Локальный ZIP не создан, игрового PASS нет. 🟢 Можно продолжать.

[Offline v1.1](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V11.md) — проектная пятиколоночная схема 68 миссий; 55 кандидатов с кодом и 7 новыми модификаторами. G2.9 неизменён; игровой интерфейс и награды не проверены. 🟢 Можно продолжать.

[Offline v1.2](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V12.md) — 63/68 миссий-кандидатов, 5 платных решений, 4 новых модификатора. Территориальные условия по областям; исторические границы и сделки не реализованы. G2.9 неизменён; без игрового PASS. 🟢 Можно продолжать.
