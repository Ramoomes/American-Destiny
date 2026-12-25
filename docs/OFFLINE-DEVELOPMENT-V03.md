# Offline development v0.3 — 2026-12-25
Owner requests continued useful offline work and green/red continuation marker. Frozen G2.1 ZIP untouched; no game execution or paid modes. All new design/experiments untested, not release-enabled.
## Delivered
- [Mission specifications](../data/mission-specifications-v03.json): all 48 backbone missions, 95 typed condition entries, 64 one-time reward entries, costs guarded by treasury, six G2.1 reward sets retained. Semantic condition IDs are not PDXScript keys. New values are provisional and additional timed/permanent modifiers deferred to cumulative phase budget. All emit=false. [Receipt](../tests/g2-static/MISSION_SPEC_RECEIPT_V03.json). Illustrative all-mission total +580 ADM, +700 DIP, +195 MIL, +40 prestige, -1475 treasury; not a balance result and not all necessarily reachable under same conditions. 
- [State anchors](../data/state-anchors-v03.json): 118 distinct candidate province IDs for all 50 states, checked against actual owner inventory for ID, history and area presence, no duplicates. Only 36 initial trade-good entries known (see receipt for exact count). Geographic assignment is approximate, partial, not final; no approved state mappings or emitted admission decisions, DC separate. Do not confuse starting goods with runtime goods. 
- [Law and company lab](../prototype/g2-lab-laws-companies/README.md): native candidate source for 2 mutually exclusive one-year acts, 4 charters, 2 paid slot upgrades. One-to-three slots verified by 256 logical cases of active-set/flag combinations, not game. Annual prepaid expense and 365-day modifiers, no repeat instant grants. Actual eligibility, modifier keys, expiry, goods loss cleanup, AI and GEKS need native validation. Isolated source, no new installable release. 
## Next work
1. Continue offline migration and frontier prototypes; separate optional modules, use exact local IDs where available and do not assume unverified scopes. 
2. Add typed adapter catalog, deterministic test fixtures and budget by phase; implement additional reversible content once exact native keys supported.
3. Expand state candidate boundaries, handle all unassigned/ambiguous provinces, keep full mappings disabled until review. 
4. Preserve G2.1, native run later; no game PASS claimed.
🟢 Можно продолжать — meaningful offline work remains.
