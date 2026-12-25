# Локальный остаток G1-A, без доступа к ПК сейчас
**Не запрашивать пароль, выгрузку игры, оригинальные файлы или DLC/EXE/DLL.** Проект публичный. Получить read-only inventory, derived IDs/metadata/точные paths и результаты; private raw files остаются у владельца. 
| Блок | Что получить локально | Результат |
|---|---|---|
| Версия | Меню actual build/checksum; Steam/GOG; launcher, активные DLC и версия GEKS/load order | 1.37.5.0 Inca (491d) — сторонний reference, не наш факт; verify. |
| Packaging | Local userdir, descriptor sample, empty isolated playset | Подтверждённый путь; не менять обычный profile. |
| Script | Installed effect/trigger/modifier/scope docs; help для doc commands, common/scripted_triggers/effects/functions, effective CWT rules | Exact keys, scope, signature, file path/line/version; не выдумывать script_docs (Jomini ≠ EU4). |
| Missions/government | missions/USA_Missions, English, RB_English; decisions/USANation, ColonialNations; events/AmericanRevolution, USADLC; government_reforms/mechanics, parliament_issues/bribes, ideas; sprites | Actual formation and DLC, attach key, dates/slots, rewards, election. |
| Штаты | map/definition.csv, area.txt, region.txt, colonial_regions, province history and names, read-only map/debug IDs | [G1-B state reference](../G1-B/STATES_REFERENCE.csv) уже содержит **50 state codes**, исторические профили и placeholders province_ids/goods. В G1-A сделать derived mapping по postal+build, unique province IDs, exact/overlap/partial/unknown, без geometry. Не переписывать G1-B. Сначала one small state group. |
| Trade | common/tradenodes/00_tradenodes.txt; centers_of_trade; tradegoods; prices; trade_companies; tradecompany_investments; original order/control/path/adjacency | Повторить DAG на exact local file, baseline vs [receipt](TRADE_GRAPH_RECEIPT.json); UI arrow check. |
| Diplomacy | new_diplomatic_actions; diplomatic_actions; subject_types; opinion_modifiers; actual loan effects | ROOT/FROM, acceptance, basing/charter/protectorate gates, paired cash. |
| Crises/cultures | disasters/rebel_types, cultures, religions, holy_orders, state_edicts; government reforms; country tags/history | Exact CSA tag and eligibility, ability/flags, actual center/edicts/DIwan/Frontier. |
| Balance | local event/static modifiers, defines, missions/rewards, reform stages | G1-B owns balance catalog; G1-A keys/scopes, verify numerical totals later. |
| UI/GEKS | locale headers/encoding/BOM, fonts/interfaces/sprite metadata, GEKS actual edition/version, file list+hash only | RU/EN test, no raw keys/garbled glyphs; no copied assets. |
| Evidence | isolated non-Ironman saves; error.log/game.log; before/after numeric evidence; version/DLC | Safe aggregate receipts only, authorized future runtime. |
| Date | common/defines.lua/per-key overrides, actual tech/ages/end date | 1821 crossing/reload if approved, no new tech. |

### Next: one grouped action when owner can provide game
Read-only inventory (metadata + exact derived state/trade mapping), then G2 vertical slice of 5–10 missions plus reform, state, RU/EN, one actual click. Trade T1 separate, other high risk prototypes small. G1-A not fully done until local evidence. No owner PC action now, no repeated web audit.
