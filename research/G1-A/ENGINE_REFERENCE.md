# A — Движок, структура и основы PDXScript
G1-A / 25.12.2026 / открытые источники и статическое исследование, **не GAME PASS**. [Навигация](README.md) · [Матрица](FEASIBILITY_MATRIX.csv). Пин источников и ограничения в ENGINE_REFERENCE/FINAL_REPORT.

## Версия и качество источников
Референс G1-A: **EU4 1.37.5.0 Inca (491d)** — подтверждён для сторонних наблюдений [American Century](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) и [извлечения торговой карты](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/README.md), не для установленной пользователем копии. 1.37 Inca — официальный [changelog](https://store.steampowered.com/news/posts/?appids=236850&enddate=1722613106&feed=steam_community_announcements); Paradox в октябре 2024 интегрировал Art of War, Common Sense, Rights of Man и Digital Extreme Upgrade в базовую игру ([анонс](https://store.steampowered.com/news/posts/?appids=236850%2C241364%2C278711%2C241369%2C241370%2C295222%2C295221%2C279623%2C241372%2C278710%2C279621%2C279620&enddate=1726844611&feed=steam_community_announcements)). Остальные DLC, магазин/точный билд, активные моды и GEKS владельца всё ещё неизвестны. Не заявлять последнюю сборку/точный checksum пользователя по чужому запуску.
CWTools — первичный исходник стороннего валидатора, а не спецификация движка 1.37.5. Указанный в карточке ключ «подтверждён» на уровне схемы либо конкретного наблюдения автора; только нативный тест American Destiny доказывает его реальное поведение. Статус CONFIRMED означает возможность механизмов, не PASS проекта. В спорных местах статус PROTOTYPE REQUIRED/LIMITED/FALLBACK/DROP. 
Пин [CWTools EU4 config](https://github.com/cwtools/cwtools-eu4-config/tree/a85622d368bbb7afca938ed70fdd5eda44aec769) лицензия MIT, и [American Century](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c) без подтверждённой лицензии для повторного использования кода. Публичная документация и исходники стороннего проекта изучены, не копируются. 

## Рекомендуемый макет будущего исходника
```
american_destiny.mod
american_destiny/
  descriptor.mod
  common/
    scripted_triggers/ad_core.txt
    scripted_effects/ad_core.txt
    event_modifiers/ad_core.txt
    government_reforms/ad_usa.txt
  decisions/ad_usa.txt
  events/ad_usa.txt
  missions/ad_usa.txt
  localisation/ad_usa_l_english.yml
```
Это план файлов, не созданный мод. Внешний descriptor указывает на папку внутри userdir; internal descriptor и внешний согласуются, проверять actual launcher. Данные в отдельных файлах; override по пути и типу не эквивалентен override по ID. Не использовать replace_path. Для формата EN L_English/BOM проверить local, не применять автоматически к GEKS. Идентификаторы ad_, event namespace american_destiny. Не загружать EXE/игровые файлы в публичный GitHub.

## Малый оригинальный иллюстративный фрагмент
Не исполнялся; ключи найдены в [decision schema](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/decisions/decisions.cwt), [effects](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt), [triggers](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt). Не копировать чужое содержимое. Token names and contexts are known, actual vanilla resolution/validation pending.
```text
country_decisions = {
    ad_research_smoke = {
        potential = { tag = USA }
        allow = {
            is_at_war = no
            NOT = { has_country_flag = ad_research_smoke_done }
        }
        effect = {
            set_country_flag = ad_research_smoke_done
            add_prestige = 1
        }
        ai_will_do = { factor = 0 }
    }
}
```
В G2 добавить две локализации ad_research_smoke_title/desc, проверить доступность и истинный прирост (не в тестовом setup). Флаг записать в той стране, которая получает reward; предохранить от повторов. Не переносить это тестовое решение в релиз. Скрипт для province scope требует явного перехода и проверенного ID; ROOT остаётся исходным scope, PREV — непосредственным предыдущим в соответствующем стеке. Не воспринимать FROM как универсального владельца. Одноразовый startup must be idempotent: в стороннем нативном опыте reload повторно запускал startup.
### Границы
Отдельной статистики населения, типа новой цивилизации, произвольного графического gameplay-виджета, динамического изменения торгового направления без внешнего движка не считать подтверждёнными. Сначала короткий тест и fallback. Обычная модификация checksum исключает официальный achievement/ironman certification; собственные достижения — события/решения.

## Технические карточки (10)
### A01 · Структура и descriptor — CONFIRMED
- **Поддержка:** Да; локальный мод, схема упаковки подтверждена чужим нативным проектом.
- **Ванильный аналог:** American Century/Brittany
- **Пути:** *.mod; descriptor.mod; missions/; common/; events/; localisation/
- **Проверенные ключи / кандидаты:** supported_version; name; path (в наружном descriptor)
- **DLC:** Нет; точный launcher проверить
- **Минимальный пример / граница:** Отдельный ad_*.txt и descriptor; path относительный к userdir.
- **Сложность:** Низкая. **Риск:** Неправильная вложенность/путь, конфликт имени.
- **Тест:** Чистый playset, обнаружение и загрузка, ZIP после извлечения.
- **Рекомендация:** Два дескриптора, без replace_path, mod только после G2. **Fallback:** Ручная установка из ZIP.
- **Источники:** [AUTO](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)

### A02 · Переопределение и порядок загрузки — CONFIRMED
- **Поддержка:** Loose-file с тем же именем может подавить ванильный файл; точные правила типов и приоритет проверить.
- **Ванильный аналог:** Vanilla USA_Missions против custom series
- **Пути:** missions/; common/; launcher playset
- **Проверенные ключи / кандидаты:** same-name override; replace_path запрещён в core
- **DLC:** Нет
- **Минимальный пример / граница:** Точечный новый файл; для USA vanilla override только после инвентаря.
- **Сложность:** Средняя. **Риск:** Два одинаковых ID, потеря чужих миссий, GEKS.
- **Тест:** Сравнить исходный и эффективный список, vanilla CN/USA/other tag.
- **Рекомендация:** Новые имена по умолчанию, минимальное перекрытие. **Fallback:** Дополнять свободные slots до проверки.
- **Источники:** [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) · [AUTO](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c)

### A03 · PDXScript, triggers/effects/scopes — CONFIRMED
- **Поддержка:** Да; country/province/trade_node и ROOT/FROM/PREV — различны.
- **Ванильный аналог:** Vanilla event/decision
- **Пути:** common/scripted_triggers; common/scripted_effects; events; decisions
- **Проверенные ключи / кандидаты:** tag; owned_by; has_country_flag; set_country_flag; add_country_modifier
- **DLC:** Нет
- **Минимальный пример / граница:** Country: tag = USA; province: owned_by = ROOT (только в подходящем ROOT).
- **Сложность:** Средняя. **Риск:** Неправильный scope и silently ignored, повторный ключ.
- **Тест:** Статический scope check и положительный/отрицательный runtime.
- **Рекомендация:** Явные входные scope и namespaced funcs. **Fallback:** Развёрнутый локальный блок при сомнительном параметре.
- **Источники:** [CWT](https://github.com/cwtools/cwtools-eu4-config/tree/a85622d368bbb7afca938ed70fdd5eda44aec769) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [DEC](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/decisions/decisions.cwt) · [EVT](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/events/events.cwt)

### A04 · Флаги/переменные/математика — CONFIRMED
- **Поддержка:** Да; флаги страны/провинции, переменные; реальные пределы и сохранение проверить.
- **Ванильный аналог:** Счётчик и цепочка решений
- **Пути:** common/scripted_effects; common/scripted_triggers; events
- **Проверенные ключи / кандидаты:** set_variable; change_variable; check_variable; export_to_variable; set_country_flag; clr_country_flag
- **DLC:** Нет
- **Минимальный пример / граница:** set_variable = { which = ad_counter value = 0 }
- **Сложность:** Средняя. **Риск:** Повторный init при reload; деление на 0; неверный тип/переполнение.
- **Тест:** 0/границы/сохранение/tag switch, отрицательные значения.
- **Рекомендация:** Инициализация один раз; абсолютные счётчики; явные clamp/zero. **Fallback:** Флаги и 2–3 фиксированных стадии.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)

### A05 · Scripted triggers/effects и event targets — CONFIRMED
- **Поддержка:** Да; reusable scopes, transient target не равен постоянному.
- **Ванильный аналог:** Vanilla scripted functions
- **Пути:** common/scripted_triggers; common/scripted_effects; common/scripted_functions
- **Проверенные ключи / кандидаты:** save_event_target_as; save_global_event_target_as; clear_global_event_target; if/limit
- **DLC:** Нет
- **Минимальный пример / граница:** ad_is_usa = { tag = USA } в scripted_triggers; в country trigger ad_is_usa = yes.
- **Сложность:** Средняя. **Риск:** Глобальный target переписывается параллельным событием.
- **Тест:** Одновременные пары, поздний вызов, cleanup.
- **Рекомендация:** Ограничить глобальные targets, проверить локальное наследование цепочки. **Fallback:** Передавать конкретные scopes/фиксированные пары.
- **Источники:** [CWT](https://github.com/cwtools/cwtools-eu4-config/tree/a85622d368bbb7afca938ed70fdd5eda44aec769) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt)

### A06 · On-actions, месячные/годовые события — CONFIRMED
- **Поддержка:** Поддержаны hook-схемы, pulse и события; совместимость hooks runtime.
- **Ванильный аналог:** on_startup; on_monthly_pulse; on_yearly_pulse
- **Пути:** common/on_actions; events
- **Проверенные ключи / кандидаты:** trigger; is_triggered_only; country_event; days; fire_only_once
- **DLC:** Нет
- **Минимальный пример / граница:** Событие только для USA, вызывается ограниченным hook; реальную форму merge сверить.
- **Сложность:** Средняя. **Риск:** Глобальные сканы каждую дату; reload startup; double grants.
- **Тест:** Сейв/перезагрузка и пропущенный pulse; замер 100 лет.
- **Рекомендация:** Инициализация guard, редко проверять USA, не перезаписывать все hooks. **Fallback:** Обычная миссия/решение вместо pulse.
- **Источники:** [ACT](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/on_actions.cwt) · [EVT](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/events/events.cwt) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)

### A07 · DLC и версионирование — LIMITED
- **Поддержка:** Определить активность можно; доступность контента зависит от DLC и сборки.
- **Ванильный аналог:** DLC predicates
- **Пути:** dlc_metadata; common; descriptor
- **Проверенные ключи / кандидаты:** has_dlc; potential; allow
- **DLC:** Common Sense/Art of War/Rights of Man/Digital Extreme интегрированы с 1.37.5; остальные уточнить
- **Минимальный пример / граница:** has_dlc = "Third Rome" — имя сверить с активной установкой.
- **Сложность:** Средняя. **Риск:** False gating; checksum/сейвы, различие owned/enabled.
- **Тест:** Base и фактический набор; расширенная матрица.
- **Рекомендация:** Зафиксировать 1.37.5.0 reference, локальный checksum до G2. **Fallback:** Core vanilla без optional DLC механик.
- **Источники:** [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [INTEGRATED](https://store.steampowered.com/news/posts/?appids=236850%2C241364%2C278711%2C241369%2C241370%2C295222%2C295221%2C279623%2C241372%2C278710%2C279621%2C279620&enddate=1726844611&feed=steam_community_announcements) · [P37](https://store.steampowered.com/news/posts/?appids=236850&enddate=1722613106&feed=steam_community_announcements) · [AUTO](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c) · [ROME](https://store.steampowered.com/app/625050/)

### A08 · Сохранения/смена тега — CONFIRMED
- **Поддержка:** Поддержаны change_tag и swap_non_generic_missions; native пример USA на 1.37.5.0.
- **Ванильный аналог:** Формирование США
- **Пути:** decisions/USANation.txt; common/on_actions; missions
- **Проверенные ключи / кандидаты:** change_tag; switch_tag; swap_non_generic_missions; set_country_flag
- **DLC:** Точный vanilla набор из локального теста
- **Минимальный пример / граница:** change_tag = USA только в собственной проверенной тестовой стране; сохранить ванильное решение.
- **Сложность:** Высокая. **Риск:** Дубли наград, перепутанный тег/игрок, ломаются старые сейвы.
- **Тест:** Direct USA, поздний USA, reload, tag обратно/annex.
- **Рекомендация:** Ванильное формирование + postcondition/idempotent init. **Fallback:** Отдельный старт США, без принудительной смены тега.
- **Источники:** [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt)

### A09 · Hardcoded границы и производительность — LIMITED
- **Поддержка:** Нет динамического переписывания торгового графа или mixed-pop населения чистым script; не все UI/actions произвольны.
- **Ванильный аналог:** Mare Liberum требует DLL; vanilla trade graph
- **Пути:** common/; interface/; defines
- **Проверенные ключи / кандидаты:** Скриптовые keys только при наличии; no EXE/DLL
- **DLC:** Не применимо
- **Минимальный пример / граница:** —
- **Сложность:** Высокая. **Риск:** Циклы, глобальный AI, несовместимость больших override.
- **Тест:** Micro prototypes, 1444 observer, профилирование.
- **Рекомендация:** D018: script first; ни DLL, ни глобальной переработки. **Fallback:** Модификаторы и события.
- **Источники:** [MARE](https://github.com/rdavislee/eu4-per-good-trade/tree/b54d922afcfd5634a22b16e01b1a427be06e9af4) · [GRAPH_PROV](https://github.com/rdavislee/eu4-per-good-trade/blob/b54d922afcfd5634a22b16e01b1a427be06e9af4/docs/v4-owner-agnostic/scripts/README.md) · [P35](https://store.steampowered.com/news/posts/?appids=236850&enddate=1680012082&feed=steam_community_announcements)

### A10 · Глобальная карта/технологии/EXE DLL — DROP
- **Поддержка:** Технически не входит в утверждённый объём.
- **Ванильный аналог:** Total conversion
- **Пути:** map geometry, binaries, global technologies — вне scope
- **Проверенные ключи / кандидаты:** —
- **DLC:** —
- **Минимальный пример / граница:** —
- **Сложность:** Высокая. **Риск:** Глобальные регрессии и затраты.
- **Тест:** Не выполнять.
- **Рекомендация:** Не менять границы/провинции, AI, EXE/DLL, 3D/modern technologies. **Fallback:** Ванильные механики и историческая адаптация.
- **Источники:** [P37](https://store.steampowered.com/news/posts/?appids=236850&enddate=1722613106&feed=steam_community_announcements) · [MARE](https://github.com/rdavislee/eu4-per-good-trade/tree/b54d922afcfd5634a22b16e01b1a427be06e9af4)
