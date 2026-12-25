# G2-Static generator receipt
2026-12-25. Same pure JS compile/selfTest functions executed in tool isolate before writing. No Node CLI, EU4 or CWTools runtime was executed.

- PASS: deterministic generation
- PASS: reward guard per mission
- PASS: RU/EN coverage
- PASS: duplicate id rejected
- PASS: duplicate position rejected
- PASS: unknown prerequisite rejected
- PASS: cycle rejected
- PASS: unsupported trigger rejected
- PASS: excess reward rejected
- PASS: invalid localization rejected

6 missions, 2 series, 12 mission localisation keys per language. Static constraints only; no engine proof. `ai = no` is intentionally restricted to test candidate, not release behavior. All rewards provisional.
