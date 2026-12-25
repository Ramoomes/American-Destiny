# G1-B v0.3 — сверка и бюджет
25.12.2026. 78 исходных строк v0.1 сопоставлены с открытыми страновыми таблицами 1.35 (VEN 1.37), не локальными файлами. 31 новых строк идей и 46 строк миссий/реформ/событий/механик; 301 числовых строк всего. Данные v0.2 построчно не перепроверялись. Названия описательные, точные raw IDs и DLC проверить локально.

## Исправления
VEN: лимит флота +25→+50%, tech cost -5→-10% (1.37); уточнены названия идей. Процентный goods produced отделён от абсолютного. Для FRA релизные примечания и таблица Wiki расходятся по размещению -10% development cost (tradition/ambition), само значение совпадает; локальная сверка. Версионная метка не означает актуальность для установленной игры.

## USA: не дублировать ваниль
Республиканский путь national ideas 1.35: +1 merchant, +50% marine force limit (не всей армии), +0.3 yearly republican tradition (другие показатели легитимности альтернативны), +5 heretic tolerance, -2 unrest, +1 colonist, +10% morale, +15% goods produced modifier, +1 yearly prestige, -0.025 monthly autonomy change, -10 п.п. minimum autonomy in territories. https://www.eu4cn.com/wiki/%E7%BE%8E%E5%88%A9%E5%9D%9A.
Четыре уникальные миссии: Independence, Defend Freedom, Conquer Florida, Reach Mississippi. Уже есть +100 reform progress, условные +10 RT, +50 army tradition и +2 stability, временные колонизационные эффекты. Generic recruitment даёт +5% morale на 25 лет. https://www.eu4cn.com/wiki/%E7%BE%8E%E5%9B%BD%E4%BB%BB%E5%8A%A1 (помечено устаревшим, 1.35). Сопоставить с HB-B/D, не выдавать дважды.
American Dream: usa_dlc.35 — -20% idea cost на 20 лет за 0.25 годового дохода; https://www.eu4cn.com/wiki/%E7%BE%8E%E5%9B%BD%E6%A2%A6%E4%BA%8B%E4%BB%B6. Проверить уже существующие события конституции, банка, рабства, экспедиций, партий; не дублировать. Точные modifiers American Republic не извлечены.

## Сравнение известных компонентов (не максимумы кампании)
USA +10% morale идей и +5% generic mission = +15% при одновременной активности. PRU +5% discipline идеи и +10% upgraded militarization при 100% = +15% discipline от этих двух источников; ранняя и поздняя шкалы не суммируются. Цена — военные очки, спад шкалы; Stratocracy отдельно -50% governing capacity и -0.5 yearly republican tradition. https://www.eu4cn.com/wiki/%E6%99%AE%E9%B2%81%E5%A3%AB.
GBR +20% naval morale/+15% heavy ship combat/+20% goods produced; NED +50% naval force limit/+15% trade efficiency; VEN 1.37 +50% naval force limit/+20% trade efficiency/+20% global trade power/+10% goods produced. Разные версии — ориентиры, не синхронный эксперимент.
FRA 1.37: +0.2 absolute goods и -5% dev cost после 50 manufactories и иных условий, разные Colbert options несовместимы. https://eu4cn.win/?p=20665. Qing v0.2: взаимоисключающие торговые ветви.
Республика: обычный 4-летний цикл, 10 tradition за переизбрание, базовое +1/год, USA ambition +0.3/год. Упрощённо +5.2 за 4 года, чистый расход 4.8; не учитывает реформы/события. https://www.eu4cn.com/wiki/统治者; https://www.eu4cn.com/wiki/共和制. RT и длина выборов входят в бюджет monarch points.

## Фазовый бюджет: относительные цели, без утверждения процентов
| Фаза | Приоритет | Постоянное | Условное/временное | Цена |
|---|---|---|---|---|
| P1 колония | порты/самоуправление | локальные институты | поддержка торговли | инфраструктура, зависимость |
| P2 независимость | оборона/дипломатия | республика | мобилизация и признание | долг и потери, не дублировать +50 AT |
| P3 федерация | стабильность/кредит | ограниченные институты | законы, банк | расходы, политические альтернативы; не дублировать -2 unrest |
| P4 континент | интеграция/дороги | локальные штаты | экспедиции/миграция | управление, инфраструктура, не глобальный -25% CCR |
| P5 океан | торговля/флот | опорные порты | платные компании, договоры | флот, бюджет, конкуренция |
| P6 гегемон | выбранное лидерство | ограниченный итоговый бонус | поддержание влияния | союзы, помощь, базы, содержание; не PRU+GBR+QNG одновременно |
В G3 вести total = база vanilla + постоянные + максимум совместимых условных + временный пик, local отдельно. Одинаковые tech/ideas/dev/institutions/version для сравнений. Goods produced absolute отдельно от процентов; реальные прибыли после расходов. Проверить нижний предел ставки, долговые циклы, re-election, потерю базы/альянса, 1/3 компании, максимум M10, ранний/поздний USA, мир/война, CSA. Никаких окончательных чисел или PASS.

## Источники
- USA: https://www.eu4cn.com/wiki/%E7%BE%8E%E5%88%A9%E5%9D%9A (1.35).
- FRA: https://www.eu4cn.com/wiki/%E6%B3%95%E5%85%B0%E8%A5%BF (1.35).
- ENG: https://www.eu4cn.com/wiki/%E8%8B%B1%E6%A0%BC%E5%85%B0 (1.35).
- GBR: https://www.eu4cn.com/wiki/%E5%A4%A7%E4%B8%8D%E5%88%97%E9%A2%A0 (1.35).
- SPA: https://www.eu4cn.com/wiki/%E8%A5%BF%E7%8F%AD%E7%89%99 (1.35).
- POR: https://www.eu4cn.com/wiki/%E8%91%A1%E8%90%84%E7%89%99 (1.35).
- HAB: https://www.eu4cn.com/wiki/%E5%A5%A5%E5%9C%B0%E5%88%A9 (1.35).
- POL: https://www.eu4cn.com/wiki/%E6%B3%A2%E5%85%B0 (1.35).
- TUR: https://www.eu4cn.com/wiki/%E5%A5%A5%E6%96%AF%E6%9B%BC (1.35).
- QNG: https://www.eu4cn.com/wiki/%E5%A4%A7%E6%B8%85 (1.35).
- RUS: https://www.eu4cn.com/wiki/%E4%BF%84%E7%BD%97%E6%96%AF (1.35).
- SWE: https://www.eu4cn.com/wiki/%E7%91%9E%E5%85%B8 (1.35).
- PRU: https://www.eu4cn.com/wiki/%E6%99%AE%E9%B2%81%E5%A3%AB (1.35).
- NED: https://www.eu4cn.com/wiki/%E5%B0%BC%E5%BE%B7%E5%85%B0 (1.35).
- ITA: https://www.eu4cn.com/wiki/%E6%84%8F%E5%A4%A7%E5%88%A9 (1.35).
- VEN: https://www.eu4cn.com/wiki/%E5%A8%81%E5%B0%BC%E6%96%AF (1.37).
- MLO: https://www.eu4cn.com/wiki/%E7%B1%B3%E5%85%B0 (1.35).
- USA missions/events и FRA missions выше; Paradox https://www.paradoxinteractive.com/games/europa-universalis-iv/add-ons/europa-universalis-iv-domination; релизные примечания 1.35 https://devtrackers.gg/europa-universalis/p/983f93c3-europa-universalis-iv-1-35-ottomans-is-now-live. Дата доступа 25.12.2026. Wiki CC BY-NC-SA 4.0; игровые материалы Paradox; фактические числа и собственные краткие описания, без копирования исходников.

## Остаток
Выборка миссий и реформ GBR/ENG/SPA/POR/NED/VEN следующая, далее HAB/POL/TUR/MNG/MGE/MOS/RUS/SWE/DAN/NOR/SCO/BRA/ITA/MLO/GEN/LAN/NAP; BOH/QNG/BUR/FRA/PRU/USA выборочно, не исчерпаны. Локально: версии, DLC, raw keys, stacks, повторяемость, верификация v0.2; точечные исторические источники также не закончены. D018 без изменения, G1-A не тронут.
