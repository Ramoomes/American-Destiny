"""Small independent structural sample. Read ZIPs only, no build or simulator imports."""
from graphlib import CycleError, TopologicalSorter
from hashlib import sha256
from itertools import product
from pathlib import Path
import re
from zipfile import ZipFile

DIST = Path(__file__).resolve().parents[1] / "dist"


def read(z, path):
    name, = [n for n in z.namelist() if n.endswith('/' + path + '.txt')]
    return z.read(name)


def script(z, path):
    raw = read(z, path).decode("utf-8-sig")
    return " ".join(re.sub(r"#.*", "", raw).split())


def block(text, key):
    # Only for the selected unquoted script blocks, not a general EU4 parser.
    start = text.index(key + " = { ") + len(key + " = { ")
    depth = 1
    for m in re.finditer(r"[{}]", text[start:]):
        depth += 1 if m[0] == "{" else -1
        if not depth:
            return text[start:start+m.start()].strip()
    raise ValueError(key)


def check(old, new):
    missions = [n.split('/missions/')[1] for n in new.namelist() if '/missions/' in n and n.endswith(".txt")]
    assert missions == ["ad_v2.txt"]
    assert read(new, "missions/ad_v2") == read(old, "missions/ad_v2")
    m = script(new, "missions/ad_v2")
    assert m.count("icon = ") == 78
    assert re.findall(r"slot = (\d+) generic = no ai = no potential = { tag = USA }", m) == list("12345")

    menu = script(new, "events/ad_24")
    assert "country_event = { id = american_destiny.4000 }" in script(new, "decisions/ad_24")
    graph = {}
    pages = re.split(r"country_event = { id = american_destiny\.(\d+) (?=picture = )", menu)
    for key, body in zip(pages[1::2], pages[2::2]):
        assert "is_triggered_only = yes trigger = { tag = USA ai = no" in body
        assert "option = {" in body and "days = " not in body
        assert key not in graph and body.count("country_event = {") == body.count("id = american_destiny.")
        graph[key] = set(re.findall(r"country_event = { id = american_destiny\.(\d+) }", body))
    reached = set()
    pending = ["4000"]
    while pending:
        key = pending.pop()
        reached.add(key)
        pending.extend(graph[key] - reached)
    assert reached == set(graph)
    tuple(TopologicalSorter(graph).static_order())  # raises CycleError on a loop

    for path in ("decisions/ad_g2_decisions", "events/ad_21"):
        assert read(new, path) == read(old, path), path
    triggers = script(new, "common/scripted_triggers/ad_24")
    effects = script(new, "common/scripted_effects/ad_24")
    for action in ("federal", "commercial", "compact", "mediation"):
        annual = action in ("federal", "commercial")
        path = "decisions/ad_institutions" if annual else "decisions/ad_21"
        name = f"ad_exp_law_{action}_adopt" if annual else f"ad_21_{action}"
        decision = block(script(new, path), name)
        can, do = f"ad_24_can_{action}", f"ad_24_do_{action}"
        guard = block(triggers, can)
        assert guard == block(decision, "potential") + " " + block(decision, "allow"), action
        assert block(decision, "effect") == do + " = yes"
        assert menu.count(f"trigger = {{ {can} = yes }} {do} = yes }}") == 1
        original = block(block(script(old, path), name), "effect")
        assert block(effects, do) == f"if = {{ limit = {{ {can} = yes }} {original} }}", action
        if annual:
            assert "treasury = 25" in guard and "add_treasury = -25" in original
            assert f"name = ad_exp_law_{action} duration = 365" in original
            for other in ("federal", "commercial"):
                assert f"NOT = {{ has_country_modifier = ad_exp_law_{other} }}" in guard
            assert guard.endswith("check_variable = { which = ad_21_house value = 2 }" if action == "federal"
                                  else "NOT = { check_variable = { which = ad_21_house value = 3 } }")
        else:
            assert f"NOT = {{ has_country_flag = ad_21_{action}_done }}" in guard
            assert f"set_country_flag = ad_21_{action}_done" in original
            if action == "compact":
                assert "ad_v09_registered_3 = yes treasury = 80" in guard
            else:
                assert "NOT = { has_country_flag = ad_v04_union_convention }" in guard
                assert "which = ad_21_rift value = 2 } treasury = 90" in guard
    quorum = block(script(new, "common/scripted_triggers/ad_v09_state_triggers"), "ad_v09_registered_3")
    assert quorum.startswith("calc_true_if = { amount = 3 ")
    states = re.findall(r"AND = { has_country_flag = ad_v09_anchor_(\w+) owns_core_province", quorum)
    assert len(states) == quorum.count("AND = {") == 13
    assert set(states) == set("de pa nj ga ct ma md sc nh va ny nc ri".split())
    return len(graph), sum(map(len, graph.values())), len(states)


def mutations(old, new):
    """Substitute one script in memory without changing the packages."""
    for path, before, after in (
        ("common/scripted_effects/ad_24", b"add_treasury = -25", b"add_treasury = -50"),
        ("common/scripted_triggers/ad_v09_state_triggers", b"ad_v09_registered_3 =", b"ad_lost ="),
        ("events/ad_24", b"american_destiny.4001 }", b"american_destiny.4000 }"),
        ("missions/ad_v2", b"slot = 1", b"slot = 2"),
    ):
        source = read(new, path)
        assert before in source
        changed = source.replace(before, after, 1)

        class Altered:
            def namelist(self):
                return new.namelist()

            def read(self, name):
                return changed if name.endswith("/" + path + ".txt") else new.read(name)

        try:
            check(old, Altered())
        except (AssertionError, CycleError, ValueError):
            continue
        raise AssertionError(f"mutation not detected in {path}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable assertions.")
    for language, edition in product(("EN", "RU_GEKS"), ("Experimental", "Safe")):
        name = f"American_Destiny_2.4_{language}_{edition}.zip"
        with ZipFile(DIST / name.replace("2.4", "2.3")) as old, ZipFile(DIST / name) as new:
            pages, edges, anchors = check(old, new)
            mutations(old, new)
        print("STATIC PASS", name, sha256((DIST / name).read_bytes()).hexdigest()[:12],
              f"pages={pages} edges={edges} quorum_candidates={anchors} detected=4/4")
