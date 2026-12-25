# Рекомендованная архитектура после второго исследования
25.12.2026 · G1-A.2 · Исследование, D018. Не реализация.

Не новый product decision; D018 приоритет. До G2 не писать основной мод. 
## Ядро S0 (первый играбельный релиз)
Vanilla map / trade graph V0, normal North America colonial setup. 13 colonies → vanilla independence/USA formation → five-column mission tree with phase flags → one republic reform + native Parliament laws → five or ten first missions prove UI/true rewards/reload → G3 full manifest from historical G1-B. First state admission explicit real group, true ownership and separate permanent admission reward versus active provincial specialization. Native economy/army/tech, actual cultures, bounded local bonuses, accepted culture and real center — not mixed pop.
Versioned manifest data: mission stable ID, family, slot/row, prereqs, potential, trigger/effect source, reward-once ID, RU/EN keys, DLC alternative, test evidence; historical ID links G1-B not copy. Separate data manifest for state groups, laws/companies. Build offline deterministic text+localisation, static references, graph checks, versioned zip only after implementation authorized. Local SQL index for effective playset candidate, not mandatory dependency. No full local content copy to GitHub.
## Optional S1 packages by G2 Go/Fallback
1. Trade T1 candidate isolated from core; no forced dependencies. V0 use trade investments and power. T2/T4 later only measurable benefit; T3 defer.
2. One policy power + 1–3 buttons, Parliament, existing tiers and decisions; no custom global GUI. One culture wave/center; bounded budgets and deletion/ownership. 
3. CSA if reliable two-tags split + independent saves. Otherwise disaster + reconstruction. 
4. Corporation slots 1→3, one pact/one creditor pair only if cheap; native borrowing/subsidies otherwise.
5. Date-only add-on short test 1820–1840, no new tech era. 
6. Optional art from owned original source, native .dds formatting checked; no EXE/DLL, full conversion or arbitrary AI changes.
## Gate order
G0/D018 established → G1 internet completed and source audit → G1 local read-only inventory and exact versions → G2 native small vertical slice with one synthetic negative control per risky behavior → G3 data/graph → G4 content. Do not block baseline on optional S1 (except owner's mandatory useful trade fallback). Risk events isolated from production save. 
## Improved risk-based tests
IDs in [RED_TEAM_RISKS.csv](RED_TEAM_RISKS.csv); requirements separate static, runtime, independent quantitative evidence. No hard claim that control scripts reproduce real mission rewards. 
