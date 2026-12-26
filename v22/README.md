# American Destiny 2.2 · EU4 1.37.5
Рекомендуется Test Helper и чистая не-Ironman кампания. Для ручной установки распакуйте ОДИН архив. В папке с install.py откройте PowerShell и укажите свой путь Steam.

    py -3 install.py "E:\SteamLibrary\steamapps\common\Europa Universalis IV" "$([Environment]::GetFolderPath('MyDocuments'))\Paradox Interactive\Europa Universalis IV\mod"

Для диагностики добавьте --no-art. Не устанавливайте поверх прежней пары. При закрытых игре и лаунчере уберите american_destiny_v22 и american_destiny_v22.mod из каталога mod, чтобы отменить ручную установку. Включите в новом наборе только AD 2.2 и для русского варианта GEKS LITE. Язык English. Не публикуйте полученные при установке копии файлов игры.

English. Extract one edition, run python install.py GAME_DIRECTORY USER_MOD_DIRECTORY with Python 3.10+. Use a new non-Ironman English campaign, only this mod and for RU only GEKS LITE. Remove american_destiny_v22 and american_destiny_v22.mod from the user mod folder to uninstall. Use --no-art for diagnosis. Never mix editions. Safe excludes land deals and export credit. --reforms is optional and untested. The disaster and secession experiments are not included.

Сборка из корня репозитория — python v22/check.py и python v22/check.py --safe. Требуются сохранённые исходники v2 и v21. Архив Artwork.zip распаковывается автоматически. Мастера хранятся отдельно. Привязки используют v22/visual.csv для миссий и событий. Справка по остальным системам в v21/README.md. Полная замена дерева зависит от локальных копий, которые создаёт установщик. Проверка в игре обязательна.
