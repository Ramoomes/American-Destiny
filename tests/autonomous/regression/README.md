# American Destiny v2.2: integrity & collision checks

Python 3.10+, standard library. Read-only; no installer, subprocess, EU4, Internet, extraction or publication. Use the repository-level unified runner; component commands:

```
python regression/check.py --root REPOSITORY --json out/release.json
python regression/check.py --root PACKAGE/american_destiny_v22 --vanilla EU4_DATA --geks GEKS_DATA --json out/overlap.json
python regression/check.py --root USER_MOD/american_destiny_v22 --state DIAGNOSTIC_SESSION/state.json --json out/installed.json
python -m unittest discover -s regression -p 'test*.py' -v
```

**Release vs installation:** The v2.2 four-edition checksum list in the source tree is compared to independent fixed SHA-256 pins in `package.py` from [build revision bcb3527](https://github.com/Ramoomes/American-Destiny/blob/bcb3527ef2358c0d8bd70ccaeda1515e5710cfd9/v22/SHA256SUMS). Then each actual ZIP is hashed and checked for CRC, required files, path portability/duplicates and traversal. The Helper ZIP is additionally pinned to bf8ae891 (Git blob 258387aa2de108d29a18c29496ae8d1ed37d9855): SHA-256, CRC, member set, manifest and all five member digests independently observed and compared to source. This does not approve running the Helper on an owner machine. The checks are specifically for the immutable v2.2 baseline. A future release requires a separately reviewed and versioned pin set. Do not change the historical pins just to obtain a pass.

An installation can differ from the archive intentionally. The installer incorporates locally adapted copies of selected mission/decision files; `--no-art` changes the installation too. To verify an installed copy, pass Helper's complete, unrestored, **separately retained** `state.json` (its `files` mapping contains full digests for the installed `american_destiny_v22` directory AND its sibling launcher descriptor). Mod-member scope only: missing, changed or extra files fail; unrelated mods are not read. A receipt stored alongside a copy is not proof of authenticity if both were modified; a lone diagnostic report containing only a Boolean cannot reconstruct that receipt. The check never locates, launches, or alters the owner's installation.

**Reference mode:** Provide only independently available/licensed data. Vanilla must present a 1.37.5 version file / structured launcher version together with mission and event data. GEKS must identify GEKS LITE in its descriptor and have localisation data. No downloads. Missing inputs give BLOCKED, never compatibility success. Even with valid inputs, file and identifier comparisons are not a proof of installed DLC completeness, GUI rendering, actual reference authenticity, or engine load order. No game/GEKS files are redistributed.

Case-folded file paths within relevant content directories are checked for collisions; byte-identical same-path overlays do not fail. Different overlapping bytes produce a review gate (not a claim of runtime breakage). Optional `--allow ALLOW.json` accepts reviewed exact digest pairs ONLY:

```json
[{"reference":"vanilla","path":"missions/USA_Missions.txt","reference_sha256":"<64 lowercase hex>","mod_sha256":"<64 lowercase hex>"}]
```

Cross-file ID namespaces supported: scripted effects/triggers, event/static modifiers, governments/reforms, estates, disasters, buildings, event IDs, country decisions, mission series, sprite definitions and language-scoped localisation keys. Full mission IDs are checked separately in the script checker. Same-name keys in different namespaces and localisations of different languages are not conflicts. Broad literal `replace_path` requires review. Archives of DLC, semantic merging and runtime scope are explicitly outside this group's coverage.

**Controlled proofs:** Tests use no proprietary content. Installation: correct receipt → changed byte or extra file → restore → pass. ZIP: correct → damaged stored payload (CRC) → restored. Release manifest: pinned → digest modified → pinned restored. Identifiers: deduplicated → true top-level duplicate (not comments, quoted or nested occurrence) → repaired. Compatibility: equal bytes → unreviewed path shadow → exact exception → edit after exception → matching restored; same localisation key/different scope → collision → repaired. Empty and wrong-version comparison data remain BLOCKED. Exit code 1 denotes at least one FAIL; blocked / unsupported / not-tested are distinct report records and must not be presented as a success claim. All fixture corruption occurs in a temporary directory.

**Optional historical log intake:** `--diagnostics /path/to/AD22_Diagnostics_*.zip` reads only bounded, unique `report.json` and `error.log` members for the same Helper session with a matching edition, game version and complete installation. It does not copy raw lines, usernames, saves or screenshots. A known failure signature records category and relative log-line number only. No signature is NOT TESTED, never proof that a defect disappeared. A positive integrity field confirms only the recorded claim at collection time, not the current installation nor provenance of the archive. Unknown/absent data stays BLOCKED. Do not publish the original diagnostic ZIP to the public project.

**Optional actual-release regression proof (pinned v2.2 only):** `python regression/verify_real_archive.py --root PINNED_REPO --json out/installed_mock_real_archive.json`. This executes only the independently SHA-pinned original Helper + archived Safe installation script and only against a deliberately synthetic game/installation fixture in a temporary directory. It verifies wrong-hash rejection, three exact adaptation results, original mock input preservation, receipt validation against the installed 129 files (92 DDS), a byte mutation in the real packaged mission, restoration, and rollback of both original synthetic files. It never launches EU4, Steam or uses actual user data. Keep this separate from the strictly read-only default checks.
