# Offline v0.4 — 2026-12-26
First G2.1 unchanged. Separate untested lab requires ad_g2_federal_act_done. No paid modes/game launch.
## Delivered
- [Migration, frontier and Union lab](../prototype/g2-lab-v04): 9 decisions, 4 triggered events, 7 modifiers, 40 localisation keys in each language. [Contract](../data/lab-v04-contract.json). Pure JS model checked 303 assertions: treasury/once-flag logic and peaceful/crisis sequence reachability. These are model assertions, not execution of emitted script.
- Migration: paid investment, reuse Manhattan (965) if already Irish, fallback local integration otherwise, optional expansion after development 20. No new culture centre creation, random wave or second centre yet. Manhattan, Chesapeake 950/952 and Ohio 948 present in owner's inventory; Irish exists in base history. No forced culture replacement.
- Frontier: paid expedition, 180-day report conditional on retaining core access, investment in already-owned Ohio. No automatic land purchase, map reveal, native Siberian Frontier or transfer.
- Union: convention with peaceful or temporary tension route, reform act, reconstruction with two successive durations, civil rights decision. Flags do not enact real abolition; CSA and actual disaster/rebels not implemented. Delayed event delivery, lost eligibility, timed-modifier semantics and recovery need runtime tests.
- [Adapter catalog and phase ledger](../data/mission-adapters-v04.json): 45 distinct semantic condition keys; classifications {"SEMANTIC_UNRESOLVED":28,"NATIVE_CANDIDATE_VERIFY":8,"LAB_FLAG_PARTIAL":5,"PILOT_SYNTAX_CANDIDATE":4}. All new emission disabled, partial flags clearly labelled. One-time sums by phase; no approval of balance. Avoid double costs between decisions and mission claims.
## Next
Develop bounded company lifecycle and diplomacy/credit fallback, reusable adapter compiler and package builder with cross-module dependency checks. Expand geographical mapping where evidence allows. Do not repeat whole web research. Test original G2.1 first when EU4 available.
🟢 Можно продолжать.
