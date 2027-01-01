"""G15.2: narrow staging-only corrections proved by the EU4 1.37.5 loader.

The frozen G13 distributions and source game are never modified.
"""
import re
from pathlib import Path
from static import parse

TRADE = {'canton': '1371', 'nippon': '1376', 'philippines': '1397'}
MISSION_IDS = ('ad_pacific_commerce', 'ad_ext_open_door')
OLD = b'OR = { canton = { has_merchant = ROOT } nippon = { has_merchant = ROOT } philippines = { has_merchant = ROOT } }'
NEW = b'OR = { 1371 = { has_merchant = ROOT } 1376 = { has_merchant = ROOT } 1397 = { has_merchant = ROOT } }'
PEACE = Path('common/peace_treaties/ad_12.txt')
NODES = Path('common/tradenodes/00_tradenodes.txt')


def merchant_scopes(raw, names):
    board = parse(raw.decode('utf-8-sig'))
    missions = [m for series in board.children() for m in series.children() if m.key in MISSION_IDS]
    if sorted(m.key for m in missions) != sorted(MISSION_IDS):
        raise ValueError('G15.2 merchant mission IDs changed')
    for mission in missions:
        trigger = mission.first('trigger')
        if trigger is None:
            raise ValueError('G15.2 merchant mission trigger missing')
        found = []
        for group in trigger.children('OR'):
            scopes = group.children()
            if len(scopes) != len(names) or [n.key for n in scopes] != list(names):
                continue
            if all(n.group and len(n.children()) == 1 and n.scalar('has_merchant') == 'ROOT' for n in scopes):
                found.append(group)
        if len(found) != 1:
            raise ValueError('G15.2 merchant scope changed in '+mission.key)


def verified_locations(path):
    raw = path.read_bytes()
    try:
        text = raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        # EU4's trade graph and the T1 tool also support Latin-1.
        # The three identifiers and numeric location fields are ASCII.
        text = raw.decode('latin1')
    nodes = parse(text)
    for name, location in TRADE.items():
        matches = nodes.children(name)
        fields = matches[0].children('location') if len(matches) == 1 else []
        if len(matches) != 1 or matches[0].op != '=' or len(fields) != 1 or fields[0].op != '=' or fields[0].group or fields[0].value != location:
            raise ValueError('G15.2 unverified trade location: '+name)


def corrected_missions(raw):
    if raw.count(OLD) != len(MISSION_IDS):
        raise ValueError('G15.2 expected exactly two original merchant predicates')
    merchant_scopes(raw, TRADE)
    patched = raw.replace(OLD, NEW)
    merchant_scopes(patched, TRADE.values())
    # No stale named province scope is allowed elsewhere in the mission file.
    if any(re.search(rb'\b'+name.encode()+rb'\s*=\s*\{\s*has_merchant\s*=', patched) for name in TRADE):
        raise ValueError('G15.2 stale named merchant scope')
    return patched


def peace_blocks(raw, expected):
    names = ['ad_12_'+key for key in expected]
    if not names:
        raise ValueError('G15.2 no peace definitions expected')
    ast = parse(raw.decode('utf-8-sig'))
    if len(ast.children()) != len(names) or sorted(n.key or '' for n in ast.children()) != sorted(names) or any(not n.group for n in ast.children()):
        raise ValueError('G15.2 unexpected peace definitions')
    headers = list(re.finditer(rb'(?m)^ad_12_[a-z_]+[ \t]*=[ \t]*\{', raw))
    if len(headers) != len(names) or raw[:headers[0].start()].strip():
        raise ValueError('G15.2 peace block boundaries changed')
    sections = {}
    for i, header in enumerate(headers):
        start = 0 if i == 0 else header.start()
        stop = headers[i+1].start() if i+1 < len(headers) else len(raw)
        part = raw[start:stop]
        parsed = parse(part.decode('utf-8-sig')).children()
        if len(parsed) != 1 or parsed[0].key not in names or parsed[0].key in sections:
            raise ValueError('G15.2 invalid or duplicate split peace definition')
        sections[parsed[0].key] = part
    if set(sections) != set(names) or b''.join(sections.values()) != raw:
        raise ValueError('G15.2 peace split changed source bytes')
    return sections


def apply_runtime_fixes(root, game, selected, fixture=False):
    mission = root/'missions/ad_v2.txt'
    fixed = corrected_missions(mission.read_bytes())
    if not fixture:
        # The T1 graph, if installed, takes precedence over the host graph.
        effective = root/NODES if (root/NODES).is_file() else game/NODES
        verified_locations(effective)
    source = root/PEACE
    expected = ('union', 'independence', 'consolidate') if 'south' in selected else ('union', 'independence') if 'war' in selected else ()
    if list(source.parent.glob('ad_12_*.txt')):
        raise ValueError('G15.2 pre-existing split peace files')
    sections = peace_blocks(source.read_bytes(), expected) if expected else {}
    if not expected and source.exists():
        raise ValueError('G15.2 unexpected peace definitions in non-war profile')
    # Validate all inputs before mutating the disposable staging copy.
    mission.write_bytes(fixed)
    for key, data in sections.items():
        with source.with_name(key+'.txt').open('xb') as f:
            f.write(data)
    if sections:
        source.unlink()
    return {'merchant_predicates':len(MISSION_IDS),'trade_locations':dict(TRADE),
            'trade_locations_verified_on_host':not fixture,'peace_files':sorted(sections)}
