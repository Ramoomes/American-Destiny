# G11 · 28.12.2026 · на проверке

[Новая лаборатория](g11/REPORT.md) от G10. Рекомендован Civic Strong. [Автономные проверки](g11/TESTS.md) пройдены в описанных пределах. Открыты инвентаризация 1.37.5, UI/GEKS, баланс, ADS, сейвы. В dist остался dev1. G09 в работе, G10 на проверке. Ядро 3/16.

# G10 на проверке · 28.12.2026

Ветка feature/g10-advanced-government. [Изолированные кандидаты A–E](g10/REPORT.md) от dev1, [испытания](g10/TESTS.md), [результаты](../g10/receipt.json). Открыты UI в EU4/GEKS, баланс и территориальная война. G09 в работе. В dist изменений нет.

# v2.4 dev1 · 27.12.2026 · G09 в работе

[Контрольная точка и команды](WORK-CHECKPOINT.md) · [Отчёт](v24/REPORT.md) · [Задачи DOT](v24/DOT.md) · [Проверка хранения](v24/STORAGE.md). Ветка feature/v24-government-overhaul. Проверены четыре ZIP, исходники и кворум. 244 STATIC PASS, 102 SIMULATION PASS, 0 FAIL, 60 UNSUPPORTED, 22 BLOCKED, 5 NOT TESTED. Следующий шаг — проверка потери поставщика и пояснения по хартиям. Игровая приёмка, GEKS и H11 открыты. G09 не закрыт.

## Предыдущие версии

# Актуальный статус · 27.12.2026 · v2.3 Historical Immersion RC1
Автономная работа V23-A–F завершена; реальная игровая приёмка открыта. [Отчёт](v23/REPORT.md), [контрольная точка](WORK-CHECKPOINT.md), [rebuild](../v23/build.py), [handoff](../v23/handoff/README.md). Четыре проверенных кандидата, 228 STATIC PASS, 34 SIMULATION PASS, 0 FAIL; ограничения 52 UNSUPPORTED, 22 BLOCKED, 5 NOT TESTED. Это не релиз, принятый в игре. G08 завершён отдельно только как исследование; v2.4 не начата. Переход после отдельного поручения.
 
## Исторические статусы
 
# [2.2 Integrated Edition](WORK-CHECKPOINT.md) · 26.12.2026

[Четыре сборки и Test Helper](../dist/) · [Инструкция](../v22/helper/START.md). 78 миссий, 92 DDS, 104 события Safe и 116 Experimental. Установка и откат проверены на макете. Следующий этап — живая проверка RU GEKS Safe на EU4 1.37.5. Сохранены контрольные 2.0 и 2.1.

## 27.12.2026 · DOT Autonomous Testing Infrastructure v1.0
В отдельной ветке feature/dot-autonomous-testing-v1: оригиналы четырёх v2.2 ZIP и Test Helper подтверждены по SHA-256/CRC. Итог 211 STATIC PASS, 4 SIMULATION PASS (контрольные сценарии), 8 FAIL (две записи ship_cost × четыре сборки), 26 UNSUPPORTED, 25 BLOCKED, 5 NOT TESTED. Не новый релиз, игровые сценарии и внешние эталоны не проверены. G6/G7 остаются «На проверке». [Отчёт и запуск](../tests/autonomous/README.md).
