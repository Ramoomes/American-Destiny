# Итог углублённого независимого аудита G1-A.2
25.12.2026 · G1-A.2 · Исследование, D018. Не реализация.

**Статус:** веб-аудит завершён, G1-A остаётся «На проверке». Не начата разработка и не пройден G2. Гипотезы не повышают статусы реализации.
## Измеримое
- Перепроверены все 69 IDs прежней FEASIBILITY_MATRIX, без пропусков/дублей. 3 VERIFIED (new graph calculations), 31 CORROBORATED (narrow technical statement with additional sources), 5 WORKAROUND FOUND, 9 SIMPLIFICATION FOUND, 11 COMMUNITY REPORTED, 10 LOCAL TEST REQUIRED. Категории mutually exclusive as main result; все 69 сохраняют родительский status до runtime, not 34 live proofs. Нет установленного факта CONTRADICTED о прежней DAG topology, но новое обязательное ограничение serialization order, раньше не проверенное, меняет применимость T2–4. Не выставлено новых GAME PASS.
- 102 уникальных нормализованных ссылок в реестре, 90 URL не были в исходных документах по literal normalized URL compare; источники не все независимы. 24 строк каталога проектов/вариантов включая 3 явно прежних и одно семейство Half Reversed; 21 строк новых референсов относительно каталога G1-A (не все уникальные семейства), часть old/version unknown. 26 строк инструментов/методов; 24 рисков Red Team. [Источники](SOURCES.md), [матрица](FEASIBILITY_RECHECK.csv), [каталог](AMERICAN_MODS_CATALOG.csv).
## Десять наиболее ценных находок
1. T2/T3/T4 имеют по одному нарушению исходного порядка. Stable Kahn moves 11/14/14 positions; T1 и V0 zero. DAG не engine pass. [Trade](TRADE_DEEP_AUDIT.md).
2. T1 прекращает все пути Chesapeake к европейским целям, T3 и California; Caribbean→Channel теперь на 1 дугу длиннее. Полная trade reversal у другого автора дала observer without crash, но AI stopped colonization. V0 default + T1 observer only.
3. No-log crash from invalid province ID reported by Etch developer (1.37.5) → static exact-ID allowlist before game, not rely logs.
4. Paradox lessons 1.35: excessive branches and reform permutations cost disproportionately → five columns, fewer split branches, native tiers.
5. Anbennar tabs author reports retained completion and less lag but ready-alert only current tab; don't impose tabs by default.
6. GEKS 1.36 actual author report localization line-volume problems → additive short new loc + vanilla canaries, no big copy.
7. Expanded Colonial Regions author claims engine CN spawn restrictions plus mod conflicts → no colonial-region rewrite; real natural formation test.
8. Verified public MIT eu4-indexer source provides file/entity/loc resolution and causal refs, candidate to reduce future manual search. No install, no content export. 
9. AI acceptance and sending differ; add_loan lacks lender field in published signature, choose one consensual action or native subsidies, not full market.
10. Explicit state province_group, ownership modifier lifecycle plus tier bug report → admission reward separate from active state bonus, one reform tier, no global poll, deterministic manifests. 
## Decisions
Do not copy old map/modern states, new tech, global country AI, excessive tabs/GUI, live DLC swap, DLL/EXE/Anvil/Tongs, full GEKS or global population simulation. No actual license grants inferred from Workshop visibility. Recommended first release: V0 and economic trade fallback, native missions/laws/actual culture centers/state groups; optional T1, CSA, loans, corporations, date only if small G2 passes. [Architecture](RECOMMENDED_ARCHITECTURE.md) · [Local gate](LOCAL_TEST_PRIORITY.md) · [Red Team](RED_TEAM_RISKS.csv).
## Access gaps
Paradox threads blocked; X/Twitter/Discord public search gave no reliable relevant content; Nexus/ModDB and YouTube metadata surveyed, no video playback. No claims of direct private access. Exact installed version/DLC/GEKS and state IDs missing. No source proves the exact T1 effect on AI, numeric modifier cap, max mission count, loan AI sending, CSA unit transfer or post-1821 stable gameplay. 
## Resource report
Dot direct tools (web search, GitHub connector and deterministic JS; cloud only for workbook). Model/reasoning/usage not confirmed; 0 additional agents, Work/Codex, paid API, CI, user PC/game launches. No mod code written. Main and G1-B content untouched, separate branch. 

Дополнительная сверка с G1-B v0.5 обнаружила официальный прецедент Siberian Frontier у реформы MGE в 1.37; прочитан релиз [P13](https://store.steampowered.com/news/posts/?appids=236850&enddate=1716570024&feed=steam_community_announcements). Это сильнее старой аналогии лишь с Россией.