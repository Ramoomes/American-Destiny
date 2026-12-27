# American Destiny autonomous test run

UTC: 2026-12-27T05:21:38.065639+00:00
Time: 3.119 s

## Counts
- BLOCKED: 25
- FAIL: 8
- NOT TESTED: 5
- SIMULATION PASS: 4
- STATIC PASS: 211
- UNSUPPORTED: 26

## Findings (non-pass)
- UNSUPPORTED [EN_Experimental/events/event.hidden_without_option] events/ad_v2_credit.txt:76 american_destiny.2033: hidden = yes; visible option requirement is inapplicable, hidden event runtime semantics not verified
- FAIL [EN_Experimental/modifiers/invalid.ship_cost] common/event_modifiers/ad_21.txt:46 ship_cost is not the EU4 ship cost modifier; pinned CWT lists global_ship_cost
- FAIL [EN_Experimental/modifiers/invalid.ship_cost] common/event_modifiers/ad_v2.txt:12 ship_cost is not the EU4 ship cost modifier; pinned CWT lists global_ship_cost
- UNSUPPORTED [EN_Experimental/coverage/literal.trigger] missions/ad_v2.txt:1398 canton; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [EN_Experimental/coverage/literal.trigger] missions/ad_v2.txt:1398 nippon; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [EN_Experimental/coverage/literal.trigger] missions/ad_v2.txt:1398 philippines; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [EN_Experimental/coverage/literal.effect] events/ad_21.txt:416 secede_province; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [EN_Experimental/coverage/engine.semantics] :0 Unknown/dynamic scopes and builtins, gameplay readiness, reward delivery/repetition and notifications are not executed; root_path is graph-only.
- BLOCKED [EN_Experimental/compatibility/external.engine_sources] :0 EU4 1.37.5 and installed GEKS files, fonts, load order and runtime not established. No rendering or compatibility claim.
- NOT TESTED [EN_Experimental/package/release.archives] .:None Not repository root; run separately on the pinned repository for archive provenance.
- BLOCKED [EN_Experimental/package/install.inventory] .:None Independent post-install state.json and actual installed pair not supplied. A release archive does not certify an installation.
- BLOCKED [EN_Experimental/historical_diagnostics/diagnostics.input] diagnostics.zip:None Original v2.2 Helper report/error.log not supplied. Historical symptoms are not independent engine evidence.
- BLOCKED [EN_Experimental/compatibility/compat.vanilla] .:None not supplied/available
- BLOCKED [EN_Experimental/compatibility/compat.geks] .:None not supplied/available
- UNSUPPORTED [EN_Experimental/compatibility/compat.engine] .:None No engine/load-order/GUI, DLC archives, savegame, or runtime merge semantics validated.
- FAIL [EN_Safe/modifiers/invalid.ship_cost] common/event_modifiers/ad_21.txt:46 ship_cost is not the EU4 ship cost modifier; pinned CWT lists global_ship_cost
- FAIL [EN_Safe/modifiers/invalid.ship_cost] common/event_modifiers/ad_v2.txt:12 ship_cost is not the EU4 ship cost modifier; pinned CWT lists global_ship_cost
- UNSUPPORTED [EN_Safe/coverage/literal.trigger] missions/ad_v2.txt:1398 canton; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [EN_Safe/coverage/literal.trigger] missions/ad_v2.txt:1398 nippon; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [EN_Safe/coverage/literal.trigger] missions/ad_v2.txt:1398 philippines; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [EN_Safe/coverage/engine.semantics] :0 Unknown/dynamic scopes and builtins, gameplay readiness, reward delivery/repetition and notifications are not executed; root_path is graph-only.
- BLOCKED [EN_Safe/compatibility/external.engine_sources] :0 EU4 1.37.5 and installed GEKS files, fonts, load order and runtime not established. No rendering or compatibility claim.
- NOT TESTED [EN_Safe/package/release.archives] .:None Not repository root; run separately on the pinned repository for archive provenance.
- BLOCKED [EN_Safe/package/install.inventory] .:None Independent post-install state.json and actual installed pair not supplied. A release archive does not certify an installation.
- BLOCKED [EN_Safe/historical_diagnostics/diagnostics.input] diagnostics.zip:None Original v2.2 Helper report/error.log not supplied. Historical symptoms are not independent engine evidence.
- BLOCKED [EN_Safe/compatibility/compat.vanilla] .:None not supplied/available
- BLOCKED [EN_Safe/compatibility/compat.geks] .:None not supplied/available
- UNSUPPORTED [EN_Safe/compatibility/compat.engine] .:None No engine/load-order/GUI, DLC archives, savegame, or runtime merge semantics validated.
- UNSUPPORTED [RU_GEKS_Experimental/events/event.hidden_without_option] events/ad_v2_credit.txt:76 american_destiny.2033: hidden = yes; visible option requirement is inapplicable, hidden event runtime semantics not verified
- FAIL [RU_GEKS_Experimental/modifiers/invalid.ship_cost] common/event_modifiers/ad_21.txt:46 ship_cost is not the EU4 ship cost modifier; pinned CWT lists global_ship_cost
- FAIL [RU_GEKS_Experimental/modifiers/invalid.ship_cost] common/event_modifiers/ad_v2.txt:12 ship_cost is not the EU4 ship cost modifier; pinned CWT lists global_ship_cost
- UNSUPPORTED [RU_GEKS_Experimental/coverage/literal.trigger] missions/ad_v2.txt:1398 canton; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [RU_GEKS_Experimental/coverage/literal.trigger] missions/ad_v2.txt:1398 nippon; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [RU_GEKS_Experimental/coverage/literal.trigger] missions/ad_v2.txt:1398 philippines; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [RU_GEKS_Experimental/coverage/literal.effect] events/ad_21.txt:416 secede_province; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [RU_GEKS_Experimental/coverage/engine.semantics] :0 Unknown/dynamic scopes and builtins, gameplay readiness, reward delivery/repetition and notifications are not executed; root_path is graph-only.
- BLOCKED [RU_GEKS_Experimental/compatibility/external.engine_sources] :0 EU4 1.37.5 and installed GEKS files, fonts, load order and runtime not established. No rendering or compatibility claim.
- NOT TESTED [RU_GEKS_Experimental/package/release.archives] .:None Not repository root; run separately on the pinned repository for archive provenance.
- BLOCKED [RU_GEKS_Experimental/package/install.inventory] .:None Independent post-install state.json and actual installed pair not supplied. A release archive does not certify an installation.
- BLOCKED [RU_GEKS_Experimental/historical_diagnostics/diagnostics.input] diagnostics.zip:None Original v2.2 Helper report/error.log not supplied. Historical symptoms are not independent engine evidence.
- BLOCKED [RU_GEKS_Experimental/compatibility/compat.vanilla] .:None not supplied/available
- BLOCKED [RU_GEKS_Experimental/compatibility/compat.geks] .:None not supplied/available
- UNSUPPORTED [RU_GEKS_Experimental/compatibility/compat.engine] .:None No engine/load-order/GUI, DLC archives, savegame, or runtime merge semantics validated.
- FAIL [RU_GEKS_Safe/modifiers/invalid.ship_cost] common/event_modifiers/ad_21.txt:46 ship_cost is not the EU4 ship cost modifier; pinned CWT lists global_ship_cost
- FAIL [RU_GEKS_Safe/modifiers/invalid.ship_cost] common/event_modifiers/ad_v2.txt:12 ship_cost is not the EU4 ship cost modifier; pinned CWT lists global_ship_cost
- UNSUPPORTED [RU_GEKS_Safe/coverage/literal.trigger] missions/ad_v2.txt:1398 canton; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [RU_GEKS_Safe/coverage/literal.trigger] missions/ad_v2.txt:1398 nippon; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [RU_GEKS_Safe/coverage/literal.trigger] missions/ad_v2.txt:1398 philippines; not resolved by this partial static registry; not proof of an engine error
- UNSUPPORTED [RU_GEKS_Safe/coverage/engine.semantics] :0 Unknown/dynamic scopes and builtins, gameplay readiness, reward delivery/repetition and notifications are not executed; root_path is graph-only.
- BLOCKED [RU_GEKS_Safe/compatibility/external.engine_sources] :0 EU4 1.37.5 and installed GEKS files, fonts, load order and runtime not established. No rendering or compatibility claim.
- NOT TESTED [RU_GEKS_Safe/package/release.archives] .:None Not repository root; run separately on the pinned repository for archive provenance.
- BLOCKED [RU_GEKS_Safe/package/install.inventory] .:None Independent post-install state.json and actual installed pair not supplied. A release archive does not certify an installation.
- BLOCKED [RU_GEKS_Safe/historical_diagnostics/diagnostics.input] diagnostics.zip:None Original v2.2 Helper report/error.log not supplied. Historical symptoms are not independent engine evidence.
- BLOCKED [RU_GEKS_Safe/compatibility/compat.vanilla] .:None not supplied/available
- BLOCKED [RU_GEKS_Safe/compatibility/compat.geks] .:None not supplied/available
- UNSUPPORTED [RU_GEKS_Safe/compatibility/compat.engine] .:None No engine/load-order/GUI, DLC archives, savegame, or runtime merge semantics validated.
- BLOCKED [REPOSITORY/package/install.inventory] .:None Independent post-install state.json and actual installed pair not supplied. A release archive does not certify an installation.
- BLOCKED [REPOSITORY/historical_diagnostics/diagnostics.input] diagnostics.zip:None Original v2.2 Helper report/error.log not supplied. Historical symptoms are not independent engine evidence.
- BLOCKED [REPOSITORY/compatibility/compat.mod_root] .:None No unpacked EU4 mod root with a descriptor and content; compare an edition separately.
- UNSUPPORTED [global/simulation/unavailable_decision] None:None take_decision ad_control_franchise: the country is not allowed to take — the decision's allow        block does not hold in the model
- UNSUPPORTED [global/simulation/unsupported_income] None:None tests/control.txt:13:14: add_years_of_income is a known game effect the offline model refuses to approximate
- BLOCKED [global/compatibility/eu4_reference_base] :0 No authorized EU4 1.37.5 file baseline supplied; no engine or full command/scope validation
- BLOCKED [global/compatibility/geks_reference_base] :0 No authorized GEKS mod file baseline supplied; full conflict comparison not confirmed
- NOT TESTED [global/engine/engine_and_visual] :0 EU4 not installed/launched (explicit scope); no engine or visual pass asserted
