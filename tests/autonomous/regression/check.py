#!/usr/bin/env python3
"""American Destiny: release payload, persisted installation receipt, and bounded overlay check."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
from package import MOD, digest, inventory, record, release, relname

ROOTS = {"common","events","decisions","missions","interface","localisation","localization","gfx",
         "history","map","music","sound","flags","script","tutorial","dlc","customizable_localization"}
TOP_DEFS={"common/event_modifiers":"modifier","common/static_modifiers":"static_modifier",
          "common/scripted_triggers":"scripted_trigger","common/scripted_effects":"scripted_effect",
          "common/government_reforms":"government_reform","common/governments":"government",
          "common/disasters":"disaster","common/estates":"estate","common/buildings":"building"}
LEX = re.compile(r'#[^\n]*|"(?:[^"\\]|\\.)*"|[{}=]|[^\s{}="#]+')
BARE = re.compile(r"[A-Za-z0-9_.:-]+\Z")
FILE_LIMIT=12*1024*1024

def relevant(p):
    return p.split("/")[0].lower() in ROOTS

def mod_root(root):
    if (root/MOD/"descriptor.mod").is_file(): return root/MOD
    return root

def readtext(p):
    b=p.read_bytes()
    try: return b.decode("utf-8-sig")
    except UnicodeDecodeError: return b.decode("latin-1")

def defs(rel,p):
    low=rel.lower()
    if p.suffix.lower() not in {".txt",".gfx",".yml"}: return []
    folder=low.rsplit("/",1)[0]
    isloc=folder.partition("/")[0] in ("localisation","localization")
    if not(isloc or folder in TOP_DEFS or folder in ("decisions","events","missions","interface")): return []
    if p.stat().st_size>FILE_LIMIT: raise ValueError(f"definition file exceeds {FILE_LIMIT} bytes: {rel}")
    text=readtext(p); found=[]
    if isloc:
        lang=None
        for idx,line in enumerate(text.splitlines(),1):
            if not lang:
                m=re.match(r"^\s*(l_[A-Za-z_]+):\s*(?:#.*)?$",line)
                if m: lang=m[1]
            elif (m:=re.match(r'^\s*([\w.\-]+):\d*\s+"',line)):
                found.append(("localisation."+lang,m[1],rel,idx))
        return found
    stack=[]; word=""; wordline=0; assignment=None; line=1; last=0
    for m in LEX.finditer(text):
        line+=text.count("\n",last,m.start()); last=m.start()
        token=m[0]
        if token.startswith("#"):continue
        if token=="=":
            assignment=(word,wordline);word="";continue
        if token=="{":
            key,keyline=assignment if assignment else ("",line)
            scope=None
            if BARE.fullmatch(key):
                if not stack and folder in TOP_DEFS: scope=TOP_DEFS[folder]
                elif not stack and folder=="missions": scope="mission_series"
                elif stack==["country_decisions"] and folder=="decisions": scope="decision"
            if scope: found.append((scope,key,rel,keyline))
            stack.append(key);assignment=None;word="";continue
        if token=="}":
            if stack: stack.pop()
            assignment=None;word="";continue
        val=token.strip('"')
        if assignment:
            key,_=assignment;scope=None
            if folder=="events" and key=="id" and stack in (["country_event"],["province_event"]):scope="event"
            if folder=="interface" and key=="name" and len(stack)==2 and stack[0].lower()=="spritetypes" and stack[1].lower().endswith("spritetype"):scope="sprite"
            if scope and BARE.fullmatch(val): found.append((scope,val,rel,line))
            assignment=None
        word=val;wordline=line
    return found

def index(root):
    files={}; pairs=defaultdict(list);errors=[]
    for folder in sorted(root.iterdir()):
        if folder.name.lower() not in ROOTS: continue
        if folder.is_symlink(): errors.append((folder.name,"Symlinked game content is out of scope."));continue
        if not folder.is_dir(): continue
        for p in sorted(folder.rglob("*")):
            r=p.relative_to(root).as_posix()
            if p.is_symlink():errors.append((r,"Symlink ignored."));continue
            if not p.is_file():continue
            if not relname(r): errors.append((r,"Unsafe or nonportable relative path."));continue
            k=r.casefold()
            if k in files: errors.append((r,"Case-insensitive game path aliases "+files[k]));continue
            files[k]=r
            try:
                for scope,name,r,n in defs(r,p):pairs[(scope,name)].append((r,n))
            except (OSError,ValueError) as e:errors.append((r,str(e)))
    return files,pairs,errors

def source(root,kind):
    if root is None or not root.is_dir():return None,"not supplied/available"
    if kind=="vanilla":
        for fn in ("launcher-settings.json","version.txt","game_version.txt"):
            p=root/fn
            if not p.is_file() or p.is_symlink():continue
            if fn.endswith(".json"):
                try:
                    obj=json.loads(readtext(p))
                    v=" ".join(str(obj[k]) for k in ("version","gameVersion","rawVersion") if k in obj)
                except (OSError,ValueError,TypeError):continue
            else:v=readtext(p)
            if not re.search(r"(?<![\d.])1\.37\.5(?![\d.])",v):continue
            if all((root/x).is_dir() and any((root/x).glob("*.txt")) for x in ("missions","events")):
                return root,fn+" identifies 1.37.5; readable missions and events present."
        return None,"No target-version evidence (1.37.5) together with both missions and events."
    p=root/"descriptor.mod"
    if not p.is_file() or p.is_symlink():return None,"No GEKS LITE descriptor."
    if not re.search(r'(?im)^\s*name\s*=\s*"[^"\n]*(?:geks[^"\n]*lite|lite[^"\n]*geks|гекс[^"\n]*лайт)[^"\n]*"',readtext(p)):
        return None,"Descriptor does not identify GEKS LITE."
    if not any(any((root/d).rglob("*.yml")) for d in ("localisation","localization")):
        return None,"No GEKS localisation payload."
    return root,"Named GEKS LITE descriptor and a localisation payload found."

def compare(mod,vanilla,geks,allow,out):
    def put(status,check,rel,msg,line=None):record(out,"compatibility",status,check,rel,msg,line)
    if not (mod/"descriptor.mod").is_file() or not any((mod/d).is_dir() for d in ROOTS):
        put("BLOCKED","compat.mod_root",".","No unpacked EU4 mod root with a descriptor and content; compare an edition separately.")
        return
    mf,md,me=index(mod)
    if not mf:
        put("BLOCKED","compat.mod_root",".","No readable content to compare.");return
    for r,e in me:put("FAIL","compat.mod_index",r,e)
    for (kind,key),locations in sorted(md.items()):
        if len(locations)>1:
            first,n=locations[0]
            for r,line in locations[1:]:
                put("FAIL","compat.duplicate_id",r,f"Duplicate {kind} {key}; first at {first}:{n}.",line)
    if not me and not any(len(v)>1 for v in md.values()):
        put("STATIC PASS","compat.duplicate_id",".",f"{len(md)} distinct keys in supported definition namespaces; no duplicate keys there.")
    dp=mod/"descriptor.mod"
    for i,line in enumerate(readtext(dp).splitlines(),1):
        m=re.match(r'^\s*replace_path\s*=\s*"([^"]+)"',line)
        if m:put("FAIL","compat.replace_path","descriptor.mod","Broad replacement requires individual review: "+m[1],i)
    for kind,reference in [("vanilla",vanilla),("geks",geks)]:
        prefix="compat."+kind
        ref,why=source(reference,kind)
        if ref is None:put("BLOCKED",prefix,".",why);continue
        rf,rd,reasons=index(ref)
        if not rf:put("BLOCKED",prefix,".","No reference content indexed.");continue
        for r,e in reasons:put("BLOCKED",prefix+".index",r,e)
        conflicts=0;allowed=0;matches=0
        for k in sorted(set(mf)&set(rf)):
            a,b=mf[k],rf[k]
            ah,bh=digest(mod/a),digest(ref/b)
            if ah==bh:matches+=1;continue
            entry=allow.get((kind,a))
            if entry==(bh,ah):allowed+=1;continue
            put("FAIL",prefix+".path_override",a,"Different bytes would shadow reference file "+b+"; review exact digest pair, not a runtime incompatibility verdict.");conflicts+=1
        for ident in sorted(md.keys()&rd.keys()):
            for a,line in md[ident]:
                for b,ln in rd[ident]:
                    # Same-file overlaps are carried by the path finding or exact-byte exception.
                    if a.casefold()==b.casefold():continue
                    put("FAIL",prefix+".id_collision",a,
                        f"Potential cross-file {ident[0]} collision: {ident[1]} at {b}:{ln} in {kind}.",line);conflicts+=1
        if not conflicts and not reasons and not me:
            put("STATIC PASS",prefix,".",f"{why} {len(mf)}/{len(rf)} mod/reference files; {matches} identical paths, {allowed} approved exact overrides. Only enumerated paths and namespaces compared; not engine compatibility.")
    put("UNSUPPORTED","compat.engine",".","No engine/load-order/GUI, DLC archives, savegame, or runtime merge semantics validated.")

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,required=True,help="repository or unpacked/installed mod")
    ap.add_argument("--vanilla",type=Path,help="legally supplied unpacked EU4 1.37.5 data")
    ap.add_argument("--geks",type=Path,help="unpacked GEKS LITE root with descriptor")
    ap.add_argument("--state",type=Path,help="separately retained v2.2 Helper state.json after installation")
    ap.add_argument("--diagnostics",type=Path,help="optional redacted AD22_Diagnostics_*.zip, read only report.json/error.log")
    ap.add_argument("--allow",type=Path,help="reviewed array of {reference,path,reference_sha256,mod_sha256}")
    ap.add_argument("--json",type=Path,required=True)
    a=ap.parse_args(argv);out=[]
    try:
        root=a.root.resolve()
        if not root.is_dir():raise ValueError("root not a directory")
        allow={}
        if a.allow:
            from package import HEX
            for row in json.loads(a.allow.read_text(encoding="utf-8")):
                k=(row["reference"],row["path"]);v=(row["reference_sha256"],row["mod_sha256"])
                if k[0] not in ("geks","vanilla") or not relname(k[1]) or k in allow or not all(HEX.fullmatch(x) for x in v):
                    raise ValueError("invalid/multiple allowlist row")
                allow[k]=v
        if (root/"v22").is_dir() or (root/"dist").is_dir():release(root,out)
        else:record(out,"package","NOT TESTED","release.archives",".","Not repository root; run separately on the pinned repository for archive provenance.")
        if a.state:inventory(mod_root(root),a.state,out)
        else:record(out,"package","BLOCKED","install.inventory",".","Independent post-install state.json and actual installed pair not supplied. A release archive does not certify an installation.")
        if a.diagnostics:
            import diagnostics
            diagnostics.check(a.diagnostics,out)
        else:record(out,"historical_diagnostics","BLOCKED","diagnostics.input","diagnostics.zip","Original v2.2 Helper report/error.log not supplied. Historical symptoms are not independent engine evidence.")
        compare(mod_root(root),a.vanilla,a.geks,allow,out)
    except (OSError,ValueError,TypeError,KeyError) as e:
        record(out,"package","BLOCKED","check.inputs",".",str(e))
    a.json.parent.mkdir(parents=True,exist_ok=True)
    a.json.write_text(json.dumps({"schema_version":1,"findings":out},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(" | ".join(f"{s}: {sum(f['status']==s for f in out)}" for s in sorted({f['status'] for f in out})))
    return 1 if any(f["status"]=="FAIL" for f in out) else 0

if __name__=="__main__":sys.exit(main())
