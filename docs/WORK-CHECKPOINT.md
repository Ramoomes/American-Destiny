# American Destiny v1.7-F · dev/g2-static
Подтверждённый HEAD перед записью пакета [c5406504f8558d10707d26d2d9b295810b890ec6](https://github.com/Ramoomes/American-Destiny/commit/c5406504f8558d10707d26d2d9b295810b890ec6). SHA самого пакета и список изменений, включая трекеры и STATUS, получить через git log -1 --name-status -- docs/WORK-CHECKPOINT.md (без фильтра пути для всех файлов). Сначала сверить с origin/dev/g2-static.

Завершено (G2/G6) — F. 78 миссий, 154 решения, 64 события, 95 модификаторов, 867 пар строк. ZIP в releases/lab.

В работе, следующий шаг — Синхронизировать документацию main, затем проверить G2.1 и лабораторию по LAB-17.

Проверка — 32 варианта ZIP с повтором, финансовые потоки, 130 записей бюджета и 45 границ. Изменены tools/ad_build.py, ad_content.py, ad_budget.py, ad_profiles.py, data/ad_*.csv, tests/g2-static/AD_PROFILES.json, docs/LAB-17.md, releases/lab, трекеры.

Ограничения — EU4 1.37.5 и GEKS не запускались. Сначала G2.1, затем отдельная лаборатория. Проверить error.log, дерево и ванильные коллизии, локализацию, смену тега и владельца, сохранение, ИИ и баланс. Границы не утверждены. G2.9 заморожена. Источник v1.2 в prototype/g2-lab-v12-expansion, новые пакеты в tools и data. Сборка и сценарии в [LAB-17](LAB-17.md). Не переносить код в main.
