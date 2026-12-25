# B — Миссии и национальный контент
G1-A / 25.12.2026 / открытые источники и статическое исследование, **не GAME PASS**. [Навигация](README.md) · [Матрица](FEASIBILITY_MATRIX.csv). Пин источников и ограничения в ENGINE_REFERENCE/FINAL_REPORT.

## Что уже фактически доказал сторонний проект
[American Century](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) опубликовал контроль EU4 1.37.5.0: ванильное формирование USA реальным действием, переключение в пять серий custom USA missions, четыре реальные mission claims, 31 save/input check и 12 обычных reload сравнений (репозиторий [AUTO](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c)). Это не наш проект, не подтверждение естественной CN origin цепочки: она у автора остаётся открытой. Нужны исходные vanilla файлы `decisions/USANation.txt`, `ColonialNations.txt`, `missions/USA_Missions.txt`, `English_Missions.txt`, `RB_English_Missions.txt`, `events/AmericanRevolution.txt`, `USADLC.txt`, `common/colonial_regions/00_colonial_regions.txt`; имена из отчёта на 1.37.5.0. Автор сообщает условия vanilla formation (ADM 10, мир, свобода или tributary, 10 городов, core capital в восточной Америке, USA не существует); точные исключения и DLC проверить локально, не переписывать решение.

## Граф двигателя
Серия — столбец, позиция — строка. Источник [MISS](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/missions/missions.cwt). Уникальные ID по всем файлам, potential country-scope; generic/non-generic overlap зависит от effective grid. required_missions — явные зависимости внутри миссии, не OR вложенных миссий без прототипа. Если альтернативы обязательны не одновременно, использовать флаги/trigger OR внутри общего узла. potential_on_load и refresh semantics проверить при нормальном старте/сейве; нельзя гарантировать произвольное изменение дерева в середине игры. Динамические ветви не должны оставлять невыполнимый обязательный prerequisite.
Пример оригинальной пары (не игровой PASS):
```text
ad_smoke_series = {
    slot = 1
    generic = no
    ai = yes
    potential = { tag = USA }
    ad_smoke_first = {
        icon = mission_assemble_an_army
        position = 1
        trigger = { is_at_war = no }
        effect = { set_country_flag = ad_smoke_first_done }
    }
    ad_smoke_second = {
        icon = mission_assemble_an_army
        position = 2
        required_missions = { ad_smoke_first }
        trigger = { has_country_flag = ad_smoke_first_done }
        effect = { add_prestige = 1 }
    }
}
```
Icon example seen in author's source; check installed sprites, titles/descs, graph. No actual trigger execution. Test on early/late USA, direct USA, non-USA, independence, before/after real click, loaded save, DLC/GEKS. For G3 manifest: id, phase, tag eligibility, slot/position, prereqs, allow, effect/expiry, reward budget, AI, DLC, source, loc/icon, fallback + test. G1-B supplies historical episodes and comparative reward catalog; do not duplicate history here. Confederacy only if G2 verifies identity and full lifecycle; not generate second tree now.

## Технические карточки (7)
### B01 · Большие деревья, связи и интерфейс — CONFIRMED
- **Поддержка:** Серии с slot, position, required_missions; 5 колонок показаны сторонним native-прогоном.
- **Ванильный аналог:** USA, ENG mission trees
- **Пути:** missions/; localisation/; interface/; gfx
- **Проверенные ключи / кандидаты:** slot; position; generic; potential; ai; trigger; effect; required_missions; provinces_to_highlight
- **DLC:** Зависит от ванильного дерева, custom базу отдельно
- **Минимальный пример / граница:** В документе пример 2 миссий (не запущен).
- **Сложность:** Средняя. **Риск:** Коллизии slot/position, несуществующие prerequisites, GUI/cutoff.
- **Тест:** DAG и static grid; реальный click/reload; разные разрешения.
- **Рекомендация:** 5 колонок сначала, вертикальные фазы; manifest генерировать только G3. **Fallback:** Объединение малых веток и событий.
- **Источники:** [MISS](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/missions/missions.cwt) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)

### B02 · Общие/уникальные и альтернативные миссии — PROTOTYPE REQUIRED
- **Поддержка:** Статические series/potential подтверждены; динамическое обновление/ветвление зависит от точного key.
- **Ванильный аналог:** Domination; generic overridden by non-generic
- **Пути:** missions/; events; scripted_triggers
- **Проверенные ключи / кандидаты:** potential; potential_on_load; swap_non_generic_missions; required_missions
- **DLC:** Domination для ванильных образцов; собственный fallback без него
- **Минимальный пример / граница:** Общая series по OR(tag USA, CSA-кандидат после проверки).
- **Сложность:** Высокая. **Риск:** Недоступный обязательный предок при смене ветки, повторное выполнение.
- **Тест:** Обе формы правления, поздняя независимость, reselect/reload.
- **Рекомендация:** Общее обязательное дерево; опциональные ветки через flags/события; динамические slots только G2. **Fallback:** Один статичный граф с OR условий.
- **Источники:** [MISS](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/missions/missions.cwt) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) · [P35](https://store.steampowered.com/news/posts/?appids=236850&enddate=1680012082&feed=steam_community_announcements)

### B03 · Колония → независимость → USA — PROTOTYPE REQUIRED
- **Поддержка:** Ванильное formation и real USA swap документированы в чужом тесте; естественный colonial run открыт.
- **Ванильный аналог:** American Century; vanilla USA
- **Пути:** decisions/USANation.txt; ColonialNations.txt; events/AmericanRevolution.txt; missions/
- **Проверенные ключи / кандидаты:** any_subject_country; is_colonial_nation_of; num_of_owned_provinces_with; change_tag; swap_non_generic_missions
- **DLC:** Conquest of Paradise/другие колониальные функции — проверить; American Dream content-gate
- **Минимальный пример / граница:** Не менять USANation; собственный флаг обучения выдаётся до/после формирования отдельно.
- **Сложность:** Высокая. **Риск:** Освободить CN и переключить perspective ≠ change_tag; flag collisions.
- **Тест:** Естественная CN, release/play, война/мир, formal formation, direct USA, старый тег.
- **Рекомендация:** Сохранить ванильный путь и eligibility; origin flags у CN, не у сюзерена. **Fallback:** США получают положенную основную ветку и без origin.
- **Источники:** [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) · [AUTO](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c) · [AM](https://store.steampowered.com/oldnews/11508)

### B04 · Национальные идеи — CONFIRMED
- **Поддержка:** Национальные группы задаются скриптом, проверка порядка trigger.
- **Ванильный аналог:** Vanilla country ideas
- **Пути:** common/ideas; localisation
- **Проверенные ключи / кандидаты:** free; start; bonus; trigger; swap_free_idea_group
- **DLC:** Нет для базового формата
- **Минимальный пример / граница:** Новый ad_usa_ideas как candidate, только одна проверенная eligible группа.
- **Сложность:** Средняя. **Риск:** Обе группы совпадают, forced overwrite, чрезмерный стэк.
- **Тест:** Формирование, выбор сохранить старые идеи, DLC и save.
- **Рекомендация:** 7 идей и ambition в G3; баланс G1-B. **Fallback:** Vanilla идеи + ограниченные миссионные награды.
- **Источники:** [IDEAS](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/ideas_and_native_advancements.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)

### B05 · Решения, события, модификаторы — CONFIRMED
- **Поддержка:** Да; отдельные scoped effects, дубли не автоматически исключены.
- **Ванильный аналог:** Vanilla reforms/event rewards
- **Пути:** decisions/; events/; common/event_modifiers; localisation
- **Проверенные ключи / кандидаты:** country_decisions; potential; allow; effect; add_country_modifier; has_country_flag
- **DLC:** Нет для базовых скриптов
- **Минимальный пример / граница:** Country modifier duration = 365; флаг перед наградой; пример в ENGINE_REFERENCE.
- **Сложность:** Низкая. **Риск:** Награда каждый reload, AI выбирает без условий.
- **Тест:** Не готов→готов→клик→повтор→reload, срок expiry.
- **Рекомендация:** Общий reusable reward helper, явный срок. **Fallback:** Одно событие вместо специального UI.
- **Источники:** [DEC](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/decisions/decisions.cwt) · [EVT](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/events/events.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)

### B06 · Играбельная CSA: общее дерево и unique branch — PROTOTYPE REQUIRED
- **Поддержка:** Создание/смена страны script есть; CSA tag/история/переходы неизвестны.
- **Ванильный аналог:** Land of the Free; civil war
- **Пути:** common/country_tags; common/countries; history/countries; missions; events
- **Проверенные ключи / кандидаты:** release; change_tag; switch_tag; swap_non_generic_missions
- **DLC:** Проверить конкретный DLC/ванильный tag
- **Минимальный пример / граница:** Не выбирать CSA ID до инвентаря.
- **Сложность:** Высокая. **Риск:** Дубли flags/миссий, softlock, исчезновение страны, сюжетные ошибки.
- **Тест:** USA wins / CSA wins / no split / reload; playable обе стороны.
- **Рекомендация:** Общая ветка + малая уникальная только Go G2. **Fallback:** Обычное disaster + rebels.
- **Источники:** [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) · [LAND](https://steamcommunity.com/sharedfiles/filedetails/?id=2677462796) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [SUB](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/subject_types.cwt)

### B07 · Хронология и условия эпох — PROTOTYPE REQUIRED
- **Поддержка:** События и flags поддержаны; pacing и календарная привязка продуктовые.
- **Ванильный аналог:** Vanilla dates, tech and ideas
- **Пути:** missions; events; common/scripted_triggers
- **Проверенные ключи / кандидаты:** has_country_flag; had_country_flag; is_year; adm_tech candidate verify
- **DLC:** Нет
- **Минимальный пример / граница:** Стадия зрелости после независимости, условие elapsed flag; точные сроки G1-B.
- **Сложность:** Средняя. **Риск:** Поздний USA не успевает; 100 событий в год.
- **Тест:** 1444 run, late formation, direct USA, no-DLC.
- **Рекомендация:** Привязка к зрелости, не только году; историческое/адаптированное маркировать. **Fallback:** Миссии открывают события вручную.
- **Источники:** [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [EVT](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/events/events.cwt) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)
