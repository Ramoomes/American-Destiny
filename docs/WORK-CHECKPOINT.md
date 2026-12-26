# American Destiny v1.8 QOL LAB — current checkpoint, 2026-12-26
Source branch dev/g2-static; experimental package [lab/v18-qol](https://github.com/Ramoomes/American-Destiny/tree/lab/v18-qol), pinned 4db40725f3840c24e5084f0da8e30778a0b7aaaa.
G2.1 partial runtime PASS: six missions and constitutional event confirmed, flags persist after save/reload. Two decisions visible; execution pending. GEKS corrected translation observed readable in existing save (mission/tooltip/decision). [Evidence](G2.1-RUNTIME-20261226.md), [codec](GEKS-CODEC-20261226.md).
v1.8 package: 78 missions, 154 decisions, 64 events, 95 modifiers, 867 RU/EN loc keys. Added 122 highlight blocks (111 decisions, 11 missions), 41,566 letters recoded in RU. Original 1.7 and G2.1 archives preserved. [Instructions](LAB-18-QOL.md), [receipt](../tests/g2-static/QOL_V18.json). Full v1.8 engine test pending. Visual branch independent; exact vanilla DDS sample profiles recorded there. No new graphics installed.
Next: test v1.8 RU with GEKS LITE only, new non-Ironman USA save, check native highlight for state and territory conditions, event/decision execution, then collect error.log. No repeat G2.1 chain required unless diagnosing. Do not claim all mechanics passed. Continue after new evidence.
## Previous checkpoint (historical, superseded)
# American Destiny v1.7-LAB · dev/g2-static
Последний подтверждённый коммит игровой сборки [5d11f4d0f1819b4f0a63b9b77df4e36c9f289c30](https://github.com/Ramoomes/American-Destiny/commit/5d11f4d0f1819b4f0a63b9b77df4e36c9f289c30). SHA самого пакета и список изменений, включая трекеры и STATUS, получить через git log -1 --name-status -- docs/WORK-CHECKPOINT.md (без фильтра пути для всех файлов). Сначала сверить с origin/dev/g2-static.

Завершено (G2/G3/G4-D/G6) — A–F. Сборка 5d11f4d, 78 миссий, 154 решения, 64 события, 95 модификаторов. Добавлена проверка установки.

В работе, следующий шаг — G2.1 на ПК, затем LAB-17 по docs/LAB-17.md. При ошибке изолировать профиль, сохранить первую строку error.log и исправить генератор.

Проверка — 32 профиля, 867 ключей, 130 записей бюджета, 26 формул. tools/ad_install_check.py выявил изменённый, отсутствующий и лишний файл на временной установке, проверено вычитание строк. Обновлены docs/LAB-17.md, WORK-CHECKPOINT, STATUS, CSV и Excel. Остались универсальные иконки, пробные границы, риски GEKS и сетки.

Ограничения — EU4 1.37.5 и GEKS не запускались. Сначала G2.1, затем отдельная лаборатория. Проверить error.log, дерево и ванильные коллизии, локализацию, смену тега и владельца, сохранение, ИИ и баланс. Границы не утверждены. G2.9 заморожена. Источник v1.2 в prototype/g2-lab-v12-expansion, новые пакеты в tools и data. Сборка и сценарии в [LAB-17](LAB-17.md). Не переносить код в main.

Старые контрольные точки A–F доступны в git log -- docs/WORK-CHECKPOINT.md. Сборка 1.7 уже опубликована в releases/lab. Не пересобирать до появления новых данных. Убедиться, что main содержит актуальные навигацию и журнал v1.7.
