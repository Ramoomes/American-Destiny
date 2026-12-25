# Локальные проверки: минимальный порядок
25.12.2026 · G1-A.2 · Исследование, D018. Не реализация.

**Не выполнять сейчас**: владелец запретил PC, запуск игры и CI. Следующий отдельный допуск только на read-only inventory cloud/PC as chosen. 
| Очередь | Проверка | Доказательство / остановка |
|---|---|---|
| L0 | Сборка, checksum, DLC + GEKS exact name/version/encoding, launcher playset order; список путей и sha, derived ID/goods only | local receipt; нет version match → адаптация источника; no upload game files |
| L1 | Scope/keys из локального readme, map/definition/area IDs, province groups, state manifest and ownership, vanilla USA/13 colonies/regions; effective override list | exact IDs incl negative invalid sample on static fixture only |
| L2 | 5–10 миссий direct USA и natural colonial independence, 1 reform, 1 state + true UI click, RU/EN/GEKS baseline; reload | 3 gates: static, real click + numerical reward, reload & downstream unlock; no fake PASS |
| L3 | Day/turn/year rollover, duplicate once flags; active vs permanent modifiers, save loss/regain, missing DLC | no repeat prizes; owner transition; UI layout/loc old canaries; any core fail → fix |
| L4 | V0/T1 observer paired configurations, 1444 dates and nodes, colony speed/coverage, Europe economy/fleet, direct USA | trade add-on separately; V0 fallback (no change if harm); no T2–4 until decision |
| L5 | One frontier, one culture center/migration, one political bar or parliament law; tests under missing DLC, zero treasury, late USA | only proceed if bounded and no regressions; fallbacks in register |
| L6 | One CSA split/reunify + save midwar, one corporation/loan/pact only if cheap | if tough, disaster/vanilla decision; no core blocker |
| L7 | Short 1820–1840+ optional end date bridge; actual AI, tech max, performance, expiry, save/reload | separate no effect on core; fallback 1821 |
| L8 | Regress core+selected add-ons, actual GEKS, ZIP CRC/checksum, no global scripts/data copied | release evidence after G4/G6, not now |
Full local inventory checklist previously [G1-A](../G1-A/LOCAL_FILES_REQUIRED.md); do not repeat web audit. 
