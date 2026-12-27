# Handoff для будущей архитектурной работы (Astra 6.3)
G08 подготовка, не выбор концепции. Префикс ad_, namespace american_destiny, D018, точная 1.37.5, RU/EN GEKS, compatibility before release. Утверждённые сценарии и balance v2.3 не трогать; после завершения v2.3 сверить дельту с pin v2.2, не внедрять напрямую исследовательскую ветку.

## Карта зависимостей фактического v2.2
Схема перечисляет направления зависимостей, не проектирует новые эффекты.
```mermaid
flowchart TD
  Constitution["Конституция / republic / флаги"] --> FederalAct["Федеральный акт"]
  Constitution --> Congress["ad_21_house, ad_21_rift / .2100–2102"]
  HistoricalParty["Исторические партийные флаги (отдельно от majority)"] --> MintOrLandBank["Mint / county land banks"]
  HistoricalParty --> Congress
  Laws["Законы / модификаторы"]
  Congress --> Laws
  FederalAct --> Laws
  Congress --> Tier2["Opt-in Tier2 reforms"]
  Laws --> Tier2
  Laws --> Companies["Хартии / инвестиции / кредит"]
  States["Anchor / integration / owns_core"] --> Corridor["Хабы / corridors live"]
  Corridor --> Companies
  Corridor --> Congress
  Communities["Общины / центры / migration"] --> Congress
  Communities --> Freedom["Conscience act"]
  Freedom --> Continuity["USA continuity"]
  Congress --> Rift["Риск / mediation / union convention"]
  Rift --> Crisis["Truce / event crisis / mobilization"]
  Crisis --> Emancipation["Emancipation"]
  Emancipation --> Reconstruction["Commissioners or schools / rolls"]
  Reconstruction --> Rights["Rights act"]
  Crisis -. "isolated lab only" .-> Disaster["ad_21_sectional / ADS"]
```
Связи подробнее в [AD_AUDIT](AD_AUDIT.md). Историческая партия не обязана определять текущее большинство. Registration/ownership ≠ integration, хартия ≠ investment. Конгресс не должен иметь конкурирующие clocks. Все исходы не зависят от UI как источника состояния.

## Архитектурные задачи (не выполнять в G08)
| ID | Решение, которое требуется принять | Зависимости / доказательство готовности |
|---|---|---|
| H01 | Заморозить актуальный v2.3 pin, сравнить изменения с v2.2, выбрать source of truth для state и save schema. | G08 baseline + v2.3 завершённый checkpoint. Сверить доменные ID, не baseline чужих веток. |
| H02 | Выбрать UX Конгресса: additive native scripted GUI vs нативный Parliament; подробно определить смысл representation and law process. | N01/N03, M01/M04. Минимальная panel показывает house/rift и читает состояние. Отдельный вариант native issue доказывает реальный commit; не оба writers/timers. Функция второй палаты либо абстрактная логика, либо исключение после feasibility. |
| H03 | Решить state contract для партий, шкалы, федерализма и reform attachment. | A02/A03/A05, N02/N04/N05. Не приравнивать 0..4 к голосам/процентам, migration table, no double benefit. Смена власти/reload and fallback. |
| H04 | Контракт федерального закона: eligibility, price, start, failure, enactment, cooldown, repeal, scope. | H02/H03, A06. Общий доменный transition, прежние flags/modifiers, event/action/AI согласованы. |
| H05 | State/territory UX: как представлять 50 штатов (и DC) существующей географией, local programs, сохранение registration/live. | H02/H04; A07, K13. Реальные ID и ownership, loss/regain, никакой новой карты/провинций. |
| H06 | Корпорации и вложения: меню, слоты/снабжение/renewal/credit, cost and upkeep. | H04/H05, A08/A09, D010/D013. Сохранить экономики и 1→3, отдельное утверждение любого нового баланса; отрицательные cases. |
| H07 | Миграция, интеграция, свобода веры: визуализация статуса, ограниченный lifecycle, исторические данные. | H04/H05, A10/A11/A16, D009/D016/D017/D018. Не добавлять POP, не насаждать культуру, не создавать new religion. |
| H08 | Выбрать Union crisis: текущий script vs single native disaster, последствия, триггеры/предупреждения/профилактика. | H02/H03/H04/H05; A12/A13; не дублировать rift. |
| H09 | Решить Civil War и Reconstruction: Safe event path, отдельный experimental go/no-go ADS, фазы/права/repeat guards. | H08/H05; A14/A15; отдельный движковый gate; fallback если сложность несоразмерна D018. |
| H10 | Проверить поддержку vanilla ideas, estates, native DLC. | H02–H09, N06/N07/DLC register. Сопоставление текущих tier/modifier stack, GEKS overlay, other countries. |
| H11 | Минимальный прототип на тестовой ветке: read-only panel + one guarded action, optional issue comparison separately. | H02–H04 утверждены, соответствующие разрешения. STOP, если script scope, effective GUI/load order, runtime unavailable; no GAME PASS by schema. |
| H12 | Модель проверок и интеграция (после архитектуры), EN/RU, test gates, release/rollback. | H01–H11, K01–14/T01–15. Реальные log/saves/deltas отдельно approved, no global replace_path, no new balance before decision. |

## Три сравниваемые архитектурные стратегии, не утверждённые
- **P1: UI facade.** Scripted custom_window + countrygovernmentview или topbar (N01). Read-only шкала из существующих variables, 1–2 кнопки общих domain effects с текущими guard; сохранить текущий цикл. Наименьший объём migration, но shared GUI conflict, интерфейс не нативный parliament, AI отдельно.
- **P2: native government resource + parliament.** Одна/несколько штатных механик и native issue pipeline. Потенциально более встроенный UX, но более глубокая смена состояния/таймеров/сохранений, DLC/selecting reform; ни второй палаты, ни представительства штатов из коробки не доказано.
- **P3: ограниченный гибрид.** Native UI для подтверждённых видов взаимодействия; старые события/решения для сценариев без прямого native аналогa. Один канонический доменный источник; отсутствие второй шкалы-награждателя. Отдельные optional экспериментальные adapters. Нужен точный контракт, исключающий двойной расход/вызов.

Нельзя выбирать P1 только потому что проще, или P2 потому что красивее: сравнить сохранение v2.3, UX число действий, стоимость смены состояния, AI, DLC/GEKS, native prototype and fallback. Не утверждать архитектуру за пользователя.

## Что DOT сможет затем реализовывать самостоятельно (после нового поручения)
- Механически адаптировать согласованные handlers/guards, loc keys EN/GEKS, manifest и read-only GUI definitions для **подтвержденного** шаблона, протестировать static negative controls, copy-free local patch/rollback, и source diff.
- Согласованный single-state transition model, таблицы штатных/культурных/корпоративных статусов, tests на границы, дубли, сохранение semantically modeled, no global cycles. Подтверждать фактически выполненные проверочные шаги.
- Верифицировать ZIP, SHA/CRC, сценарные fixtures, контролировать дубль каталогов и расхождение с предыдущей версией; расширить тестовые адаптеры точечно вместо нового интерпретатора.
- Не может автономно гарантировать runtime rendering, GEKS glyphs, actual AI behavior, save/load semantics и balance without actual authorized engine. Не определяет окончательный политический дизайн, пороги, эффекты, деньги и DLC-политику вместо Astra/владельца.

**Минимальный gate для следующей архитектурной работы:** прочитать README G08, матрицу, AD audit, GEKS tests; получить новый v2.3 commit когда он готов; принять решения H01–H04 и подтвердить native feasibility маленьким сравнимым прототипом. На G08 не запускать ни прототип, ни игру.

