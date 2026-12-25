# Module implementation contracts v0.2

## government
Entry: ad_federal_laws
- State: republic_type (native mutually exclusive); active_law_flags; policy_alignment candidate
- Transition: one law per category, explicit adoption conditions and cost, repeal clears modifier; no double reform
- Fallback: vanilla parliament + decisions + timed event modifiers
- Tests: republic exclusive; law adoption/repeal; reload; AI no unsolicited activation

## states
Entry: ad_northwest_ordinance
- State: approved IDs; admission flags; active ownership condition
- Transition: admit once only when all required provinces cored and owned; specialization separately follows ownership and goods
- Fallback: one-time local integration decision, no recurring effect until tested
- Tests: loss/regain; double click; goods changed; invalid and overlapping IDs

## corporations
Entry: ad_inland_trade
- State: unlocked slots 1..3; unique active company IDs; maintenance and actual goods eligibility
- Transition: charter requires funds, slot and eligible goods; suspend if maintenance or eligibility fails; repeal removes effect; no free re-charter
- Fallback: limited-duration provincial investment decisions
- Tests: slot cap; duplicate; insolvency; same-month repeal exploit; loss of province

## culture
Entry: ad_migration_centres
- State: actual culture; center province ID; capacity; accepted cultures; bounded bonus share
- Transition: existing valid center first; new center only absent or full, no global scan; calculate bonus on real eligible development, never innate traits
- Fallback: vanilla accepted culture and bounded event modifier
- Tests: no duplicate center; center lost; capacity full; no free development loop; acceptance lost

## frontier
Entry: ad_western_expeditions
- State: expedition funded; owner consent; eligible adjacency; claimed once
- Transition: fund and complete expedition event; transfer only after existing owner consent/conditions; ordinary colonization unless Frontier native gate passes
- Fallback: vanilla colonists and funded events
- Tests: insufficient funds; wrong owner; consent denied; no repeat purchase; AI not blocked

## crisis
Entry: ad_union_tensions
- State: tensions; crisis phase; emancipation; reconstruction phase
- Transition: peaceful resolution is possible; actual civil war optional disaster path; emancipation and reconstruction reachable without forced war; declining temporary effects
- Fallback: disaster/rebels and reconstruction decisions, CSA only after native test
- Tests: peaceful resolution; war ends; reload; tag switch; expiry

## trade
Entry: ad_pacific_commerce
- State: V0 default; T1 isolated
- Transition: build T1 locally on exact hash, verify topology and compare observer; no in-session rewrite
- Fallback: trade investments, centers, local trade power, merchant management
- Tests: DAG/order; AI colonies; European economy; merchant UI

## diplomacy_credit
Entry: ad_strategic_partnerships
- State: consensual pact; one creditor pair prototype; outstanding principal; repayment
- Transition: explicit consent, limited principal and exposure, no infinite capital; cancel/settle on relationship loss
- Fallback: vanilla subsidies/trade rights and borrowing
- Tests: decline; default; cancellation; no duplicate; AI acceptance

## science_military
Entry: ad_patent_system
- State: institution investment; actual army/navy and technology; phase budget
- Transition: native development, institutions, academies and existing units; reward actual investment, no modern weapons or tech
- Fallback: timed vanilla modifiers
- Tests: cap/stack; late start; temporary expiry
