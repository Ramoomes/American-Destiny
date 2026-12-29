# American Destiny · G14 Functional Complete Candidate

[Отчёт](../docs/g14/REPORT.md) · [профили](../docs/g14/COMPONENT_MATRIX.csv) · [приёмка](../docs/g14/ENGINE_ACCEPTANCE_MATRIX.csv)

Новая партия EU4 1.37.5 Inca. Python 3.11+ без -O. Запуск из корня этой ветки. Для тестов также нужен openpyxl, для торгового адаптера Node.js. Сборка использует четыре проверяемых архива G13 и локальные определения игры. Авторский код и таблицы остаются в Git, оригиналы игры и производная сборка остаются у владельца.

Примеры PowerShell для будущей общей приёмки. Задайте переменные для установленной игры и нового каталога вне игры, репозитория и активного профиля.

~~~powershell
python -B g14/build.py American_Destiny_2.4_IP1_EN_Safe "$game" "$stage/safe"
python -B g14/build.py American_Destiny_2.4_IP1_RU_GEKS_Experimental "$game" "$stage/combined" --combined
python -B g14/build.py American_Destiny_2.4_IP1_EN_Experimental "$game" "$stage/control" --layers war
python -B g14/build.py American_Destiny_2.4_IP1_EN_Experimental "$game" "$stage/buttons" --combined --layers gui province
~~~

Если метаданных версии нет, добавлять --confirmed-version 1.37.5 только после её проверки. Несовпадение установленной версии блокирует сборку. Для отдельного GUI достаточно --layers civic gui либо --layers civic war province. Неподдержанный хост блокирует лишь выбранный опыт. Убрать соответствующий ключ и пересобрать в новом каталоге. В комбинированном режиме GUI по умолчанию отключены.

В пустой каталог mod тестового профиля перенести папку american_destiny_g14 и соседний american_destiny_g14.mod одной парой. Сохранить receipt.json отдельно. Для RU нужен совместимый GEKS LITE и английский язык игры. Включить одну версию AD. Откатить отключением и удалением только этой пары. Ранее существовавшие файлы сохранить. Старые партии не мигрировать. Для смены профиля начать чистую кампанию. Test.cmd из G13 устанавливает только G13.

Автономная проверка из корня репозитория обновляет производные CSV и tests.json в docs/g14. Игра не запускается.

~~~sh
python -B g14/check14.py
python -B g14/policy_test.py
node tools/patch_trade_t1.mjs --self-test
~~~

Отдельный опыт T1 создаёт новый файл в заранее подготовленной отдельной папке мода с собственным дескриптором. Вводом служит настоящий файл, прошедший проверку SHA. Никакой записи в каталог игры. Откат через отключение этого мода.

~~~powershell
node tools/patch_trade_t1.mjs "$game/common/tradenodes/00_tradenodes.txt" "$trade/common/tradenodes/00_tradenodes.txt"
~~~
