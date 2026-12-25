# H — Тестирование, инструменты и упаковка
G1-A / 25.12.2026 / открытые источники и статическое исследование, **не GAME PASS**. [Навигация](README.md) · [Матрица](FEASIBILITY_MATRIX.csv). Пин источников и ограничения в ENGINE_REFERENCE/FINAL_REPORT.

## Четыре разных уровня доказательств
1. **STATIC:** parser shapes, comments/quoted strings/duplicate keys (не JSON map!), brace/reference/scope/loc checks, graph DAG and coverage. Сохранять сырой исходный порядок повторных ключей; диагностировать неизвестные trigger/effect, не считать CWT абсолютной истиной. Исходные файлы vanilla нужны только локально, сохранять metadata/ID/результаты, не копии.
2. **NATIVE SMOKE:** exact EU4 build/DLC, no Ironman; пустой отдельный test playset, load to title, unique marker, logs; одна миссия и один эффект реального действия. Setup не выдаёт награду напрямую. Изолировать процессы/сейвы, не трогать обычную папку. 
3. **PLAYTEST / INTEGRATION:** положительный и отрицательный путь, независимый before/after save parse, named modifier and numerical effect, expiry, click отказ при unmet conditions, reload, tag switching, UI, GEKS.
4. **OBSERVER:** отдельные runs и метрики, trade module сравнивать с V0, не утверждать deterministic/global PASS по одной игре. План [TRADE_AND_ECONOMY](TRADE_AND_ECONOMY.md). 
[EU4-Automated-Modding](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c) — автор указал 89 offline Node checks + 4 tool self-tests, четыре Brittany native contracts и USA slice с 4 claims, 31 checks, 12 reload comparisons. Лицензия pending, не копировать код. Native runner использует собственные Windows isolated -userdir и bounded UI/input; отсутствует general whole-mod campaign/AI/multiplayer/DLC certification. Не запускать чужой EXE или инструменты; брать methodology, оригинальный runner после G2. [CWTools config](https://github.com/cwtools/cwtools-eu4-config/tree/a85622d368bbb7afca938ed70fdd5eda44aec769) MIT и [VSCode](https://github.com/cwtools/cwtools-vscode) — static validation; pinnings учитывать. [clausewitz-mcp](https://github.com/jacklenzotti/clausewitz-mcp/tree/11724f3608f58c63d7882f075645cb5c19050680) MIT, автор описывает parser/index и script_docs dump, но точная поддержка EU4 этой команды не подтверждена — локально help, не предполагать, что EU5/Jomini команды работают. 
Сценарии G2: одну миссию nonready attempt/ready real button/reclaim/reload, direct USA и late formation, один state admission, один law/decision, GEKS EN/RU, один risk prototype после предыдущего. При первом crash/ошибке сохранить логи, stop, решить fallback; отдельные реальные тесты с approvals. README/тесты этой задачи не создают core mod.
### END_DATE
Reference [community defines guide](https://github.com/sandsevenone/eu4-modding-skill/blob/main/docs/Defines.md) описывает `common/defines/` per-key override и NDefines.NGame.END_DATE. Не считать проверенным кодом exact build. `NDefines.NGame.END_DATE = "1850.1.2"` иллюстрация, не утверждённый срок. G2 crossing 1821 and reload; не менять technologies/age/global history. Main core 1444–1821.
### GEKS
[Steam](https://store.steampowered.com/app/236850/) не указывает русский как поддерживаемый язык (официальная страница на русском explicitly no Russian support). [GEKS LITE](https://steamcommunity.com/workshop/filedetails/?id=266053242) и [CBT 9.0](https://steamcommunity.com/sharedfiles/filedetails/?id=1237655077) разные редакции: авторы CBT описывают partial 1.37.5 coverage; точный user edition неизвестен. Не делать новый l_russian header наугад. EN own localization, отдельный адаптер на фактическую GEKS fonts/encoding only if authorized; no replacement of GEKS assets. [recodenc](https://github.com/chomobi/recodenc/tree/d587375e2db8656d5b66f33ef4a49f3f270b2ee4) GPL-3.0, отдельный инструмент-референс, не переносить код/шрифты без прав. Тест цикла: placeholder tokens, escaped quote, BOM/encoding, no raw keys, dates/tooltips, UI sizes и stack used load order.
### Архив
Build output from allowlist only: own production files, checked descriptor paths, normalized relative names, no symlink/path traversal, sorted deterministically, hash manifest and CRC, exclude debug/dev saves/installed vanilla/DLC/fonts belonging to GEKS, no CI. Не создавать ZIP до G2 runnable. Для future release exact mod version/checksum/license/known conflicts/rollback, optional modules отдельно в поставке.

## Технические карточки (8)
### H01 · CWTools и статическая проверка script — CONFIRMED
- **Поддержка:** MIT EU4 .cwt rules + VS Code tool; покрытие не равно runtime; правила могут устареть.
- **Ванильный аналог:** CWTools, EU4-Automated-Modding
- **Пути:** local .cwtools rules, repo validators
- **Проверенные ключи / кандидаты:** scope; aliases; type references; localisation; diagnostics
- **DLC:** Не требуется game для synthetic lint; vanilla install для полного scope context
- **Минимальный пример / граница:** Пин revision rules, запуск отчёта на mod+local vanilla, никаких Actions сейчас.
- **Сложность:** Средняя. **Риск:** False positives/false negatives, unknown silently ignored.
- **Тест:** Набор intentionally invalid snippets (missing loc, duplicate ID, wrong scope, cycle).
- **Рекомендация:** Собственные детерминированные проверки + CWTools, локальная версия. **Fallback:** Простой parser/assertions, явно PARTIAL.
- **Источники:** [CWT](https://github.com/cwtools/cwtools-eu4-config/tree/a85622d368bbb7afca938ed70fdd5eda44aec769) · [CWV](https://github.com/cwtools/cwtools-vscode) · [AUTO](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c)

### H02 · Автоматическая нативная проверка — PROTOTYPE REQUIRED
- **Поддержка:** Автор EU4-Automated-Modding показал изолированные Windows fixtures на 1.37.5.0; лицензия не предоставлена; не все кампании.
- **Ванильный аналог:** American Century 4 claims; Brittany tests
- **Пути:** Local isolated userdir; logs; saves; tools/*
- **Проверенные ключи / кандидаты:** auto_run (native project), log, UI click, save snapshots
- **DLC:** Лицензия EU4, Steam, actual DLC and OS
- **Минимальный пример / граница:** Не запускать чужой код, создать свой минимальный тестовый runner после G2.
- **Сложность:** Высокая. **Риск:** Unowned processes/kill, game startup, GUI layout, hidden failed outcomes.
- **Тест:** Owned instance, timeout, controlled cleanup; before vs after UI/save; no external run.
- **Рекомендация:** Чистая методика, без копирования кода. **Fallback:** Один ручной тест + save/log evidence.
- **Источники:** [AUTO](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)

### H03 · Пакетные тесты / журналы — PROTOTYPE REQUIRED
- **Поддержка:** log effect подтверждён; console run/auto_run/helplog доступны исторически/чужой test, exact help нужен.
- **Ванильный аналог:** Native evidence test
- **Пути:** dev-only test package; logs/error.log; game.log; saves
- **Проверенные ключи / кандидаты:** log = "AD_TEST ..."; run, run_commands/auto_run — verify local help
- **DLC:** Base non-Ironman; no cloud license workaround
- **Минимальный пример / граница:** Test-only trace BEGIN → staged action → ASSERT → END. Тест не выдаёт награду.
- **Сложность:** Средняя. **Риск:** Старые логи, silent success, ошибочная интерпретация stale save.
- **Тест:** Synthetic negative, no-run and stall, typed result, independent read.
- **Рекомендация:** Скопировать методы проверки, не исходники; сохранить только aggregate redacted. **Fallback:** Ручные короткие проверки командой playset.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [AUTO](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) · [CONSOLE](https://github.com/vawser/EU4-Documentation/blob/master/effects.txt)

### H04 · Observer и сравнение кампаний — PROTOTYPE REQUIRED
- **Поддержка:** Hands-off тест на EU4 reported by dev/third-party; exact vanilla console commands verify local. Не запущен.
- **Ванильный аналог:** Russia hands-off and Mare Liberum author test
- **Пути:** Dev playset; save logs
- **Проверенные ключи / кандидаты:** observe/gamespeed/help (verify), save checkpoints
- **DLC:** Base non-Ironman
- **Минимальный пример / граница:** Сравнить V0/core/T1 and T2 only if needed, same version/DLC/GEKS settings.
- **Сложность:** Высокая. **Риск:** AI may diverge; trade route reachability ≠ trade income; no deterministic seed guarantee.
- **Тест:** Временные checkpoints 1500/1600/1700/1821; ≥3 each requested later budget.
- **Рекомендация:** Граф → один быстрый smoke → сравнительные runs только после разрешения. **Fallback:** Первые 50 лет и ручные сценарии, пометить incomplete.
- **Источники:** [MARE](https://github.com/rdavislee/eu4-per-good-trade/tree/b54d922afcfd5634a22b16e01b1a427be06e9af4) · [AUTO](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c) · [ROME](https://store.steampowered.com/app/625050/)

### H05 · Продление даты окончания — PROTOTYPE REQUIRED
- **Поддержка:** END_DATE override кандидат; отдельный source пример community требует local define sanity; тех/ages не продолжаются автоматически.
- **Ванильный аналог:** Vanilla defines
- **Пути:** common/defines.lua; common/defines/ad_end_date.lua; technologies; ages
- **Проверенные ключи / кандидаты:** NDefines.NGame.END_DATE; никаких новых технологий
- **DLC:** Нет
- **Минимальный пример / граница:** NDefines.NGame.END_DATE = "1850.1.2" (не утверждено, локально проверить).
- **Сложность:** Средняя. **Риск:** Всё после 1821 dead-end, age/AI/history/сейвы.
- **Тест:** Сейв 1820→1822, событие late, max tech, observer, reload.
- **Рекомендация:** Optional module только на основании D018; не менять core дату. **Fallback:** Контент условно адаптировать до 1821.
- **Источники:** [DEF](https://github.com/sandsevenone/eu4-modding-skill/blob/main/docs/Defines.md) · [CWT](https://github.com/cwtools/cwtools-eu4-config/tree/a85622d368bbb7afca938ed70fdd5eda44aec769)

### H06 · GEKS RU/EN, кодировка и UI — PROTOTYPE REQUIRED
- **Поддержка:** Русский язык не нативный в Steam. GEKS LITE/CBT разные версии; совместимость только в игре.
- **Ванильный аналог:** GEKS Lite
- **Пути:** localisation; gfx/fonts; interface; launcher playset
- **Проверенные ключи / кандидаты:** BOM l_english (verified in US test), keys *_title/*_desc; token placeholders
- **DLC:** Exact GEKS edition/version unknown
- **Минимальный пример / граница:** Отдельная EN исходная локализация и GEKS overlay с кодировкой локальной редакции.
- **Сложность:** Средняя. **Риск:** Кракозябры, потеря fonts/UI, перепутанные language headers, checksum; лицензионный перевод.
- **Тест:** Тесты RU/EN: миссия, tooltip, закон, event, Cyrillic tokens, 1280/1920, no raw keys.
- **Рекомендация:** Не копировать GEKS; генерировать собственные тексты, лицензии и format G2. **Fallback:** GEKS compatibility remains release gate; EN dev-only.
- **Источники:** [STEAM](https://store.steampowered.com/app/236850/) · [GEKS](https://steamcommunity.com/workshop/filedetails/?id=266053242) · [GEKS_CBT](https://steamcommunity.com/sharedfiles/filedetails/?id=1237655077) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md) · [RECODE](https://github.com/chomobi/recodenc/tree/d587375e2db8656d5b66f33ef4a49f3f270b2ee4)

### H07 · Автосборка ZIP — CONFIRMED
- **Поддержка:** Воспроизводимый архив возможен без game; установка/launcher только runtime. Не создавался.
- **Ванильный аналог:** Mod descriptor + folder
- **Пути:** release inputs/manifest, *.mod, mod folder
- **Проверенные ключи / кандидаты:** supported_version; path; SHA256; ZIP CRC
- **DLC:** Нет, runtime требует игру
- **Минимальный пример / граница:** Allowlist production files, normalized relative paths, sorted names; no local game copy.
- **Сложность:** Низкая. **Риск:** Wrong nested folders, debug cheats, binary/GEKS licenses.
- **Тест:** Archive CRC, manifest SHA, duplicate path/case, unpack/rebuild, launcher load.
- **Рекомендация:** Один ZIP core, optional trade/enddate add-ons отдельными каталогами. **Fallback:** Ручной zip по manifest.
- **Источники:** [AUTO](https://github.com/danpotatoman/EU4-Automated-Modding/tree/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)

### H08 · Анализ сохранений и derived game docs — PROTOTYPE REQUIRED
- **Поддержка:** eu4save MIT archived; PDX Tools AGPL, Clausewitz MCP MIT parsing fixtures; реальные local docs commands в EU4 проверить.
- **Ванильный аналог:** Independent save evidence
- **Пути:** non-ironman savefiles; docs; logs; reference index
- **Проверенные ключи / кандидаты:** Script docs/helplog via local help, no Ironman tokens
- **DLC:** Лицензированная game for local data
- **Минимальный пример / граница:** Проверить actual commands/available dumps; локально read only, no EXE/DLL.
- **Сложность:** Средняя. **Риск:** Token restrictions, unsupported version, private saves; no inferred data.
- **Тест:** Read same save twice, absent/zero semantics, duplicate entries, real scopes.
- **Рекомендация:** Plain local save parser first, validators optional. **Fallback:** Сравнение game screenshots/logs + paused native save.
- **Источники:** [RAK](https://github.com/rakaly/eu4save/tree/683672a6929d11aebddad2332f2a1f5a180f13ee) · [PDX](https://github.com/pdx-tools/pdx-tools) · [CMC](https://github.com/jacklenzotti/clausewitz-mcp/tree/11724f3608f58c63d7882f075645cb5c19050680) · [US](https://github.com/danpotatoman/EU4-Automated-Modding/blob/336321f6a9a14e5c2144d6cbbb322a31f9c8ff7c/docs/modding/american-colonial-missions.md)
