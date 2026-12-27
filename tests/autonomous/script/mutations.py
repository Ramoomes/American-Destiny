#!/usr/bin/env python3
"""Known-good temporary AD fixtures; mutate one property; assert targeted finding; restore bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
from static import audit, FAIL
M,E,D,MDF,R,T,F = ("missions/test.txt","events/test.txt","decisions/test.txt","common/event_modifiers/test.txt","common/government_reforms/test.txt","common/scripted_triggers/test.txt","common/scripted_effects/test.txt")
DATA = {
 M:'''ad_usa = {
 slot = 5
 potential = { tag = USA }
 ad_start = { icon = test position = 1 required_missions = { } trigger = { ad_unlocked = yes } effect = { add_country_modifier = { name = ad_buff duration = 30 } } }
 ad_next = { icon = test position = 2 required_missions = { ad_start } trigger = { tag = USA } effect = { ad_grant = yes } }
}
ad_colony = { slot = 5 potential = { NOT = { tag = USA } }
 ad_other = { icon = test position = 1 required_missions = { } trigger = { always = yes } effect = { add_prestige = 1 } }
}
''',
 E:'''namespace = american_destiny
country_event = { id = american_destiny.1 is_triggered_only = yes title = "A # not a comment" desc = "B {"
 option = { name = event_reply add_prestige = 1 }
}
country_event = { id = american_destiny.2 is_triggered_only = yes hidden = yes
 immediate = { clr_country_flag = ad_ready }
}
''',
 D:'''country_decisions = { ad_test = {
 potential = { tag = USA }
 allow = { ad_unlocked = yes has_reform = ad_constitution }
 effect = { country_event = { id = american_destiny.1 } set_country_flag = ad_finished } 
} }''',
 MDF:'ad_buff = { global_ship_cost = -0.05 }',
 R:'ad_constitution = { modifiers = { global_ship_cost = -0.05 } }',
 T:'ad_unlocked = { has_country_flag = ad_ready }',
 F:'ad_grant = { add_prestige = 1 }',
}
def digest(root):
    h=hashlib.sha256()
    for p in sorted(DATA):h.update(p.encode()+b'\0'+(root/p).read_bytes()+b'\0')
    return h.hexdigest()
def failures(r):return [x for x in r["findings"] if x["status"]==FAIL]
def mutations(dest=None):
    cases=[
      ("syntax braces",D,"} }","}","lexical.structure"),
      ("syntax quote",E,'desc = "B {"','desc = "B {','lexical.structure'),
      ("bare trigger or absent assignment",D,"tag = USA","tag USA","statement.assignment"),
      ("duplicate ID",M,"ad_other =","ad_start =","unique.mission"),
      ("missing mission dependency",M,"{ ad_start }","{ ad_absent }","dependency.exists"),
      ("requires cycle",M,"required_missions = { }","required_missions = { ad_next }","dependency.acyclic"),
      ("bad grid slot",M,"slot = 5","slot = 6","grid.column"),
      ("invalid grid row",M,"position = 2","position = -1","grid.row"),
      ("overlapping mission cells",M,"position = 2","position = 1","grid.overlap"),
      ("nested mission declaration",M,"effect = { ad_grant = yes }","ad_shadow = { position = 9 } effect = { ad_grant = yes }","nested.declaration"),
      ("missing reward",M,"effect = { ad_grant = yes }","effect = { }","shape.effect"),
      ("missing mission conditions",M,"trigger = { tag = USA }","trigger = { }","shape.trigger"),
      ("mission dependency bad type",M,"{ ad_start }","{ id = ad_start }","dependency.literal"),
      ("known invalid modifier",MDF,"global_ship_cost","ship_cost","invalid.ship_cost"),
      ("unknown custom trigger",D,"ad_unlocked = yes","ad_ext_open_door = yes","resolve.trigger"),
      ("unresolved custom effect",M,"ad_grant = yes","ad_absent_reward = yes","resolve.effect"),
      ("flag used as effect",F,"add_prestige = 1","has_country_flag = ad_ready","wrong.command_class"),
      ("unresolved local modifier",M,"name = ad_buff","name = ad_missing","resolve.modifier"),
      ("event reference",D,"id = american_destiny.1","id = american_destiny.909","resolve.event"),
      ("event option missing",E,"option = {","unknown_field = {","event.option"),
      ("hidden event becomes visible without options",E,"hidden = yes","hidden = no","event.option"),
      ("scope iterator nested trigger",T,"has_country_flag = ad_ready","num_of_owned_provinces_with = { value = 1 has_country_flag = ad_ready }","country_only.has_country_flag"),
      ("scope iterator limit unknown trigger",F,"add_prestige = 1","random_country = { limit = { ad_absent_trigger = yes } add_prestige = 1 }","resolve.trigger"),
      ("event namespace",E,"namespace = american_destiny","namespace = american_test","event.namespace"),
      ("missing reform definition",D,"has_reform = ad_constitution","has_reform = ad_missing","resolve.reform"),
      ("wrong reform section shape",R,"modifiers = { global_ship_cost = -0.05 }","modifiers = 5","shape.modifiers"),
      ("unreachable literal decision",D,"potential = { tag = USA }","potential = { tag = USA always = no }","unreachable.always_no"),
      ("decision effect shape",D,"effect = { country_event = { id = american_destiny.1 } set_country_flag = ad_finished }","effect = yes","shape.effect"),
      ("country command in explicit province",D,"set_country_flag = ad_finished","capital_scope = { set_country_flag = ad_finished }","country_only.set_country_flag"),
    ]
    rows=[]
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        for path,txt in DATA.items():
            file=root/path;file.parent.mkdir(parents=True,exist_ok=True);file.write_text(txt,encoding="utf-8")
        sha=digest(root)
        for name,path,old,new,expected in cases:
            p=root/path
            start=audit(root);assert not failures(start),(name,failures(start))
            raw=p.read_bytes()
            assert old.encode() in raw
            p.write_bytes(raw.replace(old.encode(),new.encode(),1))
            bad=audit(root);matching=[f for f in failures(bad) if f["check"]==expected and f["file"]==path]
            assert matching,(name,failures(bad))
            p.write_bytes(raw);good=audit(root);assert not failures(good) and digest(root)==sha
            rows.append(dict(name=name,path=path,expected=expected,before="STATIC PASS",mutated="FAIL",observed=matching[0],restored="STATIC PASS",restored_sha256=sha))
        e=root/E;hidden=audit(root)
        assert any(x["check"]=="event.hidden_without_option" and x["status"]=="UNSUPPORTED" and "american_destiny.2" in x["message"] for x in hidden["findings"])
        # Guard specificity: absence from the pinned dictionary is not invalidity, and the
        # named regression identifier is a valid user-defined trigger when actually defined.
        t=root/T;d=root/D
        t.write_text(DATA[T]+'\nad_ext_open_door = { has_country_flag = ad_ready }',encoding="utf8")
        d.write_text(DATA[D].replace("ad_unlocked = yes","ad_ext_open_door = yes"),encoding="utf8")
        resolved=audit(root);assert not failures(resolved),failures(resolved)
        needed="newer_engine_effect"
        f=root/F;f.write_text(DATA[F].replace("add_prestige",needed),encoding="utf8")
        unknown=audit(root);assert not failures(unknown) and any(x["status"]=="UNSUPPORTED" and needed in x["message"] for x in unknown["findings"])
        t.write_text(DATA[T],encoding="utf8");d.write_text(DATA[D],encoding="utf8");f.write_text(DATA[F],encoding="utf8")
        assert digest(root)==sha
    result={"specificity":["Defined ad_ext_open_door accepted","Unindexed builtin reported UNSUPPORTED, not false FAIL","USA and colony can share cell","Quoted braces/hash not treated as syntax","hidden=yes without option is not flagged as visible; runtime UNSUPPORTED"],"tool":"ad-script-mutation","fixtures":"temporary synthetic non-game content","cases":rows,"counts":{"passed":len(rows),"total":len(cases)}}
    if dest:Path(dest).write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return result
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--json",type=Path);a=ap.parse_args()
    print(json.dumps(mutations(a.json)["counts"]))
