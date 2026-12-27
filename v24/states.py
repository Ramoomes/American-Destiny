"""Read-only federal register. All writes remain in the original v2.3 decisions."""
from pathlib import Path
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ENTRY = 4500
PICTURE = 'ad_23_local_meeting_eventPicture'
# The index is navigation only. It never defines membership, borders or route quorums.
INDEX = (
    ('Atlantic states', 'Атлантика', (
        ('New England', 'Новая Англия', ('me nh vt', 'ma ct ri')),
        ('Mid-Atlantic', 'Средняя Атлантика', ('ny nj pa', 'de md dc')),
        ('South Atlantic', 'Южная Атлантика', ('va wv nc', 'sc ga fl')),
    )),
    ('Interior and Gulf', 'Центр и побережье Залива', (
        ('Great Lakes', 'Великие озёра', ('mn wi mi', 'il in oh')),
        ('Mississippi and Gulf', 'Миссисипи и Залив', ('ky tn mo', 'ar la', 'ms al')),
        ('Great Plains', 'Великие равнины', ('nd sd ne', 'ia ks', 'ok tx')),
    )),
    ('West and Pacific', 'Запад и Тихий океан', (
        ('Northern Rockies', 'Север Скалистых гор', ('mt id wy', 'ut co')),
        ('Southwest', 'Юго-запад', ('nv az nm',)),
        ('Pacific', 'Тихий океан', ('ca or wa', 'ak hi')),
    )),
)


def _inputs():
    def rows(path):
        return [s.split('|') for s in (ROOT / path).read_text(encoding='utf8').splitlines()]

    states = json.loads((ROOT / 'data/state-anchors-v03.json').read_text(encoding='utf8'))['states']
    anchors = {x['postal'].lower(): tuple(map(str, x['anchor_ids'])) for x in states}
    names = {x['postal'].lower(): (x['name'], x['name_ru']) for x in states}
    names['dc'] = ('Federal District', 'Федеральный округ')
    projects = {s.lower(): (en, ru) for s, _, en, ru in rows('data/ad_projects.psv')[1:]}
    corridors = {k: (codes.split(), en, ru) for k, codes, _, en, ru, *_ in rows('v21/corridors.tsv')}
    keys = [s for _, _, areas in INDEX for _, _, groups in areas for group in groups for s in group.split()]
    if len(keys) != 51 or set(keys) != names.keys() or names.keys() != projects.keys():
        raise ValueError('Expected each of the 50 states and DC exactly once')
    # Draft geography must exactly match the four frozen deliveries. Stop on drift.
    for lang in ('EN', 'RU_GEKS'):
        for edition in ('Safe', 'Experimental'):
            stem = f'American_Destiny_2.3_{lang}_{edition}'
            with zipfile.ZipFile(ROOT / 'dist' / (stem + '.zip')) as z:
                source = z.read(stem + '/american_destiny_v23/common/scripted_triggers/ad_21_states.txt').decode('utf-8-sig')
            shipped = {s: tuple(re.findall(r'owns_core_province\s*=\s*(\d+)', body))
                       for s, body in re.findall(r'ad_21_member_(\w+) = \{ has_country_flag = ad_v2_integrated_\1 ([^}]+)\}', source)}
            pairs = {k: re.findall(r'ad_21_member_(\w+) = yes', body)
                     for k, body in re.findall(r'^ad_21_pair_(\w+) = (.*)$', source, re.M)}
            if shipped != anchors or pairs != {k: v[0] for k, v in corridors.items()}:
                raise ValueError(f'{stem}: state list, integration, anchors or corridor mismatch')
    return anchors, names, projects, corridors


def generate():
    anchors, names, projects, corridors = _inputs()
    loc, pages = {}, {}

    def put(key, en, ru):
        key = 'ad_24_reg_' + str(key)
        if loc.setdefault(key, (en, ru)) != (en, ru):
            raise ValueError(f'Duplicate register text: {key}')
        return key

    def page(n, title, desc, options):
        if n in pages or not ENTRY <= n < ENTRY + 200 or not 1 <= len(options) <= 4:
            raise ValueError(f'Invalid register page {n}')
        lines = ['country_event = {', f'    id = american_destiny.{n}', f'    picture = {PICTURE}',
                 f'    title = {title}', f'    desc = {desc}', '    is_triggered_only = yes',
                 '    trigger = { tag = USA ai = no }']
        for key, condition, target in options:
            test = ' trigger = { ' + condition + ' }' if condition else ''
            link = f' country_event = {{ id = american_destiny.{target} }}' if target else ''
            lines.append(f'    option = {{ name = {key}{test}{link} }}')
        pages[n] = '\n'.join(lines + ['}', ''])

    def menu(n, title, desc, links):
        page(n, title, desc, [(k, '', target) for k, target in links] +
             [(put('close', 'Close the register', 'Закрыть справочник'), '', None)])

    def branch(key, en, ru, cond, target=None):
        return put(key, en, ru), cond, target

    titles = {s: put(s, *nm) for s, nm in names.items()}
    records = {s: ENTRY + 50 + i for i, s in enumerate(names)}
    routes = {k: ENTRY + 160 + i for i, k in enumerate(corridors)}
    # One-way links. A state is at most four selections from the index.
    root = []
    group_id = ENTRY + 20
    for i, (en, ru, areas) in enumerate(INDEX):
        region = ENTRY + i + 1
        region_title = put(region, en, ru)
        root.append((region_title, region))
        links = []
        for j, (a, b, groups) in enumerate(areas):
            area = ENTRY + 4 + 3 * i + j
            title = put(area, a, b)
            links.append((title, area))
            choices = []
            for group in groups:
                ids = group.split()
                if len(groups) == 1:
                    choices.extend((titles[s], records[s]) for s in ids)
                    continue
                codes = ' / '.join(s.upper() for s in ids)
                label = put(group_id, codes, codes)
                choices.append((label, group_id))
                menu(group_id, title, put('pick', 'Select a file to inspect.', 'Выберите дело для просмотра.'),
                     [(titles[s], records[s]) for s in ids])
                group_id += 1
            directory = ['. '.join(', '.join(s.upper() + ' — ' + names[s][lng] for s in group.split())
                                   for group in groups) + '.' for lng in (0, 1)]
            menu(area, title, put('list_' + str(area), *directory), choices)
        menu(region, region_title, put('region', 'Select an area. The Federal District is in the Mid-Atlantic.',
                                       'Выберите район. Федеральный округ находится в разделе Средней Атлантики.'), links)
    menu(ENTRY, put('title', 'Federal register', 'Федеральный реестр'),
         put('index', 'Inspect the records of fifty states and the Federal District. These files do not issue grants or register territory.',
             'Здесь собраны дела пятидесяти штатов и федерального округа. Просмотр не меняет реестр и не расходует средства.'), root)

    for s, ids in anchors.items():
        registered = 'has_country_flag = ad_v09_anchor_' + s
        integrated = 'has_country_flag = ad_v2_integrated_' + s
        spent = 'has_country_flag = ad_project_' + s + '_done'
        en, ru = projects[s]
        record = records[s]
        land = record + 51
        page(record, titles[s], put('file_' + s,
            f'Local project — {en}. Registration is recorded separately from integration. A one-time hearing may end without integration. Select the entry below to inspect its provinces.',
            f'Местный проект — {ru}. Регистрацию и интеграцию отмечают отдельно. Слушания могут пройти без интеграции. Выберите запись внизу, чтобы проверить провинции.'), [
            branch('absent', 'No entry in the register', 'В реестре нет записи', f'NOT = {{ {registered} }}', land),
            branch('open', 'Registered, no hearing', 'Штат внесён, слушаний не было',
                   f'{registered} NOT = {{ {integrated} }} NOT = {{ {spent} }}', land),
            branch('spent', 'Hearing called, no integration', 'Слушания созваны, интеграции нет',
                   f'{registered} NOT = {{ {integrated} }} {spent}', land),
            branch('joined', 'Registered and integrated', 'Регистрация и интеграция завершены',
                   f'{registered} {integrated}', land),
        ])
        owned = ' '.join('owns = ' + p for p in ids)
        cored = ' '.join('owns_core_province = ' + p for p in ids)
        control = ' '.join('controls = ' + p for p in ids)
        # WA and CA are also eligible mainland partners for the Pacific supply triangle.
        route = next(routes[k] for k, (members, _, _) in corridors.items()
                     if s in members and (k != 'islands' or s in ('ak', 'hi')))
        points = ', '.join(ids)
        page(land, titles[s], put('land_' + s,
            f'Key provinces — {points}. A state counts towards a route if integrated and all these provinces are owned cores. Occupation alone does not cancel membership. Select the result for the regional route.',
            f'Ключевые провинции — {points}. Для участия в маршруте нужны интеграция и владение всеми этими национальными провинциями. Оккупация сама по себе не исключает штат. Выберите итог, чтобы увидеть маршрут.'), [
            branch('lost', 'US ownership incomplete', 'Не все земли принадлежат США',
                   f'NOT = {{ AND = {{ {owned} }} }}', route),
            branch('uncored', 'All owned, cores incomplete', 'Не все земли национализированы',
                   f'{owned} NOT = {{ AND = {{ {cored} }} }}', route),
            branch('occupied', 'Owned cores, partial control', 'Не везде есть контроль США',
                   f'{cored} NOT = {{ AND = {{ {control} }} }}', route),
            branch('secure', 'All owned cores under US control', 'Все земли под контролем США',
                   f'{cored} {control}', route),
        ])

    for k, (members, en, ru) in corridors.items():
        signed = 'has_country_flag = ad_21_signed_' + k
        live = 'ad_21_live_' + k + ' = yes'
        pair = 'ad_21_pair_' + k + ' = yes'
        if k == 'islands':
            rule = ('Alaska or Hawaii must join Washington or California.',
                    'Нужны Аляска или Гавайи вместе с Вашингтоном или Калифорнией.')
        else:
            rule = ('Two members needed from ' + ', '.join(names[s][0] for s in members) + '.',
                    'Нужны два участника из списка — ' + ', '.join(names[s][1] for s in members) + '.')
        page(routes[k], put('route_' + k, en, ru), put('quorum_' + k,
            rule[0] + ' An active route also needs a signed compact and a working hub. The result covers the entire region.',
            rule[1] + ' Для работы маршрута нужны также соглашение и действующий узел. Итог относится ко всему региону.'), [
            branch('live', 'Route in service', 'Маршрут действует', live),
            branch('suspended', 'Compact signed, route suspended', 'Договор есть, маршрут закрыт',
                   f'{signed} NOT = {{ {live} }}'),
            branch('ready', 'Quorum met, no compact', 'Кворум есть, соглашения нет', f'NOT = {{ {signed} }} {pair}'),
            branch('short', 'No compact, quorum lacking', 'Нет соглашения и кворума', f'NOT = {{ {signed} }} NOT = {{ {pair} }}'),
        ])

    done = 'has_country_flag = ad_project_dc_done'
    district = 'has_country_flag = ad_federal_district_rewarded'
    page(records['dc'], titles['dc'], put('dc_file',
        'The district is separate from the states. Federal archives require peace, 75 ducats and a North American capital with a core and at least 15 development. A hearing does not guarantee an archive.',
        'Округ учитывается отдельно от штатов. Для федерального архива нужны мир, 75 дукатов и национализированная столица в Северной Америке с развитием от 15. Созыв слушаний не гарантирует постройку архива.'), [
        branch('dc_done', 'Hearing already called', 'Слушания уже созваны', done),
        branch('dc_locked', 'District mandate still required', 'Нет полномочий округа', f'NOT = {{ {done} }} NOT = {{ {district} }}'),
        branch('dc_open', 'District mandate granted', 'Полномочия округа получены', f'NOT = {{ {done} }} {district}'),
    ])
    return '\n'.join(pages[k] for k in sorted(pages)), loc


def _audit(script, loc):
    """Static graph and Boolean partitions. The predicates below are inputs, not simulated EU4."""
    import sys
    from itertools import product

    sys.path.insert(0, str(ROOT / 'tests/autonomous/script'))
    from static import parse
    anchors, names, projects, corridors = _inputs()
    events = parse(script).children('country_event')
    pages = {e.scalar('id'): e for e in events}
    assert len(pages) == len(events)
    visited = set()

    def visit(key, trail=()):
        assert key not in trail, ('loop', key)
        if key in visited:
            return
        visited.add(key)
        page = pages[key]
        assert not set(c.key for c in page.children()) - {
            'id', 'title', 'desc', 'picture', 'is_triggered_only', 'trigger', 'option'}
        assert page.scalar('title') in loc and page.scalar('desc') in loc
        assert page.scalar('is_triggered_only') == 'yes' and page.first('trigger').scalar('tag') == 'USA'
        assert page.first('trigger').scalar('ai') == 'no'
        assert 1 <= len(page.children('option')) <= 4
        for o in page.children('option'):
            assert o.scalar('name') in loc
            assert all(c.key in {'name', 'trigger', 'country_event'} for c in o.children())
            if o.first('country_event'):
                assert len(o.first('country_event').children()) == 1
                visit(o.first('country_event').scalar('id'), trail + (key,))

    visit(f'american_destiny.{ENTRY}')
    assert visited == pages.keys()

    def holds(n, facts):
        if n.key == 'NOT':
            assert len(n.children()) == 1
            return not holds(n.children()[0], facts)
        if n.key in ('trigger', 'AND'):
            return all(holds(c, facts) for c in n.children())
        return (n.key, n.value) in facts

    examples = 0

    def expect(n, facts, label):
        nonlocal examples
        options = pages[f'american_destiny.{n}'].children('option')
        visible = [o.scalar('name') for o in options if holds(o.first('trigger'), facts)]
        assert visible == ['ad_24_reg_' + label], (n, facts, visible, label)
        examples += 1

    for i, (s, ids) in enumerate(anchors.items()):
        record = ENTRY + 50 + i
        for reg, spent, joined in product([0, 1], repeat=3):
            facts = {('has_country_flag', name) for name, yes in [
                ('ad_v09_anchor_' + s, reg), ('ad_project_' + s + '_done', spent),
                ('ad_v2_integrated_' + s, joined)] if yes}
            expect(record, facts, 'absent' if not reg else 'joined' if joined else 'spent' if spent else 'open')
        for point in ids:
            facts = {(k, p) for p in ids for k in ('owns', 'owns_core_province', 'controls')}
            for k, status in [(None, 'secure'), ('controls', 'occupied'),
                              ('owns_core_province', 'uncored'), ('owns', 'lost')]:
                facts.discard((k, point))
                expect(record + 51, facts, status)
            facts.update((k, point) for k in ('owns', 'owns_core_province', 'controls'))
            expect(record + 51, facts, 'secure')
    for i, k in enumerate(corridors):
        for signed, pair, hub in product([0, 1], repeat=3):
            facts = {(a, b) for a, b, yes in [
                ('has_country_flag', 'ad_21_signed_' + k, signed),
                ('ad_21_pair_' + k, 'yes', pair), ('ad_21_live_' + k, 'yes', signed and pair and hub)] if yes}
            expect(ENTRY + 160 + i, facts, 'live' if signed and pair and hub else
                   'suspended' if signed else 'ready' if pair else 'short')
    return len(pages), examples


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    source, labels = generate()
    total, count = _audit(source, labels)
    for broken in [source.replace('controls = 957', 'owns = 957'),
                   source.replace('american_destiny.4501 }', 'american_destiny.4500 }', 1),
                   source.replace('option = {', 'option = { add_treasury = 100', 1)]:
        try:
            _audit(broken, labels)
        except AssertionError:
            continue
        raise RuntimeError('Mutation escaped detection')
    print(f'STATIC PASS: {total} register events, {count} Boolean cases, 3 negative controls detected.')
