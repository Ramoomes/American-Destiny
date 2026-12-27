"""v2.3 province-transfer correction, against pinned v2.2 release scripts.

No new reward, transfer, recipient, token, scope or gameplay system. Does
not modify the historical generators or archives; aborts on baseline drift.
"""
import re
from collections import Counter

REGIONAL = {'2500': ('893','2014','2516'), '2501': ('926','2535','2536'),
            '2502': ('872','2481','2482','2483'), '2503': ('978','979','2611','977')}
SINGLE = {'2010': ('893',), '2011': ('926',), '2012': ('872',), '2013': ('978',)}
TARGETS = {'events/ad_21.txt': REGIONAL, 'events/ad_v2_external.txt': SINGLE}
OLD = b'secede_province'
NEW = b'cede_province'
SCOPE = re.compile(rb'\b([0-9]+)\s*=\s*\{\s*(secede_province)\s*=\s*USA\s*\}')

def require(ok, msg):
    if not ok:
        raise ValueError('v23 territorial fix: ' + msg)

def apply(files: dict[str, bytes], edition: str, lang: str):
    """Mutate mod-relative files in place. Edition Safe/Experimental; EN/RU GEKS."""
    if edition.lower() not in ('safe', 'experimental'):
        raise ValueError('unknown edition: ' + edition)
    exp = edition.lower() == 'experimental'
    for path, data in list(files.items()):
        if not path.endswith('.txt') or OLD not in data:
            continue
        require(exp and path in TARGETS, 'unexpected old token in ' + path)
    if not exp:
        require(not any(re.search(rb'\b(?:secede_province|cede_province)\s*=', d)
                        for p,d in files.items() if p.endswith('.txt')), 'Safe transfer detected')
        return files
    for path, events in TARGETS.items():
        data = files[path]
        # Chunk by top-level event declaration, not nested country_event calls.
        pieces = re.split(rb'(?m)(^country_event\s*=\s*\{)', data)
        touched = Counter()
        for i in range(2,len(pieces),2):
            event = pieces[i]
            if OLD not in event:
                continue
            id_match = re.search(rb'(?m)^\s{4}id\s*=\s*american_destiny\.(\d+)\s*$',event)
            require(id_match is not None, 'cannot locate source event')
            num = id_match[1].decode()
            require(num in events, 'unapproved event ' + num)
            require(tuple(m[1].decode() for m in SCOPE.finditer(event)) == events[num],
                    'wrong source province(s) in ' + num)
            require(len(events[num]) == event.count(OLD), 'unexpected old token ' + num)
            patched = SCOPE.sub(lambda m:m[0].replace(OLD, NEW, 1),event)
            # Every byte outside command spellings stays unmodified.
            pieces[i] = patched
            touched[num] += 1
        require(touched == Counter({k:1 for k in events}), 'incomplete patch '+path)
        files[path] = b''.join(pieces)
    return files
