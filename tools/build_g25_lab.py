"""Assemble an explicit experimental playset ZIP, no game installation.
Only repository-authored scripts; never include the trade patch or vanilla source.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse, hashlib, json, re
ROOT=Path(__file__).resolve().parents[1]
MODULES={"native":"g2-native","companies":"g2-lab-v05-companies","v04":"g2-lab-v04","diplomacy":"g2-lab-v05-diplomacy"}
def build(output, language, selected):
    if output.exists(): raise ValueError("Choose a new output")
    if "native" not in selected or len(set(selected))!=len(selected): raise ValueError("Native pilot required once; duplicates forbidden")
    files={};keys=set()
    for name in selected:
        root=ROOT/"prototype"/MODULES[name]
        for folder in ("missions","decisions","events","common/event_modifiers", "localisation" if language=="EN" else "geks-source"):
            for p in sorted((root/folder).glob("*")):
                if not p.is_file(): continue
                if p.suffix not in (".txt",".yml"): raise ValueError("Unexpected file "+str(p))
                rel=p.relative_to(root).as_posix().replace("geks-source/","localisation/",1)
                if rel in files: raise ValueError("Path collision "+rel)
                data=p.read_bytes()
                if p.suffix==".yml":
                    if not data.startswith(b"\xef\xbb\xbf"): raise ValueError("Missing BOM "+rel)
                    lines=data.decode("utf-8-sig").splitlines()
                    if lines[0].strip()!="l_english:": raise ValueError("Wrong localisation header "+rel)
                    for line in lines[1:]:
                        if not line.strip() or line.lstrip().startswith("#"): continue
                        match=re.match(r"\s*([a-zA-Z0-9_.-]+):\d*\s+\"",line)
                        if not match: raise ValueError("Invalid localisation "+rel)
                        if match[1] in keys: raise ValueError("Duplicate key "+match[1])
                        keys.add(match[1])
                files[rel]=data
        if not root.is_dir(): raise ValueError("Missing module "+name)
    if not files: raise ValueError("No files")
    name="american_destiny_g25_lab"
    desc='name="American Destiny G2.5 LAB '+language+' (UNTESTED)"\nsupported_version="1.37.*"\n'
    with ZipFile(output,"x",ZIP_DEFLATED) as z:
        z.writestr(name+".mod",desc+'path="mod/'+name+'"\n')
        z.writestr(name+"/descriptor.mod",desc)
        for rel,data in sorted(files.items()): z.writestr(name+"/"+rel,data)
    with ZipFile(output) as z:
        if z.testzip() is not None: raise ValueError("CRC failure")
    return {"modules":selected,"language":language,"script_and_loc_files":len(files),"loc_keys":len(keys),"sha256":hashlib.sha256(output.read_bytes()).hexdigest(),"runtime":"NOT TESTED"}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",required=True,type=Path);p.add_argument("--language",choices=["EN","RU"],required=True)
    p.add_argument("--modules",nargs="+",choices=MODULES,required=True)
    args=p.parse_args();print(json.dumps(build(args.out,args.language,args.modules),indent=2))
