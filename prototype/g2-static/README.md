# G2-Static — candidate, not release
2026-12-25. Six USA missions, two columns, one triggered constitutional event, EN localisation and RU source. Actual game, exact installed version and GEKS not yet checked. Candidate based on public 1.37 schema and G1-A B01/B05; see pinned [mission schema](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/missions/missions.cwt). Does not override vanilla formation or map. Potential USA-only; vanilla USA mission grid may conflict; do not use with production saves. ai=no for pilot; not a release policy. Rewards provisional.
From repo root: node tools/generate_missions.mjs --check; node tools/generate_missions.mjs --write regenerates data-derived files. python tools/build_g2_zip.py --out AD_G2_UNTESTED.zip builds isolated English candidate. Russian source stays outside game payload until exact GEKS encoding/font verified. No auto install. Do not run on a real save.
## Deferred by design
- State admission: no guessed province IDs. Need one verified historical state group, ownership/core conditions, one-time admission flag and separate active local bonus.
- Government reform: no guessed tier/vanilla eligibility; need installed vanilla republic tier and valid key.
- Trade T1: no copying published vanilla file. Need local 00_tradenodes.txt; apply two removals and end=yes with exact parser, compare order/edges, observer. 
- Colonial eligibility, actual tree collision, historical event chain, RU/GEKS and numerical rewards: local tests mandatory.
See [local gate](../../docs/G2-STATIC-HANDOFF.md).
