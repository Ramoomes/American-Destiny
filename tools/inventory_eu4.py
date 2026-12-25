"""Read-only EU4 inventory. Standard library, no network, no game launch.
Writes derived metadata outside game directory; no original content in report.
Usage: python tools/inventory_eu4.py --game "D:\\SteamLibrary\\steamapps\\common\\Europa Universalis IV" --out inventory.json
"""
import argparse, csv, hashlib, json, pathlib, re, sys
P = pathlib.Path
def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""): h.update(chunk)
    return h.hexdigest()
def text(p):
    b=p.read_bytes()
    try: return b.decode("utf-8-sig")
    except UnicodeDecodeError: return b.decode("cp1252", errors="replace")
def inventory(root):
    if not (root/"eu4.exe").is_file() or not (root/"map"/"definition.csv").is_file():
        raise ValueError("Select EU4 install directory containing eu4.exe and map/definition.csv")
    patterns=["map/definition.csv","map/area.txt","map/region.txt","common/tradenodes/*.txt","common/tradegoods/*.txt","common/cultures/*.txt","common/religions/*.txt","common/government_reforms/*.txt","common/government_mechanics/*.txt","common/parliament_issues/*.txt","common/ideas/*.txt","common/colonial_regions/*.txt","common/country_tags/*.txt","common/disasters/*.txt","common/event_modifiers/*.txt","missions/*.txt","decisions/*.txt","events/*.txt","history/provinces/*.txt","dlc/*.dlc","launcher-settings.json","version.txt"]
    files={p.relative_to(root).as_posix():{"bytes":p.stat().st_size,"sha256":sha(p)} for pat in patterns for p in sorted(root.glob(pat)) if p.is_file()}
    ids=[]
    for row in csv.reader(text(root/"map"/"definition.csv").splitlines(),delimiter=";"):
        if len(row)>4 and row[0].isdigit() and int(row[0])>0:
            ids.append({"id":int(row[0]),"name":row[4]})
    # Candidate initial goods, not date-resolved: remove comments and report ambiguous dated assignments.
    goods={}
    for p in sorted((root/"history"/"provinces").glob("*.txt")):
        m=re.match(r"^(\d+)\s*-",p.name)
        if not m: continue
        s=re.sub(r"#.*","",text(p))
        values=re.findall(r"\btrade_goods\s*=\s*\"?([a-zA-Z0-9_]+)\"?",s)
        if values: goods[m.group(1)]={"first_candidate":values[0],"all_distinct":list(dict.fromkeys(values))}
    version={}
    for name in ("launcher-settings.json","version.txt"):
        p=root/name
        if p.is_file():
            if name.endswith(".json"):
                try:
                    d=json.loads(text(p))
                    version.update({k:d[k] for k in ("version","rawVersion","gameVersion") if k in d and isinstance(d[k],str)})
                except ValueError: pass
            else:
                m=re.search(r"\b\d+\.\d+(?:\.\d+){0,2}\b",text(p))
                if m: version["version_txt_candidate"]=m.group()
    return {"schema":1,"version_candidates":version,"installed_dlc_descriptors_not_active":sorted(p.name for p in (root/"dlc").glob("*.dlc")),"province_definition":ids,"province_goods_candidates":goods,"files":files,"limitations":["Menu build/checksum, enabled DLC and GEKS edition/load order must be supplied separately.","Province goods candidates are lexical, not a parsed historical-date snapshot.","No original game files included; report does not include absolute paths.","Trade graph, area membership and exact script keys still require local parsing/verification."]}
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--game",required=True,type=P);a.add_argument("--out",required=True,type=P)
    args=a.parse_args();root=args.game.resolve();out=args.out.resolve()
    if out==root or root in out.parents: raise SystemExit("Output must be outside game directory")
    if out.exists(): raise SystemExit("Output exists; choose a new filename")
    result=inventory(root)
    with out.open("x",encoding="utf-8") as f: json.dump(result,f,ensure_ascii=False,indent=2)
    print("Inventory written; review before sharing. Files:",len(result["files"]),"province IDs:",len(result["province_definition"]))
if __name__=="__main__": main()
