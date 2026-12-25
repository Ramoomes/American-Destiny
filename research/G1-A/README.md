# American Destiny — G1-A (техническое исследование)
25.12.2026 · G1-A v0.1: **web research complete / local verification pending.** D018 приоритет. Это не готовый мод; игровой запуск, CI, DLL, EXE, ПК владельца не использованы. [Итог](FINAL_REPORT.md) · [Матрица 69 карточек](FEASIBILITY_MATRIX.csv) · [Прогресс](PROGRESS_REPORT.md). G1-B отдельный историко-балансовый исполнитель.
| Раздел | Документ |
|---|---|
| A — основы | [ENGINE_REFERENCE.md](ENGINE_REFERENCE.md) |
| B — миссии | [MISSION_SYSTEM.md](MISSION_SYSTEM.md) |
| C — правление | [GOVERNMENT_MECHANICS.md](GOVERNMENT_MECHANICS.md) |
| D — территория и культура | [TERRITORY_AND_CULTURE.md](TERRITORY_AND_CULTURE.md) |
| E — экономика и торговля (приоритет) | [TRADE_AND_ECONOMY.md](TRADE_AND_ECONOMY.md) |
| F — дипломатия и кредит | [DIPLOMACY.md](DIPLOMACY.md) |
| G — кризисы | [CRISES_AND_DISASTERS.md](CRISES_AND_DISASTERS.md) |
| H — тестирование | [AUTOMATED_TESTING.md](AUTOMATED_TESTING.md) |
| Внешние референсы | [EXTERNAL_MODS.md](EXTERNAL_MODS.md) |
| Локальный остаток | [LOCAL_FILES_REQUIRED.md](LOCAL_FILES_REQUIRED.md) |
| Доказательство расчёта торговли | [TRADE_GRAPH_RECEIPT.json](TRADE_GRAPH_RECEIPT.json) |
Главное: reference 1.37.5.0, владелец версия/DLC/GEKS неизвестны; 80 узлов/159 маршрутов; имеющиеся Atlantic/Pacific пути к Chesapeake; T1 два удаления edges, 80/80 DAG, 4 ends. Не трогать geometry; сначала vanilla government/formation, Parliament/решения, frontier ability candidate, M10 real center + normalized shares. CSA, credit, deals только short prototype. Никаких обязательных mods/DLL. 
Классы отражают evidence, не GAME PASS: CONFIRMED: 25, LIMITED: 7, PROTOTYPE REQUIRED: 32, FALLBACK: 3, DROP: 2. CONFIRMED = documented mechanism or proven schema/author test; PROTOTYPE REQUIRED = exact behavior needs test; LIMITED = major constraints; FALLBACK = simpler preferred; DROP = out of scope. 
