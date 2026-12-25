# G1-A — Итог 25.12.2026
**На проверке.** Веб-этап завершён; G1-A целиком не засчитывается до локальной проверки. 69 карточек по A–H: CONFIRMED 25; LIMITED 7; PROTOTYPE REQUIRED 32; FALLBACK 3; DROP 2. [Матрица](FEASIBILITY_MATRIX.csv) · [Навигация](README.md).
- Изучены G0/D018, все необходимые M01–M11, T01–T02, R01, прогресс. Initial main 03c59594; при подготовке main 696335a856217bc70101edfaa92e4705fce5a6e7 содержит отдельный [G1-B v0.1](../G1-B/FINAL_REPORT.md) (95 исторических точек, 50 штатов, 78 tentative balance inputs). Его файлы не меняются.
- Первичные источники: Paradox 1.35/1.37 official DLC docs, CWT pinned schema (MIT), сторонние native 1.37.5.0 observations. [American Century](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) real formation + four claims + independent saves; не наше доказательство, natural CN not completed by author. [Внешние референсы](EXTERNAL_MODS.md).
- Проверено новое: опубликованная vanilla topology 80/159, 7 sources, 3 ends, Kahn 80/80. T1 −2 outgoing (Chesapeake→St Lawrence и Channel) yields 157 edges/4 ends/80 nodes. T2/T3/T4 DAG; неправильные reverse arcs Pol→CA и Nippon→CA — 22/80, reject. Existing Cape→Ivory→Caribbean→Ches, Pacific Philippines→Polynesia→Panama→Caribbean→Ches; no new Atlantic routes needed for reachability. [Receipt](TRADE_GRAPH_RECEIPT.json). Not game/AI/income proof.
### Выбор для следующих этапов — предложения, не утверждённая реализация
| Пакет | Рекомендуемое решение и gate |
|---|---|
| G2 core | Реальная vanilla formation + 5–10 миссий, одна реформа/штат/локализация; exact source + native click/reload, no fake PASS. |
| G5-A trade | V0 baseline, T1 Chesapeake only prototype. T2 if needed; если колонизация/AI ломается → vanilla graph+trade power. |
| G5-B M10/corporations | One real culture center/one wave, conditional units+cap bonus; one corporation slot, cost/upkeep, no repeat. |
| G5-C | Parliament and laws, one generic power interaction if useful. Fallback decisions. |
| G5-D | Optional CSA playable short split/reunify; otherwise disaster/rebels. |
| G5-E | Consent-based bilateral pact/one loan with cash conservation; simplify or exclude under D018. |
| G5-F/G/H | Optional content, espionage/buildings low priority, date extension isolated after actual proof; no technologies beyond timeline. |
| R02 | GEKS compatibility gate, no full translation here. |
### Не доказано
Exact installed version/DLC/GEKS, actual vanilla files and province→historical state IDs/goods, engine/GUI/AI and economic compatibility, actual game run. [Local required inventory](LOCAL_FILES_REQUIRED.md). Do not repeat the open-web study from scratch or generate full content before G2/G3.
### Фактический режим
Dot own tools, primary docs/source repository reading, deterministic JS graph arithmetic, no full mod code. Модель/режим и ресурс Dot не подтверждены. Субагенты 0; отдельные Work/Codex 0; paid API 0; CI 0; game launches 0; user PC 0; EXE/DLL/geometry unchanged. В рамках G1-A нет native PASS. Документированная гипотеза не считается реализацией.
