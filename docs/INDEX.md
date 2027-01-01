# G15.2 · 01.01.2027 · на проверке

[Отчёт](g15/runtime-repairs/REPORT.md) · [сборочные проверки](g15/runtime-repairs/receipt.json) · [автономная регрессия](g15/runtime-repairs/regression-g15.json). Повторная игровая приёмка в EU4 требуется.

# G15 · 29.12.2026 · кандидат на проверке

Ветка feature/g15-native-ui-final-integration от G14 142bbe46. [Отчёт](g15/REPORT.md) · [продолжение](g15/RESUME.md) · [установка и откат](../g15/README.md) · [приёмка](g15/ENGINE_ACCEPTANCE_MATRIX.csv).

12 автономных конфигураций. 109 страниц Full и два вида кнопок округа. Оригинальные GUI проверены на обратимую вставку, визуальные материалы в закрытой библиотеке. Движок, визуальная приёмка и фактический GEKS не проверены. Дальше — согласовать макеты и пройти 46 сценариев на чистых партиях. В трекере 29 пакетов и 67 записей журнала. Ядро 3 из 20. Ниже история предыдущих этапов.

# G14 · 29.12.2026 · Functional Complete Candidate · в работе

[Отчёт](g14/REPORT.md) · [Архитектура](g14/FUNCTIONAL_ARCHITECTURE.md) · [Контракт GUI](g14/UI_FUNCTIONAL_CONTRACT.md) · [Проверки](g14/tests.json) · [G15](g14/INTEGRATION_HANDOFF.md).

# G13 · [Отчёт](g13/REPORT.md) · [Матрица](g13/COMPONENT_MATRIX.csv) · [Тесты](g13/TESTS.md) · [Установка](../g13/README.md) · [Приёмка](g13/LOCAL_ACCEPTANCE.md) · [Astra](g13/ASTRA_HANDOFF.md)

# G12 · [Отчёт](g12/REPORT.md) · [События](g12/events.csv) · [Исторические идеи](g12/ideas.xlsx) · [Реформы](g12/reforms.csv) · [Привилегии](g12/estates.csv) · [Реестр](g12/sources.csv) · [Сравнение](g12/campaign.csv) · [Тесты](g12/TESTS.md)

# G11 · [Отчёт](g11/REPORT.md) · [Источники и реформы](g11/reforms.csv) · [Тесты](g11/TESTS.md) · [Код](../g11/) · [Баланс](../g11/balance.csv)

# G10 · [Отчёт](g10/REPORT.md) · [Проверки](g10/TESTS.md) · [Исходники](../g10/) · [Числа](../g10/balance.csv)

# v2.4 · [G09](v24/REPORT.md) · [D022](v24/ARCHITECTURE.md) · [DOT](v24/DOT.md) · [Проверки](WORK-CHECKPOINT.md)

# feature/v23-historical-immersion

## v2.3
[Быстрый вход](../START_HERE.md) · [Контрольная точка](WORK-CHECKPOINT.md) · [Сборка и установка](../v23/README.md) · [Исторический G08 (pinned)](https://github.com/Ramoomes/American-Destiny/tree/b11abe761fef9f1a71b40f9b616e6470e23480d3/research/G08-government-v24).

# feature/v22-integrated

## 2.2

[Тест на ПК](../v22/helper/START.md) · [Сборка](../v22/README.md) · [Реестр](../v22/visual.csv) · [Связи систем](../v22/links.py)
 
## 2.1

[Сборка и ограничения](../v21/README.md) · [Конгресс](../v21/congress.py) · [Раскол](../v21/lab.py) · [Общины](../v21/communities.tsv) · [Маршруты](../v21/corridors.tsv) · [Компании](../v21/enterprise.py) · [Договоры](../v21/west.py) · [Бюджет](../v21/bounds.csv) · [Графика](../v21/visual.csv)

## База 2.0

Начните с [контрольной точки](WORK-CHECKPOINT.md) и [описания сборки](../v2/README.md). Ниже сохранена прежняя проектная карта.

| Блок | Реализация |
| --- | --- |
| G2/G3 | [Компоновка](../v2/tree.py), [установка и изоляция](../v2/install.py), [проверка переходов](../v2/routes.py) |
| G4 | [Миссии и локализация](../v2/mandates.txt), [подсказки](../v2/guidance.py), [преемственность](../v2/continuity.py), [федерация](../v2/domestic.py), [слушания](../v2/hearings.txt) |
| G4-D | [Связи](../v2/visual.csv), [DDS](../v2/art.py) |
| G5-E | [Договоры](../v2/foreign.py), [кредит](../v2/credit.py) |
| G6/G7 | [Бюджет](../v2/budget.csv), [проверки](../v2/check.py), [сборщик](../v2/build.py), [пакеты](../dist/) |

# Карта контекста
| ID | Модуль | Документ |
|---|---|---|
| M01 | Миссии, история, колониальная преемственность | [missions](../design/M01-missions.md) |
| M02 | Баланс модификаторов | [balance](../design/M02-balance.md) |
| M03 | Правление, реформы, идеологии | [government](../design/M03-government.md) |
| M04 | Торговля, компании, экономика | [trade](../design/M04-trade.md) |
| M05 | Внешняя политика, субъекты, базы | [diplomacy](../design/M05-diplomacy.md) |
| M06 | Кредиты, финансовое влияние | [credit](../design/M06-credit.md) |
| M07 | Шпионаж | [espionage](../design/M07-espionage.md) |
| M08 | Альтернативная история | [alternate](../design/M08-alternate.md) |
| M09 | Локализация, иконки, достижения | [presentation](../design/M09-presentation.md) |
| M10 | Melting Pot, миграция и интеграция | [melting pot](../design/M10-melting-pot.md) |
| M11 | Дополнительные здания (низкий приоритет) | [buildings](../design/M11-buildings.md) |
| T01 | Архитектура и упаковка | [architecture](../technical/ARCHITECTURE.md) |
| T02 | Автоматизация, наблюдатель, тесты | [testing](../tests/TEST_PLAN.md) |
| R01 | Исследования и внешние моды | [sources](../research/SOURCES.md) |
| R02 | Независимый AI-перевод EU4 | [localization](../research/R02-localization.md) |
Сначала читать AGENTS и STATUS. Каждый документ автономен в границах своего модуля; для общих ограничений обращаться к CHARTER. Ссылки на зависимые модули приводятся внутри файлов. Статус всех модулей: DESIGN / RESEARCH PENDING.

[Аудит полноты G0 — A01–A16](G0-AUDIT.md): предложения на рассмотрении, не утвержденные требования.

[Варианты реализации исторических механик G0](G0-IMPLEMENTATION-OPTIONS.md) — уточнения владельца и технические предложения по A02–A13, не утвержденная реализация.

[ROADMAP — генеральный технический план v1.0](ROADMAP.md): финальные ограничения D018, этапы G1–G7, fallback и порядок доступа к ПК. При конфликте с ранними предложениями применить D018.

[Прогресс владельца](../progress/README.md) — крупные пакеты, галочки по приемке, журнал заданий; обязательное обновление при каждом рабочем промпте.

[G2-Static — локальная передача](G2-STATIC-HANDOFF.md) · [прототип](../prototype/g2-static/README.md) · [манифест](../data/g2-missions.json) · [проверки](../tests/g2-static/GENERATOR_RECEIPT.md). Рабочая ветка dev/g2-static; исследования сохранены в отдельных ветках.

**[Актуальный объединённый контекст G1/G2](G1-G2-INTEGRATION.md)** — сначала прочитать этот документ: G1-A/A.2, G1-B v0.11, локальный инвентарь, практический план и блокеры. Код: [dev/g2-static](https://github.com/Ramoomes/American-Destiny/tree/dev/g2-static). Не перезаписывать свежие результаты main.

[Offline development v0.2](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V02.md) — актуальное развитие без запуска игры: проектный граф, реестр штатов, контракты и инструменты.

[Offline development v0.3](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V03.md) — конкретные миссии, опорные ID штатов, экспериментальные законы и корпоративные хартии.

[Offline v0.4](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V04.md) — экспериментальные миграция, фронтир, кризис Союза, каталог адаптеров миссий.

[Offline v0.5](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V05.md) — компилятор, дипломатический прототип, отзыв хартий и модель кредита.

[Offline v0.6](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V06.md) — расширенный тестовый вариант на 13 миссий, два архива, проверка структуры.

[Offline v0.7](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V07.md) — 27/48 миссий-кандидатов (20 USA, 7 колонии); 21 не выгружена, G2.1/G2.6 неизменны. Нет игрового PASS. 🟢 Можно продолжать.

[Offline v0.8](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V08.md) — 35 базовых миссий-кандидатов, 41 с политическим модулем, 7 остаются. Границы штатов не утверждены; G2.1/G2.6 неизменны; без игрового PASS. 🟢 Можно продолжать.

[Offline v0.9](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V09.md) — 48/48 миссий-кандидатов (41 USA, 7 колонии), 50 тестовых территориальных регистраций и согласованная помощь. Полный пакет зависит от лабораторий; границы не утверждены; без игрового PASS. 🟢 Можно продолжать.

[Offline v1.0](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V10.md) — G2.9 единая лаборатория в GitHub, 48 миссий-кандидатов и 20 новых проектов (68 всего). Статические проверки ссылок пройдены; исправлены скобки дипломатического события. Локальный ZIP не создан, игрового PASS нет. 🟢 Можно продолжать.

[Offline v1.1](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V11.md) — проектная пятиколоночная схема 68 миссий; 55 кандидатов с кодом и 7 новыми модификаторами. G2.9 неизменён; игровой интерфейс и награды не проверены. 🟢 Можно продолжать.

[Offline v1.2](https://github.com/Ramoomes/American-Destiny/blob/dev/g2-static/docs/OFFLINE-DEVELOPMENT-V12.md) — 63/68 миссий-кандидатов, 5 платных решений, 4 новых модификатора. Территориальные условия по областям; исторические границы и сделки не реализованы. G2.9 неизменён; без игрового PASS. 🟢 Можно продолжать.

- T02 · [Autonomous Testing Infrastructure v1.0](../tests/autonomous/README.md): статический анализ, графика/локализация, пакеты, Foch, отчёты и регрессии.
