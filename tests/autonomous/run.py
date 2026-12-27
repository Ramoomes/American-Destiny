#!/usr/bin/env python3
"""American Destiny: read-only autonomous test orchestrator. Not an EU4 engine."""
from __future__ import annotations
import argparse, collections, hashlib, json, os, re, shutil, stat, subprocess, sys, tempfile, time, zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

HERE=Path(__file__).resolve().parent
STATUSES={"STATIC PASS","SIMULATION PASS","FAIL","UNSUPPORTED","BLOCKED","NOT TESTED"}
EDITION_RE=re.compile(r"^American_Destiny_(?P<version>\d+\.\d+)_(?P<edition>EN_Safe|EN_Experimental|RU_GEKS_Safe|RU_GEKS_Experimental)\.zip$")
EDITIONS = ("EN_Safe","EN_Experimental","RU_GEKS_Safe","RU_GEKS_Experimental")
MAX_FILE=64*1024*1024
MAX_ARCHIVE_UNPACKED=256*1024*1024

def sha(path:Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def finding(category,status,check,file="",line=0,message=""):
    assert status in STATUSES
    return dict(category=category,status=status,check=check,file=str(file),line=line,message=message)

def safe_extract(package:Path,target:Path):
    """Reject traversal, case-fold duplicates, symlinks, encrypted ZIP and oversized payload."""
    with zipfile.ZipFile(package) as z:
        seen=set(); total=0
        for i in z.infolist():
            p=PurePosixPath(i.filename.replace("\\","/"))
            if not i.filename or "\\" in i.filename or p.is_absolute() or ".." in p.parts or ":" in i.filename or any(ord(c)<32 for c in i.filename):
                raise ValueError(f"unsafe archive member: {i.filename!r}")
            rel=p.as_posix().rstrip("/"); key=rel.casefold()
            if key in seen:raise ValueError(f"duplicate archive path (case insensitive): {rel}")
            seen.add(key)
            if stat.S_ISLNK(i.external_attr>>16) or i.flag_bits&1:raise ValueError("symlink/encrypted member: "+rel)
            total+=i.file_size
            if i.file_size>MAX_FILE or total>MAX_ARCHIVE_UNPACKED:raise ValueError("archive size bound exceeded")
        bad=z.testzip()
        if bad:raise ValueError("CRC failure: "+bad)
        for i in z.infolist():
            p=target/PurePosixPath(i.filename.replace("\\","/"))
            if i.is_dir():p.mkdir(parents=True,exist_ok=True)
            else:
                p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(i) as src,p.open("xb") as dest:shutil.copyfileobj(src,dest,1024*1024)
        return len(seen),total

def locate_mod(extracted:Path)->Path:
    choices=[d.parent for d in extracted.rglob("missions") if d.is_dir() and (d.parent/"common").is_dir() and (d.parent/"events").is_dir()]
    if len(choices)!=1:raise ValueError("expected one game payload root; found "+str([str(x.relative_to(extracted)) for x in choices]))
    return choices[0]

def manifest(path:Path):
    out={}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip() or line.startswith("#"):continue
        p=line.split(maxsplit=1)
        if len(p)!=2 or not re.fullmatch(r"[a-fA-F0-9]{64}",p[0]):raise ValueError("invalid manifest: "+line)
        rel=p[1].lstrip("*").strip()
        if rel in out:raise ValueError("duplicate manifest path: "+rel)
        out[rel]=p[0].lower()
    return out

def invoke_group(name,script,root,report_dir,args,timeout):
    report=report_dir/(name+".json");log=report_dir/(name+".log")
    # Never accept a stale JSON from a prior interrupted run.
    if report.exists():report.unlink()
    if not script.is_file():return [finding(name,"BLOCKED","adapter_exists",message=f"Missing {script.name}")]
    cmd=[sys.executable,str(script),"--root",str(root),"--json",str(report),*args]
    try:
        x=subprocess.run(cmd,cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",timeout=timeout)
        log.write_text(x.stdout,encoding="utf-8")
    except subprocess.TimeoutExpired as exc:
        log.write_text(str(exc.stdout or ""),encoding="utf-8");return [finding(name,"BLOCKED","timeout",message=f"Exceeded {timeout}s")]
    except OSError as exc:
        return [finding(name,"BLOCKED","launch",message=str(exc))]
    if not report.is_file():return [finding(name,"FAIL","adapter_report",message=f"Adapter exited {x.returncode} without JSON; see {log.name}")]
    try:
        data=json.loads(report.read_text(encoding="utf-8"));rows=data["findings"]
        if not isinstance(rows,list):raise ValueError("findings must be array")
        for f in rows:
            if not isinstance(f,dict) or f.get("status") not in STATUSES or not f.get("check"):raise ValueError("invalid finding schema")
            f.setdefault("category",name);f.setdefault("file","");f.setdefault("line",0);f.setdefault("message","")
        if x.returncode!=0 and not any(f["status"]=="FAIL" for f in rows):rows.append(finding(name,"FAIL","adapter_exit",message=f"Nonzero exit {x.returncode} unaccounted for"))
        if x.returncode==0 and any(f["status"]=="FAIL" for f in rows):rows.append(finding(name,"FAIL","adapter_exit",message="Adapter failed findings but zero exit"))
        return rows
    except (ValueError,KeyError,TypeError,OSError) as exc:return [finding(name,"FAIL","adapter_report",message=f"Malformed report: {exc}")]

def summarize(rows):
    return dict(collections.Counter(f["status"] for f in rows))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=HERE.parents[1] if HERE.name=="autonomous" else Path.cwd())
    p.add_argument("--package",type=Path,action="append",help="Explicit generated ZIP(s), or all four matching the selected version")
    p.add_argument("--version",choices=("2.2","2.3","2.4"),default="2.4",help="Select the payload version. Historical checks require explicit 2.2 or 2.3.")
    p.add_argument("--manifest",type=Path,help="Override archive SHA256SUMS. Default: v22, v23 or v24/SHA256SUMS according to the selected version.")
    p.add_argument("--group",choices=["archive","script","graphics","regression","offline","all"],default=None,action="append")
    p.add_argument("--out",type=Path,default=Path("test-results/autonomous"))
    p.add_argument("--timeout",type=int,default=120)
    p.add_argument("--base-game",type=Path);p.add_argument("--geks",type=Path)
    p.add_argument("--state",type=Path,help="Optional genuine v2.2 Helper state.json")
    p.add_argument("--diagnostics",type=Path,help="Optional genuine redacted diagnostics ZIP")
    p.add_argument("--foch",type=Path,help="Pinned Foch executable; offline control and candidate-script cases")
    p.add_argument("--previous",type=Path,help="Prior aggregate report.json to compare by stable finding identity")
    a=p.parse_args()
    if a.version!="2.2" and (a.state or a.diagnostics):p.error("--state/--diagnostics refer to v2.2 only; do not attach an old receipt to later versions.")
    repo=a.repo.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    groups=set(a.group or ["all"]); groups={"archive","script","graphics","regression","offline"} if "all" in groups else groups
    if not groups:groups={"archive","script","graphics","regression","offline"}
    needs_packages=bool(groups-{"offline"}) or a.version!="2.2"
    slug="v"+a.version.replace(".","")
    packages=([x.resolve() for x in a.package] if a.package else sorted(p for p in (repo/"dist").glob("American_Destiny_"+a.version+"_*.zip") if EDITION_RE.fullmatch(p.name))) if needs_packages else []
    rows=[];reports=[];start=time.monotonic()
    manifest_path=(a.manifest or repo/slug/"SHA256SUMS").resolve()
    expected={}
    if needs_packages:
      try:expected=manifest(manifest_path)
      except (OSError,ValueError) as exc:rows.append(finding("archive","BLOCKED","provenance_manifest",message=str(exc)))
      if not packages:rows.append(finding("archive","BLOCKED","package_discovery",message="No selected package ZIPs"))
    if needs_packages and a.version!="2.2":
      expected_names={f"American_Destiny_{a.version}_{ed}.zip" for ed in EDITIONS}
      names=[p.name for p in packages]
      miss=expected_names-set(names)
      invalid=set(names)-expected_names
      if invalid or len(names)!=len(set(names)) or (not a.package and miss):
        rows.append(finding("archive","FAIL","candidate.edition_set",message=f"missing={sorted(miss)}; noncandidate={sorted(invalid)}; duplicate={len(names)!=len(set(names))}"))
      # Even when a user explicitly selects a single package, never treat other releases as candidate evidence.
      packages=[p for p in packages if p.name in expected_names]
    for package in packages:
      edition=EDITION_RE.fullmatch(package.name);edition=edition.group("edition") if edition else package.stem
      ed_dir=out/re.sub(r"[^\w.-]+","_",edition);ed_dir.mkdir(exist_ok=True)
      rr=[]; digest=None
      try:
        if not package.is_file():raise FileNotFoundError(package)
        digest=sha(package)
        try:rel=package.relative_to(repo).as_posix()
        except ValueError:rel=package.name
        want=expected.get(rel,expected.get("dist/"+package.name,expected.get(package.name)))
        if want and want!=digest:rr.append(finding("archive","FAIL","published_sha256",package.name,message=f"expected {want}, got {digest}"))
        elif want:rr.append(finding("archive","STATIC PASS","published_sha256",package.name,message=digest))
        else:rr.append(finding("archive","FAIL" if a.version!="2.2" else "BLOCKED","published_sha256",package.name,message="No matching published manifest entry"))
        with tempfile.TemporaryDirectory(prefix="ad_audit_") as d:
          target=Path(d)
          n,b=safe_extract(package,target);rr.append(finding("archive","STATIC PASS","zip_crc_safe_paths",package.name,message=f"{n} members; {b} uncompressed bytes"))
          mod=locate_mod(target);rr.append(finding("archive","STATIC PASS","single_payload_root",message=str(mod.relative_to(target))))
          if a.version!="2.2":
            from candidate import verify_layout
            rr+=verify_layout(target,mod,package,edition,a.version)
          # If archive hash fails, still audit the isolated payload; it must not be reported as a verified published archive.
          adapters={
             "script":(HERE/"script"/"static.py",[]),
             "graphics":(HERE/"graphics"/"audit.py",["--edition",edition,"--release",a.version]+(["--geks-map",str(repo/"data/geks-lt-20261226-map.json")] if (repo/"data/geks-lt-20261226-map.json").is_file() else [])+(["--art-registry",str(repo/slug/"visual.csv")] if (repo/slug/"visual.csv").is_file() else [])),
             "regression":(HERE/"regression"/"check.py",(["--vanilla",str(a.base_game.resolve())] if a.base_game else [])+(["--geks",str(a.geks.resolve())] if a.geks else [])),
          }
          for name,(adapter,extra) in adapters.items():
            if name in groups:rr+=invoke_group(name,adapter,mod,ed_dir,extra,a.timeout)
          if "offline" in groups and a.version!="2.2":
            rr+=invoke_group("foch_candidate",HERE/"experimental"/"foch"/"real_cases.py",mod,ed_dir,(["--foch",str(a.foch.resolve())] if a.foch else [])+(["--government"] if a.version=="2.4" else []),a.timeout)
      except (OSError,ValueError,zipfile.BadZipFile,RuntimeError) as exc:rr.append(finding("archive","FAIL","extract_or_structure",package.name,message=str(exc)))
      for item in rr:item["edition"]=edition
      rows+=rr;reports.append(dict(edition=edition,package=package.name,sha256=digest,counts=summarize(rr)))
    # Separate baseline-wide check of published ZIPs + Helper embedding; this
    # is read-only, not the older generator which rewrites dist in place.
    if "regression" in groups and a.version=="2.2" and (repo/"v22"/"SHA256SUMS").is_file():
      extras=(["--state",str(a.state.resolve())] if a.state else [])+(["--diagnostics",str(a.diagnostics.resolve())] if a.diagnostics else [])
      r=invoke_group("release_integrity",HERE/"regression"/"check.py",repo,out,extras,a.timeout)
      for f in r:f["edition"]="REPOSITORY"
      rows+=r
    if "offline" in groups:
      # separate existing offline tool only; never simulate unsupported effects ourselves.
      rows+=invoke_group("offline",HERE/"experimental"/"foch"/"run.py",repo,out,(["--foch",str(a.foch.resolve())] if a.foch else []),a.timeout)
    if a.base_game is None:rows.append(finding("compatibility","BLOCKED","eu4_reference_base",message="No authorized EU4 1.37.5 file baseline supplied; no engine or full command/scope validation"))
    if a.geks is None:rows.append(finding("compatibility","BLOCKED","geks_reference_base",message="No authorized GEKS mod file baseline supplied; full conflict comparison not confirmed"))
    rows.append(finding("engine","NOT TESTED","engine_and_visual",message="EU4 not installed/launched (explicit scope); no engine or visual pass asserted"))
    if a.previous:
      def ident(f):return tuple(str(f.get(k,"")) for k in ("edition","category","check","file","line","message"))
      prior={ident(f) for f in json.loads(a.previous.read_text())["findings"] if f["status"]=="FAIL"}
      now={ident(f) for f in rows if f["status"]=="FAIL"}
      def resolved_eligible(f):
        # A failed archived check cannot be called resolved if the evidence source never ran.
        return any(row.get("edition")==f.get("edition") and row.get("category")==f.get("category") and
                   row.get("check")==f.get("check") and (not f.get('file') or row.get('file')==f['file']) and row.get("status") in ("STATIC PASS","SIMULATION PASS") for row in rows)
      prevdoc=json.loads(a.previous.read_text())
      unresolved_unobserved={ident(f) for f in prevdoc["findings"] if f.get("status")=="FAIL" and not resolved_eligible(f)}-now
      diff=dict(unobserved_previous_failures=len(unresolved_unobserved),new_failures=len(now-prior),retained_failures=len(now&prior),resolved_failures=len(prior-now-unresolved_unobserved))
    else:diff=None
    report=dict(schema_version=2,release_version=a.version,groups=sorted(groups),utc=datetime.now(timezone.utc).isoformat(),seconds=round(time.monotonic()-start,3),packages=reports,counts=summarize(rows),findings=rows,comparison=diff,engine_started=False)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    lines=[f"# American Destiny {a.version} autonomous test run","",f"UTC: {report['utc']}",f"Time: {report['seconds']} s","", "## Counts"]+[f"- {k}: {v}" for k,v in sorted(report["counts"].items())]+["","## Findings (non-pass)"]
    lines+=[f"- {f['status']} [{f.get('edition','global')}/{f.get('category','')}/{f['check']}] {f.get('file','')}:{f.get('line',0)} {f.get('message','')}" for f in rows if not f["status"].endswith("PASS")]
    (out/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps(report["counts"],ensure_ascii=False));print(out/"REPORT.md")
    return 1 if report["counts"].get("FAIL") else 2 if needs_packages and not packages else 0

if __name__=="__main__":raise SystemExit(main())
