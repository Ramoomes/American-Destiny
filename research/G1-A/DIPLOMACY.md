# F — Дипломатия, субъекты, партнёрства и кредит
G1-A / 25.12.2026 / открытые источники и статическое исследование, **не GAME PASS**. [Навигация](README.md) · [Матрица](FEASIBILITY_MATRIX.csv). Пин источников и ограничения в ENGINE_REFERENCE/FINAL_REPORT.

## Scopes и договор
Схема [new_diplomatic_actions](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/diplomatic_actions_new.cwt) содержит require_acceptance, is_visible/is_allowed, on_accept/on_decline, ai_acceptance.add_entry, ai_will_do. ROOT actor / FROM target указаны в CWT. Это *доказанная форма статического reference*, а не запускавшийся новый договор. Проверить точную category и engine AI score/decline semantics, повторное подтверждение средств/владения в actual on_accept. Нельзя просто считать предложение согласием. Нормальный target event — fallback и иногда проще.
### Pacto
Одна пара USA↔B, раздельный вид trade/strategic, initial accepted, active, revoked/expired, maintenance, cooldown. Любой expiry/war/annex/tag switch — явное cleanup bilateral effects; в одном scoped callback проверять обе страны ещё раз. Не симулировать независимое партнёрство вассалитетом. Dynamic flags @scope разрешены в схеме; глобальный event target нельзя использовать как произвольный словарь активных пар, его lifecycle и collision проверить. При неверном/отсутствующем ID — отказ. Vanilla rights/power/guarantees предпочтительны, только если действительно предоставлены. Защита от offer spam по стране/паре. 
### P1. Покупка или передача земли
Предварительные условия: конкретная принадлежащая продавцу провинция, отсутствие в момент исполнения войны/препятствия, согласие сторон, наличные. В on_accept: recheck owns, exists, paid/not executed, достаточность treasuries; одинаковый debit/credit; cede_province только в verified province scope, не выдавать за full core; дальнейший status/cores проверить. Отклонение/смена owner закрывают без перевода денег. Не превращать charter company в продажу любой провинции.
### P2. Один международный заём, до расширения
В [effects](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) add_loan принимает interest_modifier/fixed_interest, duration, estate_loan, но creditor-country поля не обнаружены. Поэтому не обещаем нативные индивидуальные ставки от США; исследуем бухгалтерскую абстракцию одного bilateral event. 
Стадии: offered → accepted/active → repaid OR defaulted/cancelled. Каждая unique generation ID/active flag; principal P, agreed interest I, maturity date, lender/borrower identity, saved consent. Инвариант: выдача lender delta=-P, borrower delta=+P; погашение borrower delta=−(P+I), lender delta=+(P+I), только доступные средства; суммарный cash Δ=0 от перевода, без скрытых выдач loans/negative treasury. Неплатёж не создаёт доход автоматически; один bounded реструктуризационный вариант либо дефолт. Обе стороны повторно проверяются при settlement. Один активный контракт, не self-loan, нет второго до завершения; max outstanding principal and minimum lender liquidity (числа после G1-B/M02). Упрощённое разрешение споров через добровольное событие, не бесплатный захват провинции. 
Сценарии: согласие/отказ, изменение treasury между запросом и исполнением, повтор, частичная оплата/дефолт, lender/borrower annex или tag changed, война, save/load, debt cap, AI accepts insolvency? Любой необоснованный cash delta/unclear identity → NO-GO→subsidy/vanilla loan. D018: кредитование исследовать обязательно, внедрять лишь если полезный короткий prototype. Никаких бесконечных дипломатических обязательств или глобальных AI изменений.


## Технические карточки (9)
### F01 · Новые дипломатические действия — PROTOTYPE REQUIRED
- **Поддержка:** new_diplomatic_actions schema поддерживает require_acceptance и actor ROOT/target FROM; native config требует G2.
- **Ванильный аналог:** Vanilla alliance/trade actions
- **Пути:** common/new_diplomatic_actions; common/opinion_modifiers; localisation; interface
- **Проверенные ключи / кандидаты:** category; is_visible; is_allowed; require_acceptance; on_accept; on_decline; ai_acceptance; ai_will_do
- **DLC:** Точный gate и UI category проверить
- **Минимальный пример / граница:** Минимум действие с require_acceptance = yes, условием USA; сначала подтвердить category.
- **Сложность:** Высокая. **Риск:** FROM/ROOT reversal, stale acceptance, global spam, ошибочный AI score.
- **Тест:** Пара A/B; accept/decline, insufficient funds, revoke/war/reload.
- **Рекомендация:** Одно двустороннее action с повторной проверкой effect. **Fallback:** Decision вызывает target event с opt-in.
- **Источники:** [DIP](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/diplomatic_actions_new.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt)

### F02 · Покупка/передача провинций — PROTOTYPE REQUIRED
- **Поддержка:** cede_province — province effect; charter company официально DLC, не все территории eligible.
- **Ванильный аналог:** Charter Companies, sell province
- **Пути:** events; common/new_diplomatic_actions; history/provinces; map/area
- **Проверенные ключи / кандидаты:** cede_province; owned_by; is_core; add_treasury; exists; save_event_target_as
- **DLC:** Dharma charter; custom transaction no DLC if syntax
- **Минимальный пример / граница:** Сначала consent seller, потом ownership+treasury recheck; test only synthetic area.
- **Сложность:** Высокая. **Риск:** Передача без согласия или неверного ID, деньги из воздуха, occupation/core.
- **Тест:** Отказ, смена владельца до accept, treasury недостаток, both balances.
- **Рекомендация:** Vanilla charter/sell where valid, bounded event agreement otherwise. **Fallback:** Торговые отношения и доступ без передачи территории.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [DIP](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/diplomatic_actions_new.cwt) · [DHARMA](https://store.steampowered.com/app/827240/)

### F03 · Торговые и стратегические партнёрства — PROTOTYPE REQUIRED
- **Поддержка:** Custom offers and opinion effects доступны; отдельный независимый persistent deal requires design.
- **Ванильный аналог:** Vanilla alliance, trade power, guarantees
- **Пути:** common/new_diplomatic_actions; opinion_modifiers; events
- **Проверенные ключи / кандидаты:** add_opinion; reverse_add_opinion; dynamic country flag @scope; receives_trade_steering_from
- **DLC:** WoN for some trade actions; base event fallback
- **Минимальный пример / граница:** Одна пара, reciprocal flags; при завершении очищать обе стороны.
- **Сложность:** Высокая. **Риск:** Тег сменился; множественные пары и cross-war; hidden vassalage.
- **Тест:** Первая/вторая пара, отказ, revoke, war, annex, tag switch, reload.
- **Рекомендация:** Один 2-party finite pact, trade vs strategic independently. **Fallback:** Обычные союзы/guarantees/transfer trade power.
- **Источники:** [DIP](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/diplomatic_actions_new.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [WON](https://store.steampowered.com/app/279620/)

### F04 · Trade protectorate, типы зависимых стран — PROTOTYPE REQUIRED
- **Поддержка:** Subject schema много свойств; конкретный trade protectorate и creation mechanism локально не доказаны.
- **Ванильный аналог:** Vanilla subject system / trade protectorate
- **Пути:** common/subject_types; subject_type_upgrades; new_diplomatic_actions
- **Проверенные ключи / кандидаты:** copy_from; is_voluntary; transfer_trade_power; joins_overlords_wars; takes_diplo_slot; create_vassal
- **DLC:** Проверить Domination/иные gate конкретного типа
- **Минимальный пример / граница:** Не выдумывать create_trade_protectorate; только подтверждённый local type.
- **Сложность:** Высокая. **Риск:** Скрытая бесплатная вассализация, AI war, LD, integration.
- **Тест:** Voluntary join/leave; transfer power; wars; religion; no annex if pact.
- **Рекомендация:** Партнёрство прежде subject; subject только при отдельной пользе. **Fallback:** Vanilla transfer trade power/торговая гарантия.
- **Источники:** [SUB](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/subject_types.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [DIP](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/diplomatic_actions_new.cwt)

### F05 · Права базирования и базы — LIMITED
- **Поддержка:** Vanilla fleet basing triggers есть; отдельная аренда порта и полный naval supply model не доказаны.
- **Ванильный аналог:** Vanilla fleet basing rights
- **Пути:** common/new_diplomatic_actions; diplomatic_actions; events
- **Проверенные ключи / кандидаты:** gives_fleet_basing_rights_to; receives_fleet_basing_rights_from; add_opinion
- **DLC:** Базовые права/точные условия проверить
- **Минимальный пример / граница:** Условие имеющихся прав вместо fake naval base.
- **Сложность:** Средняя. **Риск:** Basing не даёт ownership, colony range, permanent repair не гарантирован.
- **Тест:** Доступ, отзыв, война, supply range/repair/sailors.
- **Рекомендация:** Мирный наб. баз через actual vanilla rights; миссионный бонус только при активных. **Fallback:** Vanilla basing + trade pact.
- **Источники:** [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [DIP](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/diplomatic_actions_new.cwt)

### F06 · Международное кредитование — PROTOTYPE REQUIRED
- **Поддержка:** add_loan — внутренний займ страны; API creditor-specific не найдено в просмотренной schema. Можно ограниченное двустороннее перемещение денег.
- **Ванильный аналог:** Vanilla loan/estate loan/subsidy
- **Пути:** events; new_diplomatic_actions; scripted_effects; country vars/flags
- **Проверенные ключи / кандидаты:** add_treasury; check_variable; export_to_variable; add_loan; set_country_flag
- **DLC:** Нет для event fallback; native offer loan gate уточнить
- **Минимальный пример / граница:** В реальном принятии debit lender principal, credit borrower same amount, once; interest только из денег borrower.
- **Сложность:** Высокая. **Риск:** Cash duplication, negative treasury creates loans, default/annex/parallel.
- **Тест:** Conservation, refuse, revalidation, partial/no repayment, default, bankruptcy, tag switch, release.
- **Рекомендация:** Один fixed-principal contract G2; не обещать полноценный ledger. **Fallback:** Vanilla subsidy/loan; отказ от M06 если не окупается (D018).
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [DIP](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/diplomatic_actions_new.cwt)

### F07 · Хранение двусторонних обязательств — PROTOTYPE REQUIRED
- **Поддержка:** Dynamic flag @ROOT/FROM и country variable существуют; произвольный dictionary/array не доказаны.
- **Ванильный аналог:** Opinion timers and scoped targets
- **Пути:** common/scripted_effects; events; on_actions
- **Проверенные ключи / кандидаты:** set_country_flag; clr_country_flag; save_event_target_as; save_global_event_target_as; clear_global_event_target
- **DLC:** Нет
- **Минимальный пример / граница:** Один slot, явный debtor identity и unique contract state; не один global event target на все пары.
- **Сложность:** Высокая. **Риск:** Повторное использование tag, ghost flags после аннексии, параллельные договоры.
- **Тест:** Tag switch/annex/release, multiple contracts, stale event, one-sided cleanup.
- **Рекомендация:** Ограниченный lifespan, explicit exit, no global loops; hard cap. **Fallback:** Fixed single pair timed modifier/event.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [ACT](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/on_actions.cwt)

### F08 · Шпионаж — LIMITED
- **Поддержка:** Скриптовые spy network/opinion effects; native hardcoded actions only through supported hooks; новых универсальных операций не доказано.
- **Ванильный аналог:** Vanilla spy network
- **Пути:** common/new_diplomatic_actions; diplomatic_actions; missions; events
- **Проверенные ключи / кандидаты:** add_spy_network_in; require_acceptance; is_allowed; add_opinion
- **DLC:** Mare Nostrum/другие espionage effects проверять
- **Минимальный пример / граница:** Сначала бонус spy network construction в vanilla modifier.
- **Сложность:** Средняя. **Риск:** Скрипт не влияет на реальное hardcoded action; free spam/AI cost.
- **Тест:** Неверная цель, cost, cooldown, no DLC, retaliation.
- **Рекомендация:** Опционально 1 event; не изменять весь espionage UI. **Fallback:** Миссионный bonus/vanilla spy action.
- **Источники:** [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt) · [DIP](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/diplomatic_actions_new.cwt) · [M](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt)

### F09 · AI acceptance / оценки предложений — PROTOTYPE REQUIRED
- **Поддержка:** ai_acceptance.add_entry/limit и arithmetic указаны в schema; semantics of sign/propose frequency не проверены.
- **Ванильный аналог:** Native diplomacy
- **Пути:** common/new_diplomatic_actions; localisation
- **Проверенные ключи / кандидаты:** ai_acceptance; add_entry; set_variable; change_variable; ai_will_do; limit
- **DLC:** Не установлено
- **Минимальный пример / граница:** Начать с одного статического acceptance case и двух явных отказов; no forced accept.
- **Сложность:** Средняя. **Риск:** AI spam, score wrong sign, negative funds, performance.
- **Тест:** Тест AI positive and negative, player consent, wrong tag, 1444 observer.
- **Рекомендация:** Fail closed при недостающем условии; bounded cooldown/receiver scope. **Fallback:** Player-initiated scripted target event, AI option conservative.
- **Источники:** [DIP](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/diplomatic_actions_new.cwt) · [T](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt) · [E](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt)
