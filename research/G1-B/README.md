# American Destiny — G1-B, историко-балансовый реестр v0.1

25.12.2026. Частичное выполнение: историческая база A–K первого прохода, 95 контрольных точек, 50 штатов, 8 корпоративных профилей, 16 профилей общин, 6 кандидатов CSA, 78 числовых записей по национальным идеям. Не окончательный дизайн миссий и не игровой код. D018 имеет приоритет. Источники прочитаны/найдены через веб, обзорные источники не заменяют точечную проверку каждой записи. Даты штатов — CRS R47747; специализации предварительные, не EU4 goods. Версия EU4/DLC не установлена.

## Навигация
- [ARMY_AND_NAVY.md](ARMY_AND_NAVY.md)
- [BALANCE_RECOMMENDATIONS.md](BALANCE_RECOMMENDATIONS.md)
- [CIVIL_WAR_AND_CONFEDERACY.md](CIVIL_WAR_AND_CONFEDERACY.md)
- [COLONIAL_AMERICA.md](COLONIAL_AMERICA.md)
- [ECONOMY_AND_CORPORATIONS.md](ECONOMY_AND_CORPORATIONS.md)
- [GLOBAL_HEGEMONY.md](GLOBAL_HEGEMONY.md)
- [HISTORICAL_TIMELINE.csv](HISTORICAL_TIMELINE.csv)
- [IMMIGRATION.md](IMMIGRATION.md)
- [INTERNAL_POLITICS.md](INTERNAL_POLITICS.md)
- [REVOLUTION_AND_FEDERATION.md](REVOLUTION_AND_FEDERATION.md)
- [SCIENCE_AND_EDUCATION.md](SCIENCE_AND_EDUCATION.md)
- [STATES_AND_FRONTIER.md](STATES_AND_FRONTIER.md)
- [STATES_REFERENCE.csv](STATES_REFERENCE.csv)
- [TRADE_AND_FOREIGN_POLICY.md](TRADE_AND_FOREIGN_POLICY.md)
- [VANILLA_BALANCE_REFERENCE.csv](VANILLA_BALANCE_REFERENCE.csv)
- [PROGRESS_REPORT.md](PROGRESS_REPORT.md)
- [FINAL_REPORT.md](FINAL_REPORT.md)

## Источники и права
- L: https://www.loc.gov/classroom-materials/united-states-history-primary-source-timeline/
- C: https://www.loc.gov/classroom-materials/united-states-history-primary-source-timeline/colonial-settlement-1600-1763/
- R: https://www.loc.gov/classroom-materials/united-states-history-primary-source-timeline/american-revolution-1763-1783/
- N: https://www.loc.gov/classroom-materials/united-states-history-primary-source-timeline/new-nation-1783-1815/
- A: https://www.archives.gov/milestone-documents/list
- F: https://history.state.gov/milestones/all
- I: https://www.loc.gov/classroom-materials/immigration/
- D: https://www.loc.gov/classroom-materials/immigration/native-american/removing-native-americans-from-their-land/
- E: https://www.loc.gov/classroom-materials/industrial-revolution-in-the-united-states/
- B: https://www.federalreservehistory.org/essays/panic-of-1907
- V: https://www.navy.mil/Navy-250/Get-Involved/Navy-History-Fact/
- P: https://www.uspto.gov/patents/milestones
- M: https://history.state.gov/milestones/1801-1829/monroe
- W: https://history.state.gov/milestones/1937-1945/bretton-woods
- T: https://www.everycrsreport.com/reports/R47747.html
Краткие авторские пересказы, ссылки, без копирования игровых файлов и длинных цитат. Дата доступа 2026-12-25; права на оригинальные материалы принадлежат их владельцам; лицензии для переиспользования кода/иллюстраций не проверены, ничего не заимствуется. Уровень источника: архивы, LOC, Office of the Historian, CRS, ведомства; баланс — неофициальный справочник и исторические patch notes. Не подтверждённую локальную проверку не выдавать за завершённую.

## v0.2 — 2026-12-25
[Дополнение баланса и доказательства](BALANCE_V02_EVIDENCE.md): 224 числовых строк (78 ранее + 126 идей + 20 наград миссий), MGE — отдельная структурная запись, FLO→LAN. Все прежние 12 пробелов рассмотрены. Новые данные с метками версии, старые данные не перепроверены. Приоритет над v0.1 в вопросах покрытия каталога; история без изменений.

## v0.3 — 2026-12-25
78 исходных строк v0.1 сверены с версионными публичными таблицами; VEN исправлены +50% naval force limit и -10% tech cost. +31 идей, +46 миссий/событий/реформ/механик, 301 числовых строк всего. [Аудит и фазовый бюджет](BALANCE_V03_AUDIT.md). USA vanilla, PRU и FRA дополнены. Не полный каталог, версия/DLC локально не подтверждены. Следующий блок: миссии/реформы морских держав. G1-B В работе; XLSX не синхронизирован; историческая база не изменена.

## v0.4 — 2026-12-25
[Морские и торговые державы](BALANCE_V04_MARITIME.md): +82 числовых записей по ENG/GBR, CAS/SPA, POR, NED, VEN; всего 383. Изучены выбранные миссии и торговые реформы, условные дипломатические эффекты, привилегии, несовместимые реформы и локальные награды. Не полный inventory; старые разделы 1.35/1.36 и смешанные версии маркированы. Следующий пакет — центрально-/восточноевропейские и северные державы, Китай/Монголия; локальная сверка остаётся. История v0.1 без изменений. G1-B В работе, XLSX не синхронизирован, G1-A не затронут.

## v0.5 — 2026-12-25
[Континентальные и северные державы](BALANCE_V05_CONTINENTAL.md): +87 числовых записей, всего 470. HAB/POL/TUR/MOS/RUS/SWE/DAN/NOR/MNG/MGE рассмотрены выборочно; подтверждён релизный прецедент Siberian Frontier у MGE 1.37, не подтверждена реализация USA. Выделены локальные эффекты, временная реконструкция, условное торговое влияние и дорогие capstones. Некоторые версии/условия требуют сверки; не полный список реформ. Следующий блок SCO/BRA/ITA/MLO/GEN/LAN/NAP и матрица полноты. G1-B В работе, история без изменений, XLSX не синхронизирован, G1-A не затронут.

## v0.6 — 2026-12-25
[Последние семь стран и покрытие](BALANCE_V06_FINAL_COUNTRIES.md) — +62 числовых записей, всего 532. [Матрица покрытия](BALANCE_COVERAGE.csv) по 29 тегам. Все требуемые страны рассмотрены по идеям/миссионной структуре, но полный каталог реформ, отдельные деревья и локальная проверка не завершены. Нет числовых реформ по 22 тегам; нет числовой миссионной выборки по 2 тегам. История без изменений; следующий пакет v0.7 — пробелы реформ и аудит источников. G1-B В работе, XLSX не синхронизирован, G1-A не затронут.

## v0.7 — 2026-12-25
[Государственные реформы и наследуемые деревья](BALANCE_V07_REFORMS.md): +117 числовых строк, всего 649. USA American/Federal Republic подтверждены как альтернативы; PRU/MGE миссионные выборки добавлены (MGE только при подходящем наследовании). [Матрица покрытия](BALANCE_COVERAGE.csv): 26/29 тегов имеют числовую выборку реформ, 29/29 миссий; не полный инвентарь. Версия многих реформ не установлена, локальной проверки нет. Следующий блок — риск-аудит и оставшиеся BRA, ITA, GEN реформы, историческая точечная сверка и фазовый бюджет. G1-B В работе, G1-A не затронут, XLSX не синхронизирован.

## v0.8 — 2026-12-25
[Аудит](BALANCE_V08_AUDIT.md): 657 числовых строк (+8), выборки по 29/29 тегам; generic/inherited отмечены. [Риск-регистр](BALANCE_RISK_REGISTER.csv): 3 карантинные записи, P1=287, P2=367. [Фазовые гипотезы](USA_PHASE_BUDGET_HYPOTHESES.csv): 17 показателей, не утверждённые награды. [Историческая сверка](HISTORICAL_SOURCE_AUDIT.md): 50/50 дат, 15/95 точечных anchors в этом проходе. [Handoff](G1A_HANDOFF.md): версия, DLC, scopes, stacking, география и торговля. Публичное покрытие есть, индивидуальная историческая проверка и локальная сверка не закончены. G1-B В работе, G1-A не затронут, XLSX не синхронизирован.

## v0.9 — 2026-12-25
[Исторические источники](HISTORICAL_V09_EVIDENCE.md): 48 уточнений, 56/95 основных сюжетов с точечными ссылками, 7 частичных; 11 уточнённых профилей штатов (не полная проверка). Ford/GE, миграция, территориальные договоры. 657 числовых записей без изменений. В работе; G1-A не затронут, XLSX не синхронизирован.

## v0.10 — 2026-12-25
[Историческая сверка](HISTORICAL_V010_EVIDENCE.md): 39 ранее обзорных/частичных точек получили источники, 90/95 основных сюжетов подтверждены по статусам, 5 частично; 50 дат ранее сверены; 19/50 штатов с отдельным хозяйственным аспектом. [Итоговый публичный пакет](PUBLIC_RESEARCH_HANDOFF.md). 657 балансовых записей неизменны. Публичная база подготовлена, но локальная сверка и исторические профили остаются открыты. G1-B В работе; G1-A не затронут, XLSX не синхронизирован.

## v0.11 — 2026-12-25
[Заключительный исторический обзор](HISTORICAL_V011_EVIDENCE.md): 95/95 основных сюжетов с конкретными источниками, 50/50 дат и хотя бы одного хозяйственного аспекта по статусам реестра, 16 профилей общин с источниками, 8 корпораций. [Штаты v0.11](STATE_ECONOMY_V011.csv), [общины](MIGRATION_EVIDENCE.csv). 657 числовых ориентиров и 17 бюджетных гипотез без изменений. Публичный обзор закрыт как выборка, не полная локальная приёмка; G1-B В работе до G1-A/G2. XLSX не синхронизирован. Следующий шаг — объединение с G1-A и точечная проверка по локальным файлам, без новых массовых веб-итераций.
