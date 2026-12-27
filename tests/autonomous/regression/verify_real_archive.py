#!/usr/bin/env python3
"""Exercise the pinned real v2.2 Helper+Safe installer in a synthetic temp folder only."""
from argparse import ArgumentParser
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile

from package import PIN, HELPER_MEMBERS, PRE, digest, inventory

sys.dont_write_bytecode = True

def require(cond, error):
    if not cond: raise ValueError(error)

def run(root):
    helper_file = root/"v22/helper/Helper.py"
    archive = root/"dist"/(PRE+"RU_GEKS_Safe.zip")
    # Do not execute a changed checkout or regenerate/execute any untrusted build.
    require(digest(helper_file)==HELPER_MEMBERS["Helper.py"], "Helper.py differs from pinned revision")
    require(digest(archive)==PIN[archive.name], "Safe archive differs from pinned revision")
    spec=importlib.util.spec_from_file_location("ad22_pinned_helper",helper_file)
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    ev={"scope":"Real pinned archive and original Helper/installer; only synthetic temporary data; not game execution or the user's installation.",
        "baseline_commit":"bf8ae89109de36afdf747ec9dcc2f6fee10a7d3c"}
    def write(p,data):
        p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);return p
    with tempfile.TemporaryDirectory(prefix="ad22_fixture_") as dirname:
        tmp=Path(dirname); game=tmp/"mock_game"
        synthetic={
            "missions/USA_Missions.txt":b"usa_missions_main = { potential = { tag = USA } }\nother_country_series = { potential = { tag = FRA } }\n",
            "missions/Generic_test.txt":b"fixture_generic = { generic = yes potential = { always = yes } }\n",
            "decisions/Form_test.txt":b"country_decisions = { fixture_form_usa = { effect = { change_tag = USA } } }\n",
            "launcher-settings.json":b'{"version":"v1.37.5"}',
        }
        for p,data in synthetic.items():write(game/p,data)
        user=tmp/"mock_user_game"; session=tmp/"mock_session";session.mkdir()
        old=write(user/"mod/american_destiny_v22/before.txt",b"old synthetic installation")
        original=write(user/"mod/american_destiny_v22.mod",b"old descriptor")
        try: helper.deploy(archive,"x",game,user,session,[])
        except ValueError as ex:
            require("SHA-256" in str(ex),"wrong-hash failure unrelated to SHA")
        else: raise ValueError("wrong hash accepted")
        require(old.read_bytes()==b"old synthetic installation","wrong-hash attempt touched installation")
        ev["wrong_hash_refused"]=True
        helper.deploy(archive,PIN[archive.name],game,user,session,[])
        mod=user/"mod/american_destiny_v22"
        ev["real_archive_sha256"]=PIN[archive.name]
        ev["installed_files"]=len(helper.inventory(user/"mod"))
        ev["installed_dds"]=len(list(mod.rglob("*.dds")))
        require(ev["installed_dds"]==92, "expected 92 DDS")
        conditions={
           "usa_removed_and_other_series_preserved":(mod/"missions/USA_Missions.txt").read_bytes()==b"# American Destiny v2\nother_country_series = { potential = { tag = FRA } }\n",
           "generic_excluded_usa":b"NOT = { tag = USA }" in (mod/"missions/Generic_test.txt").read_bytes(),
           "formation_refresh_added":b"swap_non_generic_missions = yes" in (mod/"decisions/Form_test.txt").read_bytes(),
           "synthetic_input_unchanged":all((game/p).read_bytes()==data for p,data in synthetic.items())
        }
        require(all(conditions.values()),"synthetic adaptation failure")
        ev["synthetic_adaptations"]=conditions
        changed=mod/"missions/ad_v2.txt";good_bytes=changed.read_bytes();triplet=[]
        for name,raw in [("original",good_bytes),("altered",good_bytes+b"\n# controlled mutation\n"),("restored",good_bytes)]:
            changed.write_bytes(raw);listed=[]
            inventory(mod,session/"state.json",listed)
            expected="FAIL" if name=="altered" else "STATIC PASS"
            require(len(listed)==1 and listed[0]["status"]==expected,"real payload receipt triplet failed: "+name)
            triplet.append(dict(case=name,findings=listed))
        ev["real_payload_integrity_triplet"]=triplet
        helper.rollback(user,session)
        require(old.read_bytes()==b"old synthetic installation" and original.read_bytes()==b"old descriptor","rollback did not preserve synthetic original pair")
        ev["rollback_preserved_original_pair"]=True
    return ev

if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--root",required=True,type=Path,help="read-only pinned v2.2 checkout")
    parser.add_argument("--json",required=True,type=Path,help="new evidence output")
    args=parser.parse_args()
    try: out=run(args.root.resolve())
    except (OSError,ValueError) as error:
        print("Verification failed:",error,file=sys.stderr);sys.exit(1)
    args.json.parent.mkdir(parents=True,exist_ok=True)
    args.json.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
