# G15.2 · 01.01.2027 · точечные исправления после игровой диагностики

[Отчёт G15.2](docs/g15/runtime-repairs/REPORT.md) · [квитанция](docs/g15/runtime-repairs/receipt.json) · [матрица](docs/g15/ENGINE_ACCEPTANCE_MATRIX.csv). Три причины, подтверждённые в предыдущих логах EU4, исправлены в сборочной стадии. Новая ветка требует повторной игровой приёмки. Исторические ZIP сохранены.

# G15 · 29.12.2026 · кандидат на проверке

Ветка feature/g15-native-ui-final-integration от G14 142bbe46. [Отчёт](docs/g15/REPORT.md) · [продолжение](docs/g15/RESUME.md) · [установка и откат](g15/README.md) · [приёмка](docs/g15/ENGINE_ACCEPTANCE_MATRIX.csv).

12 автономных конфигураций. 109 страниц Full и два вида кнопок округа. Оригинальные GUI проверены на обратимую вставку, визуальные материалы в закрытой библиотеке. Движок, визуальная приёмка и фактический GEKS не проверены. Дальше — согласовать макеты и пройти 46 сценариев на чистых партиях. В трекере 29 пакетов и 67 записей журнала. Ядро 3 из 20. Ниже история предыдущих этапов.

# G14 · 29.12.2026 · Functional Complete Candidate · в работе

[Результат](docs/g14/REPORT.md) · [Сборка](g14/README.md) · [Визуальная передача](docs/g14/DESIGN_HANDOFF.md) · [Интеграция](docs/g14/INTEGRATION_HANDOFF.md). Контрольный G13 сохранён. Приёмка EU4 и GEKS следует после G15.

# G13 · 29.12.2026 · Integrated Preview 1 на проверке

[Отчёт](docs/g13/REPORT.md) · [Сборки](g13/dist/) · [Helper](g13/README.md) · [Тесты](docs/g13/TESTS.md) · [Игровая матрица](docs/g13/LOCAL_ACCEPTANCE.md) · [Astra handoff](docs/g13/ASTRA_HANDOFF.md). Сначала читать G13. Safe сохраняет базовый событийный путь; war/law/estate/ideas — локальные opt-in. Не RC1.

# G12 · 28.12.2026 · на проверке

[Отчёт](docs/g12/REPORT.md) · [Конструктор](docs/g12/ideas.xlsx) · [Испытания](docs/g12/TESTS.md) · [Запуск](g12/README.md). Сначала читать G12. Выбор идей отложен. Графика G10/G11 сохранена.

# G11 · 28.12.2026 · на проверке

[Текущий отчёт](docs/g11/REPORT.md) · [Тесты и контракты](docs/g11/TESTS.md) · [Стенд](g11/README.md) · [Контрольная точка](docs/WORK-CHECKPOINT.md). Сначала читать G11. G10 ниже — предшественник.

# G10 · 28.12.2026

[Контрольная точка](docs/WORK-CHECKPOINT.md) · [Результат A–E](docs/g10/REPORT.md) · [Адаптер](g10/README.md) · [Тесты](docs/g10/TESTS.md). Для этой ветки сначала читать G10, затем исходные контракты G09.

# American Destiny · v2.4 dev1 · feature/v24-government-overhaul

1. [AGENTS](AGENTS.md), [статус](docs/STATUS.md), [контрольная точка](docs/WORK-CHECKPOINT.md), [трекер](progress/README.md).
2. [Результат G09](docs/v24/REPORT.md), [D022](docs/v24/ARCHITECTURE.md), [контракты и продолжение DOT](docs/v24/DOT.md).
3. [Сборка](v24/build.py), [проверенные игровые ZIP](dist/), [инструкция](v24/README.md), [суммы](v24/SHA256SUMS), [тесты](v24/evidence/REPORT.md).
4. Предыдущее условие отдельного задания на v2.4 выполнено. Основа 04ca86ea, G08 только исследование. Не брать main за игровую базу. Не включать H11 в поставку до реальной проверки.

## Архив v2.3

# American Destiny — v2.3
- [AGENTS.md](AGENTS.md), [STATUS](docs/STATUS.md), [WORK-CHECKPOINT](docs/WORK-CHECKPOINT.md), [трекер](progress/README.md).
- Рабочая основа v2.3: отдельная ветка feature/v23-historical-immersion от 4d117e63; v2.2 и её ZIP сохранены без изменений.
- [Сборщик и установка](v23/README.md), [версионированный автономный runner](tests/autonomous/README.md).
- [G08 — зафиксированное исследование](https://github.com/Ramoomes/American-Destiny/tree/b11abe761fef9f1a71b40f9b616e6470e23480d3/research/G08-government-v24), не код v2.4.
- [Отчёт RC1](docs/v23/REPORT.md) · [Handoff v2.4](v23/handoff/README.md) · [Манифест](v23/manifest.json). Только v2.3. GEKS/EU4 runtime требует отдельной игровой приёмки; никакого перехода к v2.4 без нового задания.
