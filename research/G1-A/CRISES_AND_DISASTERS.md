# G — Кризисы и бедствия
G1-A / 25.12.2026 / открытые источники и статическое исследование, **не GAME PASS**. [Навигация](README.md) · [Матрица](FEASIBILITY_MATRIX.csv). Пин источников и ограничения в ENGINE_REFERENCE/FINAL_REPORT.

## Минимальная архитектура
Carve-out D018: один исторически осмысленный кризис через vanilla disaster и rebels, не симуляция глобальной смены экономики. State progression: eligible → rising → active → resolved/reconstruction; can_stop при снятии причин; can_end при завершённых условиях. No repeat via country flag/scope; потеря eligibility не должна оставлять страну навсегда в кризисе. Отложенные события проверяют состояние в момент доставки. Повстанцы только у действительного владельца и в выбранных регионах; изменения правления/экономики ограничены по сроку. 
### Играбельная Confederacy — optional risk prototype
Native split is not established: inventory exact CSA/CS? tag availability vs collision, countries/color/history/cores/initial provinces; test one subset of IDs, initial release/cash/lenders/flags/subject/free state, actual switch_tag is player perspective not change_tag. Для USA и CSA полноценное playable state; не создавать пустой disposable tag. Переход обеих сторон через общую ветку, ни одна историческая миссия не требует проигрыша чтобы unlock. Если стейт сохранения/war/result/AI ломается, не наращивать новый tag — disaster/rebel fallback. 
Историческое содержание причин рабства/юридических прав и реконструкции передаст G1-B. Не романтизировать и не заменять историю ложной причиной. 
После мира: reconciling owner/cores and temporary modifiers, separate rebuilding missions; не автоматическое inherit всей карты при любой peace. Проверить no split, USA win, CSA win, negotiated end, исчезновение тега, сейв и возобновление, старый кризис не повторяется.

## Технические карточки (6)
### G01 · Бедствия с прогрессом — CONFIRMED
- **Поддержка:** Disaster schema supports potential, can_start/stop/end, progress, modifier, on_start/end/monthly.
- **Ванильный аналог:** Vanilla English Civil War
- **Пути:** common/disasters; events; localisation
- **Проверенные ключи / кандидаты:** has_disaster; add_disaster_progress; end_disaster; can_start; can_end
- **DLC:** Vanilla base; special examples depend on DLC
- **Минимальный пример / граница:** Новый disaster с USA-only potential, controlled progress; не выдумывать start_disaster.
- **Сложность:** Средняя. **Риск:** Невозможность остановить, re-trigger forever; страна исчезла.
- **Тест:** 0→100, prevent/stop, duration, end, second run disallowed.
- **Рекомендация:** G2 один кризис с контролируемым условием и отменой. **Fallback:** Временный country modifier + events.
- **Источники:** [DIS](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/disasters.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt)

### G02 · Повстанцы, региональные беспорядки — CONFIRMED
- **Поддержка:** spawn_rebels, local_unrest и rebel types предусмотрены; фактический target scope тестировать.
- **Ванильный аналог:** Vanilla rebel factions
- **Пути:** common/rebel_types; events; event_modifiers
- **Проверенные ключи / кандидаты:** spawn_rebels; local_unrest; has_disaster; set_province_flag
- **DLC:** Нет для базового rebel effect
- **Минимальный пример / граница:** Проверенная province scope, тип существующий; size bounded; числа не утверждены.
- **Сложность:** Средняя. **Риск:** Спавн на чужой земле/массовый, бессмысленный повтор, UI demands.
- **Тест:** Владение, active crisis only, peace, rebels victory/loss, reload.
- **Рекомендация:** Vanilla rebels по кризисным областям, minimum loops. **Fallback:** Адресные локальные modifiers / 1 event.
- **Источники:** [REB](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/rebel_types.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt)

### G03 · Отложенные события и state machine — CONFIRMED
- **Поддержка:** Delayed country_event и flags; событие не гарантировано при потерянной стране.
- **Ванильный аналог:** Vanilla delayed event
- **Пути:** events/; common/on_actions; scripted_triggers
- **Проверенные ключи / кандидаты:** country_event = { id = ... days = ... }; is_triggered_only; has_country_flag; exists
- **DLC:** Нет
- **Минимальный пример / граница:** 1 deferred id, callback сверяет stage и eligibility.
- **Сложность:** Средняя. **Риск:** Stale callback, повторная выдача/reload, gone tag.
- **Тест:** Повторный callback, отмена, смена тега, duration.
- **Рекомендация:** Каждая стадия одноразово; failure/expiry safe exit. **Fallback:** Событие через проверяемый yearly pulse.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [EVT](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/events/events.cwt) · [ACT](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/on_actions.cwt)

### G04 · CSA split / война / playable сторона — PROTOTYPE REQUIRED
- **Поддержка:** release, cede_province, declare_war_with_cb, switch_tag существуют; результат полноценной войны не подтвержден.
- **Ванильный аналог:** English Civil War and USA mods
- **Пути:** common/country_tags; history/countries; events; common/disasters; missions; common/cb_types
- **Проверенные ключи / кандидаты:** release; cede_province; declare_war_with_cb; switch_tag; swap_non_generic_missions
- **DLC:** Exact CSA tag/DLC и условия неизвестны
- **Минимальный пример / граница:** Подготовить tag/candidate provinces после local inventory, не массовый split.
- **Сложность:** Высокая. **Риск:** Переход стороны, чужие cores/subjects, армия/долги/дипломатия дублируются, CTD.
- **Тест:** Две победы, мир, импоссибл split, игрок/AI, потеря столицы, сейв/reload.
- **Рекомендация:** G2 короткий отдельный сценарий; исторические причины рабства/права и последствия, не романтизировать. **Fallback:** Disaster + rebels без отдельной CSA.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [DIS](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/disasters.cwt) · [REB](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/rebel_types.cwt) · [LAND](https://steamcommunity.com/sharedfiles/filedetails/?id=2677462796) · [USAEXP](https://steamcommunity.com/sharedfiles/filedetails/?id=3590291322)

### G05 · Реконструкция / reunification — PROTOTYPE REQUIRED
- **Поддержка:** Скриптовые ownership/flags/modifiers; автоматическое слияние нельзя считать безопасным.
- **Ванильный аналог:** Vanilla reunification decisions
- **Пути:** events; decisions; missions; common/event_modifiers
- **Проверенные ключи / кандидаты:** has_disaster; end_disaster; cede_province; inherit (ограниченно); remove_country_modifier
- **DLC:** Нет для основного fallback
- **Минимальный пример / граница:** После мира verify final state, конец temporary crisis, серия rebuild.
- **Сложность:** Высокая. **Риск:** Дубли cores/деньги, война не окончена; CSA disappears; duplicate reward.
- **Тест:** USA/CSA wins, country absent, peace requirement, repeat/reload.
- **Рекомендация:** Проверенный peace outcome, reconstruction state (не мгновенное вознаграждение); отдельный sandbox. **Fallback:** Восстановление через конец disaster и локальные проекты.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [DIS](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/disasters.cwt)

### G06 · Временные экономические кризисы — CONFIRMED
- **Поддержка:** Temporary duration and flags supported, bounded end.
- **Ванильный аналог:** Vanilla bankruptcy/event chains
- **Пути:** events; common/event_modifiers; disasters
- **Проверенные ключи / кандидаты:** add_country_modifier; remove_country_modifier; num_of_loans; add_inflation; has_country_flag
- **DLC:** Нет для baseline
- **Минимальный пример / граница:** duration = 365; cooldown and max one active crisis.
- **Сложность:** Средняя. **Риск:** Банкротство спиралью, вечные debuffs, shadowed other crisis.
- **Тест:** Начало при пороге, восстановление, истечение, нет денег, повтор.
- **Рекомендация:** Finite events/disasters, one active modifier with cooldown. **Fallback:** Временный локальный debuff.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [DIS](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/disasters.cwt)
