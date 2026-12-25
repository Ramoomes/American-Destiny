"""Build a deterministic G2.9 laboratory ZIP from pinned repository blobs.
Run from an ordinary local checkout; never installs or edits EU4. Python 3.12.
"""
import argparse, hashlib, json, re
from pathlib import Path, PurePosixPath
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
def git_sha(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def safe_path(path):
    p=PurePosixPath(path)
    if p.is_absolute() or ".." in p.parts or "\\" in path or not p.parts:
        raise ValueError("Unsafe path "+path)
    return p
def validate(scripts, locales, expected_missions, expected_keys):
    mission_ids=[]; keys=[]; producers=set(); readers=set(); events=set(); event_calls=set()
    for path,data in scripts.items():
        s=data.decode("utf-8-sig")
        s=re.sub(r'#[^\n]*|"(?:\\.|[^"\\])*"',"",s)
        d=0
        for c in s:
            if c=="{": d+=1
            if c=="}": d-=1
            if d<0: raise ValueError("Brace underflow "+path)
        if d: raise ValueError("Brace imbalance "+path)
        if path.startswith("missions/"):
            mission_ids.extend(re.findall(r"^    (ad_[a-z_]+) = \{$",s,re.M))
        producers.update(re.findall(r"set_country_flag\s*=\s*(ad_[a-z0-9_]+)",s))
        readers.update(re.findall(r"has_country_flag\s*=\s*(ad_[a-z0-9_]+)",s))
        if path.startswith("events/"):
            events.update(re.findall(r"^\s{4}id\s*=\s*([\w.]+)",s,re.M))
        event_calls.update(re.findall(r"country_event\s*=\s*\{\s*id\s*=\s*([\w.]+)",s))
    if len(mission_ids)!=expected_missions or len(set(mission_ids))!=expected_missions:
        raise ValueError("Mission count or duplicate ID")
    if readers-producers: raise ValueError("Missing flag producer "+str(sorted(readers-producers)))
    if event_calls-events: raise ValueError("Missing event "+str(sorted(event_calls-events)))
    for path,data in locales.items():
        if not data.startswith(b"\xef\xbb\xbf"): raise ValueError("Missing BOM "+path)
        lines=data.decode("utf-8-sig").splitlines()
        if not lines or lines.pop(0).strip()!="l_english:": raise ValueError("Wrong localisation header "+path)
        for line in lines:
            if not line.strip() or line.lstrip().startswith("#"): continue
            match=re.fullmatch(r'\s*([a-zA-Z0-9_.-]+):\d*\s+"[^"]*"\s*',line)
            if not match: raise ValueError("Invalid localisation line "+path)
            keys.append(match[1])
    if len(keys)!=expected_keys or len(set(keys))!=len(keys): raise ValueError("Localisation count/duplicate")
    if any(m+s not in keys for m in mission_ids for s in ("_title","_desc")):
        raise ValueError("Missing mission localisation")
    return len(mission_ids),len(keys)
def load_language(root,manifest,language):
    payload={}
    for entry in manifest["languages"][language]:
        source=safe_path(entry["source"]);dest=safe_path(entry["dest"]).as_posix()
        if dest in payload: raise ValueError("Duplicate "+dest)
        data=(root/source).read_bytes()
        if git_sha(data)!=entry["sha"]: raise ValueError("Source changed "+str(source))
        payload[dest]=data
    return payload
def build(output,language,root=ROOT):
    manifest=json.loads((root/"data/g29-assembly-manifest.json").read_text("utf-8"))
    if output.exists(): raise ValueError("Choose a new output")
    payload=load_language(root,manifest,language)
    scripts={p:v for p,v in payload.items() if p.endswith(".txt")}
    locales={p:v for p,v in payload.items() if p.endswith(".yml")}
    if len(scripts)+len(locales)!=len(payload): raise ValueError("Unexpected payload file")
    missions,keys=validate(scripts,locales,manifest["missions"],manifest["localisation_keys_per_language"])
    name=manifest["mod_id"]
    desc=f'name="American Destiny G2.9 LAB {language} (UNTESTED)"\nversion="0.9.1-lab"\nsupported_version="1.37.5.*"\n'
    entries={name+".mod":(desc+f'path="mod/{name}"\n').encode(),name+"/descriptor.mod":desc.encode()}
    entries.update({name+"/"+p:data for p,data in payload.items()})
    with ZipFile(output,"x",compression=ZIP_DEFLATED,compresslevel=9) as z:
        for p,data in sorted(entries.items()):
            info=ZipInfo(p,date_time=(2026,12,26,0,0,0)); info.compress_type=ZIP_DEFLATED;info.external_attr=0o100644<<16
            z.writestr(info,data,compresslevel=9)
    with ZipFile(output) as z:
        if z.testzip() is not None: raise ValueError("CRC failure")
    return {"missions":missions,"localisation_keys":keys,"payload":len(payload),"sha256":hashlib.sha256(output.read_bytes()).hexdigest(),"runtime":"NOT TESTED"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--language",choices=["EN","RU"],required=True)
    args=p.parse_args();print(json.dumps(build(args.out,args.language),indent=2))
