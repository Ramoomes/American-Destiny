# [2.2 Integrated Edition](WORK-CHECKPOINT.md) · 26.12.2026

[Четыре сборки и Test Helper](../dist/) · [Инструкция](../v22/helper/START.md). 78 миссий, 92 DDS, 104 события Safe и 116 Experimental. Установка и откат проверены на макете. Следующий этап — живая проверка RU GEKS Safe на EU4 1.37.5. Сохранены контрольные 2.0 и 2.1.

## 27.12.2026 · DOT Autonomous Testing Infrastructure v1.0
В отдельной ветке feature/dot-autonomous-testing-v1: оригиналы четырёх v2.2 ZIP и Test Helper подтверждены по SHA-256/CRC. Итог 211 STATIC PASS, 4 SIMULATION PASS (контрольные сценарии), 8 FAIL (две записи ship_cost × четыре сборки), 26 UNSUPPORTED, 25 BLOCKED, 5 NOT TESTED. Не новый релиз, игровые сценарии и внешние эталоны не проверены. G6/G7 остаются «На проверке». [Отчёт и запуск](../tests/autonomous/README.md).

## 27.12.2026 · G08 Government Overhaul Research
В отдельной исследовательской поставке подготовлены [G08](../research/G08-government-v24/README.md): 15 нативных паттернов, 7 модов/UX-проектов, Harmony/CWT, аудит 17 систем, сравнительная матрица 14 направлений, 13 DLC-осей, 14 GEKS-рисков и 15 тестовых групп. Только документация; v2.2, main, игровые исходники и v2.3 не менялись. G08 — Выполнено (исследование и независимая проверка); архитектура и runtime ожидаются отдельным этапом.
