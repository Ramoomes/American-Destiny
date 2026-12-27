"""G09 cases for the pinned Foch interpreter. No game logic is executed by Python."""
from hashlib import sha256
import re


def congress_cases(root, block, records):
    # Require a single known wrapper. Never rewrite the shipped trigger or
    # silently drop an opcode in the middle of the tested fragments.
    def fragment(kind, name, regex, scope):
        path = f'common/scripted_{kind}/ad_24.txt'
        raw = (root / path).read_bytes()
        source = block(raw, name)
        match = re.fullmatch(regex, source, re.S)
        if not match:
            raise ValueError('Review Congress fragment contract for ' + name)
        data = match['body']
        records[name] = dict(file=path, parent=name, field=scope,
                             source_sha256=sha256(raw).hexdigest(),
                             fragment_sha256=sha256(data).hexdigest())
        return data.decode('ascii')

    # The unmodified decision in the package is attempted separately.
    # Foch refuses ai and timed modifiers. For two laws also exercise the
    # contiguous country conditions after tag/ai, and the transaction prefix
    # before any timed modifier. Keep the unsupported outcome in its own row.
    gates = {}
    effects = {}
    for law in ('bond', 'mediation', 'federal', 'commercial'):
        if law in ('bond', 'mediation'):
            gates[law] = fragment('triggers', 'ad_24_can_' + law,
                rb'\{\s*tag\s*=\s*USA\s+ai\s*=\s*no\s+(?P<body>.+?)\s*\}',
                'country conditions after USA/human checks')
        tail = (rb'\s+add_country_modifier\s*=\s*\{[^{}]+\}' if law != 'mediation' else b'')
        effects[law] = fragment('effects', 'ad_24_do_' + law,
            rb'\{\s*if\s*=\s*\{\s*limit\s*=\s*\{\s*ad_24_can_' + law.encode()
            + rb'\s*=\s*yes\s*\}\s*(?P<body>.+?)' + tail + rb'\s*\}\s*\}',
            'transaction after limit, excluding timed modifier')

    names = set()
    cases = []
    def emit(name, steps):
        if name in names:
            raise ValueError('duplicate case ' + name)
        names.add(name)
        cases.append(f'test = {{\n name = {name}\n time = 1776.7.4 tag = USA\n {steps}\n}}\n')

    flags = ('set_country_flag = ad_g2_federal_act_done set_country_flag = ad_federal_laws_rewarded '
             'set_country_flag = ad_public_credit_rewarded')
    def init(house, rift, coins):
        return (f'effect = {{ {flags} add_treasury = {coins} '
                f'set_variable = {{ which = ad_21_house value = {house} }} '
                f'set_variable = {{ which = ad_21_rift value = {rift} }} }}')

    def exact(scale, n):
        return (f'check_variable = {{ which = ad_21_{scale} value = {n} }} '
                f'NOT = {{ check_variable = {{ which = ad_21_{scale} value = {n+1} }} }}')

    for law, cost, rift in [('bond', 80, 4), ('mediation', 90, 2)]:
        outcome = (f'has_country_flag = ad_21_{law}_done treasury = {200-cost} '
                   f'NOT = {{ treasury = {201-cost} }} {exact("house",2)} {exact("rift",rift)}')
        emit(law+'_decision_direct', f'''{init(3,4,200)}
 take_decision = ad_21_{law}
 expect = {{ {outcome} }}''')
        # Replenish political support for a second attempt. The treasury and
        # rift still clear the gates, so only the done flag bars a repeat.
        attempt = f'effect = {{ if = {{ limit = {{ {gates[law]} }} {effects[law]} }} }}'
        emit(law+'_fragment_once', f'''{init(3,4,200)}
 expect = {{ {gates[law]} }}
 {attempt}
 expect = {{ {outcome} }}
 effect = {{ set_variable = {{ which = ad_21_house value = 3 }} }}
 {attempt}
 expect = {{ treasury = {200-cost} NOT = {{ treasury = {201-cost} }} {exact('house',3)} {exact('rift',rift)} }}''')
        emit(law+'_fragment_short', f'''{init(3,4,cost-1)}
 {attempt}
 expect = {{ NOT = {{ has_country_flag = ad_21_{law}_done }} treasury = {cost-1} NOT = {{ treasury = {cost} }} {exact('house',3)} {exact('rift',4)} }}''')
        # Deliberately insufficient support / tension despite an exact budget.
        emit(law+'_fragment_gate', f'''{init(2,1,cost)}
 {attempt}
 expect = {{ NOT = {{ has_country_flag = ad_21_{law}_done }} treasury = {cost} {exact('house',2)} {exact('rift',1)} }}''')
    for law, start, end in [('federal', 3, 4), ('commercial', 1, 0)]:
        for label, level in [('step', start), ('limit', end)]:
            emit(law+'_reward_fragment_'+label, f'''{init(level,2,25)}
 effect = {{ {effects[law]} }}
 expect = {{ treasury = 0 NOT = {{ treasury = 1 }} {exact('house',end)} {exact('rift',2)} }}''')

    # Additional source fragments for G09-D. Each is from the selected ZIP.
    def decision(file, key, field, until=None):
        path = 'decisions/' + file + '.txt'
        raw = (root / path).read_bytes()
        part = block(block(raw, key), field, True)[1:-1].strip()
        if field == 'effect' and until:
            action = {'ad_v2_invest_fur':'invest_fur', 'ad_v04_migration_fund':'migration_fund',
                      'ad_v04_union_convention':'union_convention'}[key]
            handler = 'ad_24_do_' + action
            if not re.fullmatch(handler.encode() + rb'\s*=\s*yes', part):
                raise ValueError('review shared transaction link for ' + key)
            path = 'common/scripted_effects/ad_24.txt'
            raw = (root / path).read_bytes()
            transaction = block(block(raw, handler), 'if', True)
            limit = block(transaction, 'limit', True)
            if not re.fullmatch(rb'\{\s*ad_24_can_' + action.encode() + rb'\s*=\s*yes\s*\}', limit):
                raise ValueError('review transaction gate for ' + key)
            part = transaction.split(limit, 1)[1][:-1].strip()
            key = handler
        if until:
            if part.count(until) != 1:
                raise ValueError('review ' + key + ' boundary')
            part = part[:part.index(until)].strip()
        records[key + '.' + field] = dict(file=path, parent=key, field=field,
            until=until.decode() if until else None, source_sha256=sha256(raw).hexdigest(),
            fragment_sha256=sha256(part).hexdigest())
        return part.decode('ascii')

    emit('delaware_control_recovery', '''effect = { set_country_flag = ad_v09_anchor_de 957 = { cede_province = USA add_core = USA } }
 expect = { NOT = { ad_21_member_de = yes } }
 effect = { set_country_flag = ad_v2_integrated_de }
 expect = { ad_21_member_de = yes }
 effect = { 957 = { cede_province = FRA } }
 expect = { has_country_flag = ad_v09_anchor_de has_country_flag = ad_v2_integrated_de NOT = { ad_21_member_de = yes } }
 effect = { 957 = { cede_province = USA } }
 expect = { ad_21_member_de = yes }''')

    def slot(number, field):
        return decision('ad_institutions', 'ad_exp_unlock_slots_' + str(number), field)
    emit('charter_slot_fragments', f'''effect = {{ add_treasury = 500 add_stability = 1 set_country_flag = ad_ext_industrial_standards_rewarded }}
 expect = {{ {slot(2,'allow')} NOT = {{ AND = {{ {slot(3,'allow')} }} }} }}
 effect = {{ {slot(2,'effect')} }}
 expect = {{ has_country_flag = ad_exp_slots_2 NOT = {{ treasury = 401 }} {slot(3,'allow')} }}
 effect = {{ {slot(3,'effect')} }}
 expect = {{ treasury = 200 NOT = {{ treasury = 201 }} has_country_flag = ad_exp_slots_3 }}''')

    invest = decision('ad_v2_domestic','ad_v2_invest_fur','effect',b'if = {')
    emit('investment_debit_fragment', f'''effect = {{ add_treasury = 150 }}
 expect = {{ NOT = {{ has_country_flag = ad_v2_underwritten }} }}
 effect = {{ {invest} }}
 expect = {{ treasury = 0 NOT = {{ treasury = 1 }} has_country_flag = ad_v2_invest_fur_done has_country_flag = ad_v2_underwritten }}''')

    fund = decision('ad_v04_migration','ad_v04_migration_fund','allow')
    debit = decision('ad_v04_migration','ad_v04_migration_fund','effect',b'country_event')
    emit('migration_fund_fragments', f'''effect = {{ add_treasury = 80 965 = {{ cede_province = USA add_core = FRA }} }}
 expect = {{ NOT = {{ AND = {{ {fund} }} }} }}
 effect = {{ 965 = {{ add_core = USA }} }}
 expect = {{ {fund} }}
 effect = {{ {debit} }}
 expect = {{ treasury = 0 NOT = {{ treasury = 1 }} has_country_flag = ad_v04_migration_funded }}''')

    convention = decision('ad_v04_crisis','ad_v04_union_convention','effect',b'country_event')
    for label, rift, expected in [('below',2,'NOT = { has_country_flag = ad_21_break }'),
                                   ('at',3,'has_country_flag = ad_21_break')]:
        emit('convention_fragment_'+label, f'''{init(2,rift,100)}
 effect = {{ {convention} }}
 expect = {{ treasury = 0 NOT = {{ treasury = 1 }} has_country_flag = ad_v04_union_convention {expected} }}''')
    return ('\n' + ''.join(cases)).encode('ascii'), names
