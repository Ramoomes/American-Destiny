# G2-Static — handoff to owner / local game
2026-12-25. Development branch dev/g2-static; based on main 338198c8 (G1-B v0.9), research G1-A/A.2 retained in separate branches. No merge and no paid execution. G1-A stays На проверке; G1-B В работе; G2 В работе (static only).
## Done
- JSON manifest 6 missions, 2 series, one event, 15 RU/EN keys per language.
- Deterministic JS generation and 10 self-tests in tool isolate (not Node CLI or EU4); generated files committed.
- Read-only inventory Python draft, English-only ZIP builder draft. Python scripts not yet run against actual installation. No trade/map edits, no game launch.
## When PC is needed
Now the next high-value step is local inventory, not another web audit. Owner can wait until PC access; no remote access required. Obtain repo branch via Download ZIP, extract anywhere outside game. Run Python from extracted root:
```powershell
python tools/inventory_eu4.py --game "D:\SteamLibrary\steamapps\common\Europa Universalis IV" --out "$env:USERPROFILE\Desktop\AD_inventory.json"
```
Replace example path with real Steam install (Steam Library > EU4 > Properties > Installed Files > Browse). No password, no admin, no game file changes. Report should be reviewed and shared privately, not committed blindly. Additionally screenshot main-menu version/checksum and launcher enabled DLC + GEKS name/version/load order. The inventory contains derived IDs/names, candidate goods and metadata only; it cannot infer active DLC or GEKS. If Python unavailable, send path/version first; provide PowerShell fallback separately.
## After inventory
1. Verify exact province groups/goods and parse local trade graph with T1; verify mission keys and icon, USA vanilla mission series and reform tier; GEKS encoding.
2. Add one real state admission and one reform with local evidence; correct mission collision/eligibility. Validate generator outputs in Node and local CWT/indexer if available.
3. Build test ZIP, install in isolated playset; no normal save. Direct USA real click with before/after prestige/points, event, next mission unlock; reload; natural colonial formation later.
4. Only then optional T1 test vs V0, observer. No new research unless a concrete blocker appears.
## Acceptance
G2-Static is preliminary code, not G2 pass. No full tree before successful native slice and historical/balance design gate. Any script not tested on real data stays candidate.

## Подтверждённая конфигурация владельца
EU4 1.37.5.0 Inca (491d) по скриншоту, все DLC по сообщению владельца, GEKS LITE 31.10.2024 Open Beta №77 включён по скриншоту. Повторно не запрашивать эти сведения. Следующий шаг — read-only inventory. Расширенный AD_inventory.py в чате собирает derived province IDs/areas/regions, base province history, trade nodes, USA mission grid, selected reform keys, hashes; 8 synthetic assertions passed, not yet tested on installed EU4. Не публиковать исходные игровые файлы. Предыдущий tools/inventory_eu4.py сохраняется как базовый вариант.
