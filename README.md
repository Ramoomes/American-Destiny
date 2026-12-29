# G15 · 29.12.2026 · кандидат на проверке

Ветка feature/g15-native-ui-final-integration от G14 142bbe46. [Отчёт](docs/g15/REPORT.md) · [продолжение](docs/g15/RESUME.md) · [установка и откат](g15/README.md) · [приёмка](docs/g15/ENGINE_ACCEPTANCE_MATRIX.csv).

12 автономных конфигураций. 109 страниц Full и два вида кнопок округа. Оригинальные GUI проверены на обратимую вставку, визуальные материалы в закрытой библиотеке. Движок, визуальная приёмка и фактический GEKS не проверены. Дальше — согласовать макеты и пройти 46 сценариев на чистых партиях. В трекере 29 пакетов и 67 записей журнала. Ядро 3 из 20. Ниже история предыдущих этапов.

**[American Destiny G14 · функциональный кандидат](docs/g14/REPORT.md)** · [Сборка профиля](g14/README.md) · [Карта интерфейса](docs/g14/UI_WINDOW_MAP.md). Игровая приёмка открыта.

**[G13 · Integrated Preview 1](docs/g13/REPORT.md)** · [четыре базовых ZIP](g13/dist/) · [единый локальный Test Helper](g13/README.md) · [приёмка](docs/g13/LOCAL_ACCEPTANCE.md). Ветка G13, на проверке; исторические dev1 и 2.3 сохранены.

**[G12 · Сецессия, региональная Реконструкция и исторические институты](docs/g12/REPORT.md)** · [35 идей](docs/g12/ideas.xlsx) · [Статус тестов](docs/g12/TESTS.md) · [Лаборатория](g12/README.md). Рабочая ветка, без изменений основной сборки.

**[G11 · Конгресс, баланс и Реконструкция](docs/g11/REPORT.md)** · [Превью](g11/preview.svg) · [Уровни силы](g11/balance.csv) · [Проверки](docs/g11/TESTS.md). Изолированный стенд, без интеграции в dist.

**[G10 · экспериментальная ветка государственного управления](docs/g10/REPORT.md)** · [Интерфейс](g10/preview.svg) · [Проверки](docs/g10/TESTS.md). В dist остаётся v2.4 dev1.

# American Destiny

Национальное расширение США для Europa Universalis IV 1.37.5. Рабочая ветка **v2.4 Government Overhaul dev1** (промежуточная сборка, игровая приёмка открыта).

[Быстрый вход](START_HERE.md) · [Контрольная точка](docs/WORK-CHECKPOINT.md) · [Итоговый отчёт](docs/v24/REPORT.md) · [Handoff v2.4](docs/v24/DOT.md) · [Сборки](dist/) · [Установка](v24/README.md) · [Автономные проверки](tests/autonomous/README.md).

## Навигация
- [AGENTS.md](AGENTS.md) — обязательные инструкции для ИИ.
- [docs/STATUS.md](docs/STATUS.md) — состояние, ближайшие задачи.
- [docs/INDEX.md](docs/INDEX.md) — маршрутизация по модулям.
- [docs/CHARTER.md](docs/CHARTER.md) — требования и границы.
- [docs/GATES.md](docs/GATES.md) — контрольные точки.
- [docs/DECISIONS.md](docs/DECISIONS.md) — решения и открытые вопросы.
- [research/SOURCES.md](research/SOURCES.md) — источники и кандидаты на изучение.

Начните с AGENTS и STATUS, затем выберите нужный модуль по INDEX. Репозиторий — документация, исходники и история; пользовательская установка через единый ZIP. Идеи, кроме явно зафиксированных требований, являются гипотезами.

## Генеральный план
[ROADMAP.md](docs/ROADMAP.md) — технический план v1.0 (G1–G7), ограничения D018 и порядок разработки. Текущий порядок для этой ветки уточнён в D019–D020.

## Прогресс для владельца
[Панель и правила ведения](progress/README.md) · [Таблица пакетов (Excel-совместимый CSV)](progress/PROGRESS.csv) · [Журнал изменений](progress/CHANGE_LOG.csv). [Книга Excel](progress/American_Destiny_Progress.xlsx).

## Автономное тестирование DOT v1.0
[Запуск, доказательства и ограничения](tests/autonomous/README.md) · [Проверка четырёх реальных архивов 2.2](tests/autonomous/evidence/v22/REPORT.md). Инфраструктура не является игровым релизом.
