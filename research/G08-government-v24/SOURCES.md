# Источники G08
Дата чтения: 27.12.2026. PDX = первичный официальный патч/manual; SCHEMA = опубликованная реализация статического справочника; CODE = фактически читанный исходник мода; AUTHOR = официальная страница/дневник авторов, не код. Внешние ресурсы приведены только ссылками, без копирования файлов. Лицензия CWT MIT; Paradox manuals/vanilla — авторские материалы, не распространять. Для модов без явной лицензии разрешение на повторное использование не установлено; даже MIT инструмент не даёт прав на игровые файлы.

## S01
PDX, 24.10.2023, 1.36 custom GUI: [developer diary](https://store.steampowered.com/news/posts/?appids=236850&enddate=1698763187&feed=all). Поддерживаемые scripted элементы, parent/root scopes, пример выбора mission branch. Ограничение непосредственных детей относится к 1.36.
## S02
PDX, май 2024, 1.37 Inca: [release + modding dev diary, читаемый архив](https://store.steampowered.com/news/posts/?appids=236850&enddate=1719587715&feed=steam_community_announcements), [release permalink](https://store.steampowered.com/news/app/236850/view/4207001628994920121). В архиве блоки Usermodding и дневник в конце: вложенность, custom_window, frame_variable, новые разрешённые parents, state edict hooks. Закрепляет free patch API; не доказывает пользовательские моды на 1.37.5.
## S03
SCHEMA, pinned CWT a85622d368bbb7afca938ed70fdd5eda44aec769: [common/custom_gui.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/custom_gui.cwt). Типы и поля, matching GUI controls, potential/trigger/tooltip/frame/frame_variable. Данные схемы могут отличаться от реального движка.
## S04
PDX 14.03.2023 1.35 [Government mechanics dev diary](https://store.steampowered.com/news/posts/?appids=236850&enddate=1680012082&feed=steam_community_announcements). Много механизмов, scroll, национальные примеры. Наличие общего контейнера не гарантирует DLC-национальный контент.
## S05
SCHEMA [governments_and_reforms.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/governments_and_reforms.cwt). Reforms, tiers, powers/interactions, government_abilities, factions и has_parliament.
## S06
SCHEMA [effects.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/effects.cwt), [triggers.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/triggers.cwt), [modifiers.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/modifiers.cwt). Scope, variable/flag/power/issue/culture primitives; не исполняемый движок.
## S07
SCHEMA [parliaments.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/parliaments.cwt). Issues, bribes, effect vs on_issue_taken, durations.
## S08
PDX: [Common Sense manual p.8](https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/338163/manuals/EUIV_Common_Sense_Manual_EN.pdf#page=8), [1.37.5 announcement](https://store.steampowered.com/news/posts/?appids=236850&enddate=1727785077&feed=steam_community_announcements). Parliament provincial seats; начиная с 1.37.5 Common Sense/Art of War/Rights of Man/Digital Extreme Upgrade встроены. [Paradox post-release clarification 17.10.2024](https://steamcommunity.com/app/236850/discussions/0/4693405608845740447/): включение 4 DLC и отсутствие отдельной активации. Исторический manual не означает необходимость отдельно покупать Common Sense.
## S09
PDX: [Res Publica manual p.6](https://cdn.akamai.steamstatic.com/steam/apps/279623/manuals/PDXxx05EU_EUIV_Res%20Publica_Manual.pdf#page=6), [DLC description](https://store.steampowered.com/app/279623/Expansion_Europa_Universalis_IV_Res_Publica/). Merchant faction influence/boost, Dutch Statists/Orangists; различать.
## S10
SCHEMA [00_small_types_consolidated.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/00_small_types_consolidated.cwt). Factions definitions; exact engine semantics untested.
## S11
PDX [1.30 era patch news](https://store.steampowered.com/oldnews/?appgroupname=Europa+Universalis+IV&appids=236850&enddate=1596265200&feed=steam_community_announcements&l=hungarian). General government reforms in base, distinctions national DLC. Historical version, check 1.37.5.
## S12
SCHEMA [estates.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/estates.cwt). Estate references, privileges/agendas lifecycle.
## S13
PDX [Dharma manual p.9](https://forumcontent.paradoxplaza.com/public/387428/PDX_EUIV_Dharma_Manual_ENG.pdf#page=9), [p.16](https://forumcontent.paradoxplaza.com/public/387428/PDX_EUIV_Dharma_Manual_ENG.pdf#page=16). Estates base, Mughal cultural assimilation case. Sources not native population.
## S14
SCHEMA [disasters.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/disasters.cwt). Progress and lifecycle; compare AD lab.
## S15
PDX [Mandate of Heaven state edicts](https://store.steampowered.com/news/posts/?appids=236850&enddate=1488886825&feed=steam_community_announcements). Native state-edict local effects and upkeep. S02 for new effects; spelling discrepancy retains unresolved status.
## S16
PDX [Golden Century manual p.5](https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/960920/manuals/EUIV_Golden_Century_Manual_ENG.pdf#page=5), SCHEMA [holy_order.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/holy_order.cwt). Orders defined with costs and ownership conditions.
## S17
PDX [Dharma](https://store.steampowered.com/app/827240/), SCHEMA [trade_consolidated.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/trade_consolidated.cwt). Trade company investments rather than general domestic finance.
## S18
PDX [Wealth of Nations manual p.15](https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/279620/manuals/EUIV_Wealth%20of%20Nations_Manual_EN.pdf#page=15): Reformed fervor and conditional religious action.
## S19
SCHEMA [religions_and_related.cwt](https://github.com/cwtools/cwtools-eu4-config/blob/a85622d368bbb7afca938ed70fdd5eda44aec769/common/religions_and_related.cwt). Religion flags, allowed aspects. [American Dream official](https://www.paradoxinteractive.com/games/europa-universalis-iv/add-ons/europa-universalis-iv-american-dream) 50+ events USA; [Digital Extreme Edition Upgrade Pack](https://store.steampowered.com/app/625171/) включает American Dream. Сверить фактическую загрузку и пересечение событий в 1.37.5, не считать отдельной покупкой.
## S20
PDX [Conquest of Paradise](https://store.steampowered.com/app/241369/), [Leviathan manual p.14 free Majapahit](https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/1416420/manuals/EUIV_Leviathan_Manual_ENG.pdf#page=14), [Leviathan manual p.15](https://shared.steamstatic.com/store_item_assets/steam/apps/1416420/manuals/EUIV_Leviathan_Manual_ENG.pdf#page=15). Tribal migration ≠ population flows.
## S21
AUTHOR [GEKS LITE Workshop](https://steamcommunity.com/workshop/filedetails/?id=266053242); historical description of translation version, not evidence for precise installation. Use project's historical preflight where applicable; full GEKS runtime absent.

## Other mods and extension sources
See [MODS_HARMONY](MODS_HARMONY.md): Anbennar immutable blob, MEIOU pinned commit, Europa Expanded author diary, Extended Timeline author page + Paradox official spotlight, Government Mechanics Expanded, Land of the Free, Proper 2K UI Enhanced, Harmony and CWT developer documentation. Timestamps and scope in that file. No assets from other mods included.

