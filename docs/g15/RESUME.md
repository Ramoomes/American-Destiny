# G15 Complete Test Candidate · восстановление работы

Рабочая ветка feature/g15-native-ui-final-integration. База G14 [142bbe46](https://github.com/Ramoomes/American-Destiny/commit/142bbe468fa0b6eee1891bc229d46ec6dfadaff5). Цель — встроенные панели, завершение механик, автономные проверки и установка в отдельный профиль EU4 1.37.5. Работать от текущего HEAD этой ветки. Последняя запись ниже соответствует коммиту, содержащему её. Точный SHA текущей точки даёт git log -1 -- docs/g15/RESUME.md. Ссылки в записях указывают на подтверждённого предшественника. Старые «дальше» заменяются следующей записью.

## Исходный план

CP0 подготовка. CP1 компоненты. CP2 навигация и Конгресс. CP3 деньги и хартии. CP4 территории. CP5 общество и дипломатия. CP6 провинции и достижения. CP7 механики. CP8 закрытые превью. CP9 сборщик и помощник. CP10 автономная приёмка. До появления записи этап NOT_STARTED. Реализация и автономные испытания отражаются отдельно ниже. Для всех этапов EU4 и игровая визуальная приёмка ENGINE_VERIFICATION_REQUIRED. Не запрашивать промежуточных прогонов.

Исходные зависимости — Python 3.11+, базовые архивы g13/dist, существующие сценарии g14, установленная игра для частного профиля. Использованы встроенные GitHub, терминал, Python. Ни CI, ни внешних платных ресурсов. Исходники и обезличенные реестры в Git. Каталог LosPolos, оригиналы и превью не помещать в Git. Приватные материалы передавать только владельцу. См. [инструкцию](../EU4_ASSET_LIBRARY.md). Полный контракт и исходный реестр действий в [G14](../g14/REPORT.md).

## CP0 · COMPLETED

Проверена G14 и перенесены справочники и средства поиска из main 9429ad7. LosPolos BLOCKED, доступного соединения нет. Визуальные файлы ещё не созданы.

STATIC PASS · четыре SHA G13 и 8 тестов python -B -m unittest discover -s tools/eu4-assets/tests.

Изменены docs/EU4_ASSET_BUTTON_DEMO.md, docs/EU4_ASSET_LIBRARY.md, docs/EU4_ASSET_LIBRARY_REPORT.md, tools/eu4-assets/CONTACTS.md, tools/eu4-assets/README.md, tools/eu4-assets/asset_find.py, tools/eu4-assets/contact_sheets.py, tools/eu4-assets/selection.json, tools/eu4-assets/tests/test_assets.py, tools/eu4-assets/visual-receipt.json. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [142bbe46](https://github.com/Ramoomes/American-Destiny/commit/142bbe468fa0b6eee1891bc229d46ec6dfadaff5). Дальше — проверить имена и размеры через selection.json и задать геометрию G15.


## CP1 · PARTIAL

Геометрия и реестр 30 ссылок и 13 авторских ресурсов. Лист 00-components сгенерирован локально. Подключение Drive включено владельцем, пока нет доступных файловых операций.

STATIC PASS · python -B g15/style.py и python -B g15/proof.py ../private. Размеры 13 DDS совпадают. ENGINE и VISUAL NOT TESTED.

Изменены docs/g15/ASSET_PROVENANCE.csv, docs/g15/DESIGN_SYSTEM.md, g15/proof.py, g15/style.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [649f23ce](https://github.com/Ramoomes/American-Destiny/commit/649f23ceea888c5ecda56dbb04e753ab05e5dfbf). Дальше — собрать окно и подключить единые действия.


## CP2 · ENGINE_VERIFICATION_REQUIRED

Собраны панель Конгресса и пять политических страниц. Навигация меняет только ad_15_view, проверка страницы повторяется при клике. Временные переходы незаполненных вкладок ведут к повестке.

STATIC PASS · python -B g15/deck.py. Парсер принял 153 правила, 38 кнопок, локализация RU/EN.

Изменены g15/deck.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [96d1e40e](https://github.com/Ramoomes/American-Destiny/commit/96d1e40e7b5c6a9efaf41a923941ae53d7a28c1b). Дальше — добавить экономические страницы и проверить цены по G14.


## CP3 · PARTIAL

Добавлены хартии четырёх компаний при трёх местах, подрядчики, финансы США и семь получателей. Заём пока ограничен одной заявкой G14.

STATIC PASS · python -B g15/deck.py. 22 страницы, 157 кнопок. Цены и ключи берутся из TRANSACTIONS.csv, условия проверяет общий обработчик.

Изменены g15/deck.py, g15/money15.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [517208fd](https://github.com/Ramoomes/American-Destiny/commit/517208fd52dfd0100cfd81ca75704537d59c4df9). Дальше — связать опоры штатов и отдельные квитанции регионов.


## CP4 · ENGINE_VERIFICATION_REQUIRED

Подключены 50 дел штатов, округ, 12 коридоров, фронтир и Реконструкция. Точные составы групп ремонта вычисляются из условий G14, в том числе для пяти округов.

STATIC PASS · python -B g15/deck.py. 68 страниц с югом, 39 в варианте civic war. Условия всех 33 округов найдены в исходных обработчиках.

Изменены g15/deck.py, g15/lands15.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [2517c9e4](https://github.com/Ramoomes/American-Destiny/commit/2517c9e4085c89815c15075a9b7830a61df60533). Дальше — собрать культурные, дипломатические и общественные разделы.


## CP5 · ENGINE_VERIFICATION_REQUIRED

Подключены 16 групп и их центры, школы, совесть, оборона, внешние договоры и разведка. Правовая помощь отделена от переезда.

STATIC PASS · python -B g15/deck.py. 105 страниц, 692 кнопки с навигацией, RU и EN. Щиты государств требуют сверки оригиналов.

Изменены g15/civil15.py, g15/deck.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [43612e6a](https://github.com/Ramoomes/American-Destiny/commit/43612e6a0aef459f3f8240b6ccff9686963ec08f). Дальше — добавить контекст округов и награды.


## CP6 · ENGINE_VERIFICATION_REQUIRED

Шесть наград и два разнесённых действия province_window в 33 округах. Школа стоит 35, восстановление всей подходящей группы 50.

STATIC PASS · g14.check14.exercise на синтетических хостах EN Combined после Panel.write. 577 событий, 112 действий G14, 2926 привязок, 51 PASS и 52 UNSUPPORTED. Воспроизведение будет включено в CP10.

Изменены g15/deck.py, g15/district15.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [947fb0ac](https://github.com/Ramoomes/American-Destiny/commit/947fb0acfc236ea18206e4551c5cfdfea329b58f). Дальше — расширить портфель и изолировать повторное заключение от старых таймеров.


## CP7 · ENGINE_VERIFICATION_REQUIRED

Две резервируемые позиции по 200, раздельные сроки, повторные договоры после 2010 дней, советы союзников, 6 разведопераций, ещё 7 волн и ротация делегаций. На страну одна экспортная заявка за кампанию.

STATIC PASS · 601 событие, 125 действий повестки и 3045 привязок. SIMULATION PASS · python -B g15/finance_test.py <каталог мода>. 12 сценариев и совместный портфель, включая двойные ответы и третью заявку.

Изменены g15/civil15.py, g15/deck.py, g15/extensions.py, g15/finance_test.py, g15/money15.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [3921281e](https://github.com/Ramoomes/American-Destiny/commit/3921281e307298cefc4ba46e089b3cf9979d3f67). Дальше — выпустить макеты из геометрии панели и проверить ширину строк.


## CP8 · PARTIAL

Собраны 222 частных PNG и SVG, включая лист G15_Overview.png. Манифест хранит имена и SHA. G15_UI_Previews.zip передаётся владельцу в чате. Закрытый Drive не подтверждён.

STATIC PASS · python -B g15/layout_test.py и python -B g15/gallery.py ../private. 5 из 6 сочетаний вмещают панель от начала координат. На 720p при 150% нужен событийный режим. VISUAL NOT TESTED.

Изменены docs/g15/DESIGN_SYSTEM.md, docs/g15/UI_PREVIEW_MANIFEST.csv, g15/gallery.py, g15/lands15.py, g15/layout_test.py, g15/money15.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [f5093ed4](https://github.com/Ramoomes/American-Destiny/commit/f5093ed42994005fc15aac3d85255d5a0d904cb2). Дальше — включить конфигурации и откат в одном помощнике.


## CP9a · IN_PROGRESS

Единый сборщик G15 проверяет закреплённый manifest, версии, слои, коллизии и итоговые хеши. T1 включается отдельно, Safe отвергает надстройки.

STATIC PASS · python -B g15/stage15.py --help. Обе Safe по 327 событий, обе Full по 601 на синтетическом стенде, EN и GEKS round trip. Установку ещё не проверяли.

Изменены g15/stage15.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [5677d856](https://github.com/Ramoomes/American-Destiny/commit/5677d856fa9456f35c69bf447d0c5fa30e30843b). Дальше — добавить Test.cmd и проверяемый откат через отдельную пару G15.


## CP9 · ENGINE_VERIFICATION_REQUIRED

Готовы Test.cmd, диагностика, резервирование и откат пары G15. Автономный комплект сверяет реестр штатов с включёнными G13 вместо старых ZIP 2.3.

STATIC PASS · python -B g15/bundle15.py ../G15_Test_Helper.zip. Проверены CRC, полное извлечение и сборка с 601 событием из отдельного каталога. SIMULATION PASS · две установки Safe, возврат первой по хешам. CMD на Windows не запускался.

Изменены g15/README.md, g15/Test.cmd, g15/bundle15.py, g15/helper15.py, g15/lands15.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [35476693](https://github.com/Ramoomes/American-Destiny/commit/35476693cd13793daa68e6314178050bb0b5ac84). Дальше — прогнать полную матрицу, оформить отчёт и трекер.


## CP10a · IN_PROGRESS

Зафиксирован первый полный прогон и исправлен порядок проверки союзного совета. Появился подтверждённый закрытый доступ к библиотеке владельца. Начата сверка исходников.

STATIC PASS и SIMULATION PASS · python -B g15/check15.py, 12 конфигураций. В каждой 78 миссий, 5 колонок, 87 зависимостей. Подробности в tests.json.

Изменены docs/g15/tests.json, g15/check15.py, g15/extensions.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [f3f8b07f](https://github.com/Ramoomes/American-Destiny/commit/f3f8b07fe6b0425f0b5940194af59104b9338921). Дальше — проверить настоящие GUI/GFX и повторить проверки после адаптации.


## CP10b · ENGINE_VERIFICATION_REQUIRED

Исходные GUI EU4 подтвердили вложенный province_window и отступ правительства 140. Исправлены адаптер, геометрия, кнопки, щиты и шкалы. Вместо рамок G11 задействованы штатные GFX по имени.

STATIC PASS · 36 SHA оригиналов и 25 записей привязок. python -B g15/refs15.py <частный каталог> --flat и python -B g15/host_test.py <частный каталог> --flat. Обратимая вставка на настоящих GUI для EN и RU. 720p при 125 и 150 процентах переведено на события.

Изменены docs/g15/ASSET_PROVENANCE.csv, g15/adapter.py, g15/bundle15.py, g15/check15.py, g15/deck.py, g15/district15.py, g15/host_test.py, g15/layout_test.py, g15/native.json, g15/refs15.py, g15/style.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [0efd4727](https://github.com/Ramoomes/American-Destiny/commit/0efd4727de1d9443eb43708d0e4a71a0c007fd2e). Дальше — пересобрать закрытый альбом на исходных PNG, выполнить полный регресс и обновить реестры.


## CP10c · ENGINE_VERIFICATION_REQUIRED

Нативные макеты и SVG сохранены в закрытой папке владельца. Подтверждены SHA-256 и отсутствие общего доступа. См. DESIGN_SYSTEM.md. Повторно проверены сборки после адаптации.

STATIC PASS и SIMULATION PASS · python -B g15/check15.py, g15/layout_test.py, g15/host_test.py. 12 прогонов, Full содержит 3246 правил, 782 кнопки с навигацией. 222 статических PNG. VISUAL NOT TESTED.

Изменены docs/g15/DESIGN_SYSTEM.md, docs/g15/UI_PREVIEW_MANIFEST.csv, docs/g15/tests.json, g15/check15.py, g15/deck.py, g15/gallery.py, g15/lands15.py, g15/proof.py. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [d81341ed](https://github.com/Ramoomes/American-Destiny/commit/d81341ed103231d7a38e950306ad7d07715a5aba). Дальше — сохранить матрицы и трекер, проверить финальный архив с нуля.


## CP10d · COMPLETED

Обновлены трекер и матрицы интерфейса и компонентов. Для каждой кнопки записаны оба языка, условия, цена или предложение и путь к событию.

STATIC PASS · python -B g15/matrix15.py. 716 кнопок государственной панели и 66 провинциальных во всех состояниях. Сверка XML с публичными CSV подтвердила 29 задач, 67 записей журнала и 35 формул без личных метаданных или внешних ссылок.

Изменены docs/g15/COMPONENT_MATRIX.csv, docs/g15/UI_IMPLEMENTATION_MATRIX.csv, g15/matrix15.py, progress/American_Destiny_Progress.xlsx, progress/CHANGE_LOG.csv, progress/PROGRESS.csv. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [43be2083](https://github.com/Ramoomes/American-Destiny/commit/43be20831f35d59c669f5df2b1b544ab0aaa0a43). Дальше — зафиксировать сценарии приёмки и 35 вариантов идей, повторно проверить переносимую сборку.


## Сводка после получения оригиналов

CP0, CP8 (статические материалы), CP9 (переносимый комплект) и CP10 (автономная проверка) подготовлены. CP1–CP7 интегрированы экспериментально, игровая и визуальная проверка ENGINE_VERIFICATION_REQUIRED. CP1 и CP8 получили актуальные штатные ресурсы в CP10b–c. Прежние пометки BLOCKED о соединении и описания старого размера макета больше не применяются. Отдельные ограничения механик в FEATURE_COMPLETENESS.csv и KNOWN_ISSUES.md. Выбор идей и баланса OWNER_APPROVAL_REQUIRED. Игровые испытания NOT_STARTED. При продолжении восстановить ветку целиком, не смешивать с архивами предыдущих поколений. Все исходные скрипты, четыре пакета и данные доступны из Git. Для готового помощника выполнить python -B g15/bundle15.py ../G15_Test_Helper.zip. Для регрессии python -B g15/check15.py. Приватный путь к актуальным изображениям указан по имени подпапки в DESIGN_SYSTEM.md. Права доступа не менялись.

## CP10 · COMPLETED

Автономная приёмка и отчёт G15 сохранены. Игровая проверка, визуальное утверждение и баланс остаются открытыми. Исходные 27 сценариев сохранены и добавлены 19.

STATIC PASS и SIMULATION PASS · 12 конфигураций, отдельная установка Full EN и RU из распакованного помощника с подлинными файлами интерфейса и синтетическим окружением. Проверены резерв, откат и SHA. Итоги и неподдержанные проверки в REPORT.md, tests.json и KNOWN_ISSUES.md.

Изменены README.md, START_HERE.md, docs/INDEX.md, docs/STATUS.md, docs/WORK-CHECKPOINT.md, docs/g15/ENGINE_ACCEPTANCE_MATRIX.csv, docs/g15/FEATURE_COMPLETENESS.csv, docs/g15/KNOWN_ISSUES.md, docs/g15/LOCAL_ACCEPTANCE.md, docs/g15/NATIONAL_IDEAS.csv, docs/g15/REPORT.md, progress/README.md. Также обновлён этот журнал.

Предыдущий подтверждённый SHA [bca3d3ed](https://github.com/Ramoomes/American-Destiny/commit/bca3d3edd215b95146cbac905d04b94a569e6fd9). Дальше — при продолжении использовать эту ветку и сверить G15_Native_Overview.png в закрытой библиотеке с пожеланиями владельца. Не объявлять релиз до комплексной приёмки.

