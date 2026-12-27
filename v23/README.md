# American Destiny 2.3 · Historical Immersion · EU4 1.37.5
**Release candidate.** Engine/visual/GEKS acceptance remains open unless a dated receipt from the real game says otherwise.

## Installation / Установка
Распаковать ровно один ZIP (Safe рекомендован первым), отдельно от папки игры. Python 3.10+. PowerShell, из распакованной папки:

    py -3 install.py "D:\SteamLibrary\steamapps\common\Europa Universalis IV" "$([Environment]::GetFolderPath('MyDocuments'))\Paradox Interactive\Europa Universalis IV\mod"

Пути заменить на фактические. Установщик проверяет SHA-256 исходных файлов, затем создаёт отдельную пару american_destiny_v23 и american_destiny_v23.mod. Не включать прежние версии вместе с v2.3. Новая кампания, English, non-Ironman; для RU дополнительно GEKS LITE. В случае проблемы с графикой --no-art на чистой установке. --reforms только Experimental; это прежний эксперимент, не полноценный парламент. Для отката при закрытых игре и лаунчере переместить только пару v23 из mod; вернуть прежний набор и сохранение. Не публиковать локально скопированные игровые файлы.

Extract ONE ZIP; run python install.py GAME_DIR USER_MOD_DIR. Use fresh English non-Ironman campaign, RU additionally needs GEKS LITE. Do not combine with older AD versions. Source manifest is verified before writing. --no-art is diagnostic; --reforms is Experimental-only. Remove just the v23 folder and launcher descriptor to uninstall. Game originals are not altered.
