# American Destiny 2.4 · Government Overhaul · EU4 1.37.5
**Development checkpoint only.** Engine/visual/GEKS acceptance remains open unless a dated receipt from the real game says otherwise.

## Installation / Установка
Распаковать ровно один ZIP (Safe рекомендован первым), отдельно от папки игры. Python 3.10+. PowerShell, из распакованной папки:

    py -3 install.py "D:\SteamLibrary\steamapps\common\Europa Universalis IV" "$([Environment]::GetFolderPath('MyDocuments'))\Paradox Interactive\Europa Universalis IV\mod"

Пути заменить на фактические. Установщик проверяет SHA-256 исходных файлов, затем создаёт отдельную пару american_destiny_v24 и american_destiny_v24.mod. Не включать прежние версии вместе с v2.4. Новая кампания, English, non-Ironman; для RU дополнительно GEKS LITE. В случае проблемы с графикой --no-art на чистой установке. --reforms только Experimental; это прежний эксперимент, не полноценный парламент. Для отката при закрытых игре и лаунчере переместить только пару v24 из mod; вернуть прежний набор и сохранение. Не публиковать локально скопированные игровые файлы.

Extract ONE ZIP; run python install.py GAME_DIR USER_MOD_DIR. Use fresh English non-Ironman campaign, RU additionally needs GEKS LITE. Do not combine with older AD versions. Source manifest is verified before writing. --no-art is diagnostic; --reforms is Experimental-only. Remove just the v24 folder and launcher descriptor to uninstall. Game originals are not altered.

## G09
After the Federal Act, open the Congressional Record in national decisions. Select an item to see the terms. Only available actions can spend money. Close and reopen for another matter. The prototype government window is excluded. Do not use a campaign you wish to keep.

После Федерального акта выберите «Открыть журнал Конгресса» в государственных решениях. Внутри выберите вопрос и ознакомьтесь с условиями. Платные действия появляются при выполнении условий. Для следующего вопроса откройте журнал снова. Отдельное окно правительства в сборку не входит. Используйте новую тестовую кампанию.
