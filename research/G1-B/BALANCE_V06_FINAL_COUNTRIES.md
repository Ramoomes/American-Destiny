# G1-B v0.6 — последние семь стран и матрица покрытия
Дата доступа: 2026-12-25. Добавлено 62 числовых строк (SCO: 13; BRA: 11; ITA: 6; MLO: 7; GEN: 6; LAN: 13; NAP: 6). Всего 532 числовых записей и одна структурная запись MGE. Не полный инвентарь и не подтверждение локальной версии.
## Источники
- SCO: https://eu4cn.win/?p=2560 — 1.33 outdated; Rule Britannia.
- BRA: https://eu4cn.win/?p=23357 — 1.35 outdated; Emperor or Domination.
- ITA: https://eu4cn.win/?p=22418 — 1.37 Winds of Change.
- MLO: https://eu4cn.win/?p=16964 — 1.36 outdated; Emperor.
- GEN: https://eu4cn.win/?p=2547 — 1.37; Emperor branch where indicated.
- LAN: https://eu4cn.win/?p=16491 — 1.36 outdated; Emperor.
- NAP: https://eu4cn.win/?p=16962 — 1.33 outdated; Emperor.
- Paradox release note 1.32.1, поправка Ayrshire base production: https://devtrackers.gg/europa-universalis/p/6b2ab009-eu4-1-32-1-songhai-is-now-live-checksum-78cb-not-for-problem-reports .
- Италия: официальный дневник 1.37 https://devtrackers.gg/europa-universalis/p/34c2c79e-eu4-dev-diary-venice-the-netherlands-and-italy ; подтверждает концепцию выбора торговой ветви и наращиваемые эффекты; не финальные числовые данные. 
- 1.30.1 https://steamdb.info/patchnotes/5096759/ : Signoria (старт Florence/Bologna/Pisa); Ambrosian Republic disaster и Sforza chain: https://store.steampowered.com/news/posts/?appids=236850&enddate=1594726067&feed=steam_community_announcements . Структурные прецеденты, точные современные числовые эффекты не извлечены. 1.37.3 https://steamdb.info/patchnotes/15577293/ подтверждает Venetian Government для Italy при формировании Venice; не переносить на произвольное формирование.
- Использованы собственные краткие описания чисел/фактов; исходники игры не копировались. Лицензии на чужой код/графику не проверены.
## Применение к USA
1. ITA Industrial Triangle: +25% местного выпуска и -25% местной стоимости развития после 30 мануфактур, 8 реформ и развитых городов с инфраструктурой. Прецедент для связанного промышленного района, не национальный бонус. Для USA выбрать реальные центры, товар/ID после G1-A; сравнить эффект на долю производства в экономике.
2. LAN Medici Bank Ledgers: постоянные -0.5 п.п. процентной ставки и -20% state maintenance после финансовой дисциплины; отдельный этап финансирования, не бесконечный кредит. Arno: +50% местной production efficiency, +50% tax и +25% local trade power после вложений. Различать production efficiency (доход от производства) и goods produced (объём и торговая стоимость).
3. SCO Education Act: -5% tech/idea cost 20 лет за 3 университета, а College of Justice требует 20 innovativeness. Хороший аналог научных и правовых учреждений, не постоянная универсальная скидка. Darien reward относится к альтернативному успеху исторически провальной экспедиции; не делать исторический успех неизбежным.
4. GEN Our Sea: постоянные +5% naval morale/-5% maintenance/+0.5 tradition за морское лидерство и 6 торговых узлов. Смысл — сеть торговли, а не обязательная прямая аннексия. ITA Future of Trade: 30 CoT, 80% трёх узлов и 300 дохода от торговли; затем исключающий выбор маршрута. Для USA две океанские ветви не обязаны быть взаимоисключающими, но сильнейшие награды должны входить в единый бюджет; это предложение, не решение владельца.
5. BRA: +5% admin efficiency при 100 провинциях, а +10% governing capacity условно привязано к столице и прусской реформе. Berlin Palace показывает эффект, исчезающий при потере контроля; не считать применимость национальных эффектов province scope подтвержденной. NAP: развитие регионов даёт one-time reform progress; правительственные альтернативы не суммируются.
## Матрица
[BALANCE_COVERAGE.csv](BALANCE_COVERAGE.csv) — 29 тегов, включая USA. Общие деревья ENG/GBR, CAS/SPA, MOS/RUS учитываются как покрытие обоих соответствующих тегов, но не удваивают физические записи каталога. MGE наследует идеи. Нет числовой выборки миссий: MGE, PRU. Нет числовой выборки реформ/механик: USA, FRA, SPA, POR, HAB, POL, TUR, QNG, MOS, RUS, SWE, DAN, NOR, BUR, SCO, BOH, BRA, ITA, MLO, GEN, LAN, NAP. Вся таблица имеет статус public sample, не full inventory. События и решения представлены выборочно. Даже для страны с ненулевым числом реформ их полный набор неизвестен.
## Порядок следующей работы
v0.7: закрыть пробелы реформ (с приоритетом USA, GBR уже частично, HAB, TUR, NED уже частично, MNG/QNG, итальянские республики), числовые миссии PRU/MGE при наличии отдельного дерева; проверить наследование/совместные деревья. Затем ревизия сомнительных ранних строк, таблица сопоставимых сценариев одной версии, историческая точечная сверка. Не копировать все эффекты, не утверждать числовые награды USA. Отдельный локальный чек-лист G1-A/G2 сохраняется. D018 не меняется; G1-B В работе, G1-A не изменён.
