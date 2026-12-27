"""Factor the real v2.3 decision bodies into country-scope transactions."""
import re

HOUSE = 'check_variable = { which = ad_21_house value = %d }'
ENTRY = 'tag = USA ai = no has_country_flag = ad_g2_federal_act_done'
ACTIONS = {'mediation': 'ad_21_mediation'}


def block(text, name):
    hits = list(re.finditer(r'(?<![\w.])' + re.escape(name) + r'\s*=\s*\{', text))
    if len(hits) != 1:
        raise ValueError((name, len(hits)))
    start = hits[0].end()
    depth = 1
    for i in range(start, len(text)):
        depth += (text[i] == '{') - (text[i] == '}')
        if not depth:
            return start, i
    raise ValueError('unclosed ' + name)


def body(text, name):
    a, b = block(text, name)
    return text[a:b].strip()


def factor(files, actions):
    triggers, effects, ledger = [], [], {}
    for key, name in actions.items():
        path, = [p for p in files if p.startswith('decisions/') and
                 re.search(rb'\b'+name.encode()+rb'\s*=\s*\{', files[p])]
        script = files[path].decode('utf8')
        start, end = block(script, name)
        d = script[start:end]
        potential, allow, reward = (body(d, x) for x in ('potential','allow','effect'))
        if 'tag = USA' not in potential or '#' in d or '"' in d:
            raise ValueError(name)
        # A player may hand control back to AI with an event still open.
        if 'ai = no' not in potential:
            if body(d,'ai_will_do') != 'factor = 0':
                raise ValueError('review AI policy for '+name)
            a,b = block(d,'potential')
            d = d[:a]+' ai = no '+d[a:]
            potential = body(d,'potential')
        support = {'federal': HOUSE % 2, 'commercial': 'NOT = { '+HOUSE % 3+' }'}.get(key,'')
        if support:
            a,b = block(d,'allow')
            d = d[:b]+'    '+support+'\n        '+d[b:]
        gate = f'ad_24_can_{key}'
        effect = f'ad_24_do_{key}'
        triggers.append(f'{gate} = {{\n    {potential}\n    {allow}\n    {support}\n}}\n')
        effects.append(f'{effect} = {{\n    if = {{ limit = {{ {gate} = yes }}\n        {reward}\n    }}\n}}\n')
        a,b = block(d,'effect')
        d = d[:a]+f' {effect} = yes '+d[b:]
        files[path] = (script[:start]+d+script[end:]).encode('utf8')
        ledger[key] = dict(path=path,decision=name,potential=potential,allow=allow,
                           support=support,effect=reward)
    for kind, lines in [('triggers',triggers), ('effects',effects)]:
        files[f'common/scripted_{kind}/ad_24.txt'] = '\n'.join(lines).encode('ascii')
    return ledger
