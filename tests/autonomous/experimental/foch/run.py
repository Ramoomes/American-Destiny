#!/usr/bin/env python3
"""Adapter to the actual third-party Foch EU4 interpreter. No EU4/Steam launch, downloads or script execution in Python."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
CASES = {"guarded_award_replayed", "decision_reward_and_consumed_gate", "delayed_event_chain"}
SCHEMA = "65c982ce6fb8940ae2c10e244c22ba0bc67943b58ebfe6b7e2057ba7b161b5bf"
PIN = "25f5d836007d165d3ac3cf91b68f4ddb54ec37ee"
REL = "events/ad_control.txt"
GUARD = "limit = { NOT = { has_country_flag = ad_control_claimed } }"
EMPTY = "limit = { always = yes }"

def sha(path):
    with path.open("rb") as f:
        h=hashlib.sha256()
        for chunk in iter(lambda:f.read(1048576), b""): h.update(chunk)
        return h.hexdigest()

def call(argv, env, timeout):
    return subprocess.run(argv, env=env, text=True, capture_output=True, timeout=timeout, check=False)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,help="Project path; fixtures are deliberately isolated. No game content is modified.")
    p.add_argument("--foch", default=os.environ.get("FOCH_BIN") or shutil.which("foch"))
    p.add_argument("--json",type=Path, help="Summary JSON; defaults to <out>/report.json")
    p.add_argument("--out",type=Path, help="Persistent destination for raw evidence. A fresh run directory is created within it.")
    p.add_argument("--timeout",type=int,default=40)
    a=p.parse_args()
    if not a.out and not a.json: p.error("provide --out or --json")
    summary = (a.json or a.out / "report.json").resolve()
    out=(a.out or summary.parent/(summary.stem+"-raw")).resolve()
    out.mkdir(parents=True,exist_ok=True)
    evidence=Path(tempfile.mkdtemp(prefix="run-",dir=out))
    findings=[]; record={"tool":"Foch","expected_source_pin":PIN,"inputs":"isolated control mod, not claimed as v2.2 runtime proof", "findings":findings,"runs":[]}
    def normalize(run_dir,proc,phase, model):
        # Archive diagnostics without publishing host filesystem paths. The original file hash is retained.
        raw=run_dir/"result.json"
        err=proc.stderr.replace(str(model),"<CONTROL>").replace(str(run_dir),"<RESULT>")
        (evidence/(phase+".stderr.txt")).write_text(err,encoding="utf-8")
        if not raw.is_file():
            raise RuntimeError(f"{phase}: no Foch result.json, exit {proc.returncode}; diagnostic: {err[-500:]}")
        original=sha(raw); doc=json.loads(raw.read_text(encoding="utf-8"))
        for k in ("source_root","output"): doc.pop(k,None)
        raw.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        if doc.get("layer")!="offline" or doc.get("not_run"): raise ValueError("wrong evidence layer or omitted cases")
        return doc,original
    def add(check,status,message,file=None,line=None):
        findings.append(dict(category="simulation",check=check,status=status,message=message,file=file,line=line))
    try:
        if not a.foch: raise FileNotFoundError("FOCH_BIN not configured and no foch on PATH")
        binary=Path(a.foch).expanduser().resolve(strict=True)
        env={k:v for k,v in os.environ.items() if k in ("PATH","LANG","LC_ALL","SYSTEMROOT","WINDIR","PATHEXT")}
        with tempfile.TemporaryDirectory(prefix="ad-foch-") as d:
            scratch=Path(d); home=scratch/"home"; home.mkdir()
            env.update(HOME=str(home),USERPROFILE=str(home),XDG_CONFIG_HOME=str(home/"config"),XDG_CACHE_HOME=str(home/"cache"),XDG_DATA_HOME=str(home/"data"))
            ver=call([str(binary),"--version"],env,8)
            api=call([str(binary),"test","--help"],env,8)
            record.update(tool_version=ver.stdout.strip(),binary_sha256=sha(binary))
            if ver.returncode or api.returncode: raise RuntimeError("cannot query Foch binary")
            if "--offline" not in api.stdout or ver.stdout.splitlines() != ["foch-cli 0.0.3", f"cwt-schema {SCHEMA} (embedded)"]:
                add("interpreter","UNSUPPORTED","Not the supported 0.0.3 Foch build with an explicit --offline option. No game command was invoked.")
            else:
                src=HERE/"fixtures"/"model"; model=scratch/"model"; shutil.copytree(src,model)
                effect=model/REL; original=effect.read_bytes()
                if original.count(GUARD.encode())!=1: raise ValueError("fixture guard missing or ambiguous")
                record["fixture_sha256"]={p.relative_to(src).as_posix():sha(p) for p in sorted(src.rglob("*")) if p.is_file()}
                expected_hook_fail=False; evidence_layer=True
                for phase in ("positive","mutation","recovery"):
                    changed=(phase=="mutation"); effect.write_bytes(original.replace(GUARD.encode(),EMPTY.encode()) if changed else original)
                    rdir=evidence/phase
                    cmd=[str(binary),"test",str(model),"--offline","--format","json","--out",str(rdir)]
                    proc=call(cmd,env,min(120,max(1,a.timeout)))
                    raw=rdir/"result.json"
                    doc,raw_hash=normalize(rdir,proc,phase,model)
                    cases={k["node"]["name"]["named"]:k for k in doc["results"]}
                    if set(cases)!=CASES or len(doc["results"])!=len(CASES): raise ValueError("case set mismatch")
                    record["runs"].append(dict(phase=phase,exit=proc.returncode,raw=str(raw.relative_to(out)),sha256=sha(raw),original_foch_json_sha256=raw_hash,source_sha256=sha(effect),evidence=doc.get("evidence"),scope=doc.get("check_scope"),cases={k:v["outcome"] for k,v in cases.items()}))
                    for name,k in sorted(cases.items()):
                        verdict=k["outcome"]; messages=[f.get("message","") for f in k.get("failures",[])]; first=(k.get("failures") or [{}])[0];span=first.get("span",{}); pos=span.get("start") or {}; line=pos.get("line") if isinstance(pos,dict) else None
                        if verdict=="unsupported":
                            add(name+"."+phase,"UNSUPPORTED","; ".join(k.get("unsupported",[])),span.get("path"),line); evidence_layer=False
                        elif changed and name=="guarded_award_replayed":
                            # Without the guard the actual engine must reach precisely the SECOND claim's failing bound(s).
                            matched=any(str(f.get("check","")).startswith("expect.5.") for f in k.get("failures",[]))
                            expected_hook_fail=verdict=="fail" and proc.returncode==1 and matched
                            if not expected_hook_fail: add("duplicate-award.mutation","FAIL",f"Expected repeated-award assertion, got {verdict}; {messages}")
                        elif verdict!="pass" or not k.get("passed"):
                            add(name+"."+phase,"FAIL",verdict+": "+"; ".join(messages),span.get("path"),line);evidence_layer=False
                        elif phase=="positive":
                            add(name,"SIMULATION PASS",f"Foch offline: {len(k['passed'])} assertions; explicit initial state, action and observed result.")
                    if not changed and proc.returncode!=0: evidence_layer=False
                if expected_hook_fail and evidence_layer:
                    add("duplicate-award.triplet","SIMULATION PASS","Guard present: pass; removed: second-claim assertion fails in Foch; restored original bytes: pass. See all three raw runs.")
                else:
                    add("duplicate-award.triplet","FAIL","The full positive → expected duplicate-award failure → recovery contract did not hold.")
                boundary_file=HERE/"fixtures"/"boundaries.txt"
                record["boundary_fixture_sha256"]=sha(boundary_file)
                shutil.copyfile(boundary_file,model/"tests"/"control.txt")
                rdir=evidence/"boundaries"
                proc=call([str(binary),"test",str(model),"--offline","--format","json","--out",str(rdir)],env,min(120,max(1,a.timeout)))
                doc,raw_hash=normalize(rdir,proc,"boundaries",model)
                cases={k["node"]["name"]["named"]:k for k in doc["results"]}
                expected={"unavailable_decision":"not allowed", "unsupported_income":"refuses to approximate"}
                if len(doc["results"])!=len(expected) or set(cases)!=set(expected): raise ValueError("boundary case set mismatch")
                record["runs"].append(dict(phase="boundaries",exit=proc.returncode,raw=str((rdir/"result.json").relative_to(out)),sha256=sha(rdir/"result.json"),original_foch_json_sha256=raw_hash,evidence=doc.get("evidence"),cases={k:v["outcome"] for k,v in cases.items()}))
                for name,part in expected.items():
                    k=cases[name]; reason="; ".join(k["unsupported"]).replace("\t"," ")
                    correct=k["outcome"]=="unsupported" and part in reason and proc.returncode==1
                    add(name, "UNSUPPORTED" if correct else "FAIL", reason if correct else f"Boundary changed; verify before use: {k['outcome']}: {reason}")
    except (OSError,subprocess.TimeoutExpired,RuntimeError) as exc:
        add("interpreter","BLOCKED",str(exc))
    except (ValueError,KeyError,TypeError) as exc:
        add("interpreter.integrity","FAIL",str(exc))
    record["counts"]=dict(Counter(f["status"] for f in findings))
    summary.parent.mkdir(parents=True,exist_ok=True)
    summary.write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(record["counts"],ensure_ascii=False))
    return int(any(f["status"]=="FAIL" for f in findings))
if __name__=="__main__": raise SystemExit(main())
