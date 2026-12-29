# EU4 catalogue utilities

Python 3.10+ (standard library for search). No network calls, asset copies, database, or credentials.

Download the three CSV catalogues from your authorised local EU4 reference library into one directory. See the project guide `docs/EU4_ASSET_LIBRARY.md`. Neither the CSVs nor the original art are included.

```sh
python tools/eu4-assets/asset_find.py --catalog /path/to/reference --kind sprite GFX_button_150_24
python tools/eu4-assets/asset_find.py --catalog /path/to/reference --kind gui --category buttons confirm
python tools/eu4-assets/asset_find.py --catalog /path/to/reference --kind asset gfx/interface/buttons/button_150_24_animated.dds
python tools/eu4-assets/asset_find.py --catalog /path/to/reference --category government --limit 10 --json
python -m unittest discover -s tools/eu4-assets/tests -v
```

Set EU4_ASSET_ROOT instead of repeating --catalog. --source matches the exact base or DLC source, not a runtime override order. Use --json to obtain the complete returned records and references; text output is intentionally concise. Empty and unresolved results are not proof that an asset doesn't exist; inspect the actual active game/DLC source. The catalogues are aid to discovery, not an EU4 script parser or engine test.
