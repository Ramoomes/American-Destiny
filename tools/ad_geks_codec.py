"""Encode normal Russian localisation for owner GEKS LITE glyph mapping.
Decode is intended for GEKS text: accented Latin can be ambiguous.
Keep normal UTF-8 originals. No modifications to game/workshop files.
"""
import argparse, json, re
from pathlib import Path
MAP = Path(__file__).resolve().parents[1] / "data/geks-lt-20261226-map.json"
ALPHABET = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя"
LINE = re.compile(r'^(\s*[\w.\-]+\s*:\s*\d*\s*")(.*)("\s*(?:#.*)?)$')
TOKEN = re.compile(r'(\$[^$\r\n]+\$|\[[^\]\r\n]+\]|£[^£\r\n]+£|§.|\\.)')
def mapping():
    m = json.loads(MAP.read_text(encoding="utf-8-sig"))
    if set(m) != set(ALPHABET) or len(set(m.values())) != 66:
        raise ValueError("Incomplete or ambiguous glyph mapping")
    return m
def convert(text, m, mode):
    tab = {ord(k):chr(v) for k,v in m.items()} if mode=="encode" else {v:k for k,v in m.items()}
    out=[]
    # GEKS codes include vertical tab: never use splitlines().
    for i,line in enumerate(text.split("\n"),1):
        a=LINE.fullmatch(line.rstrip("\r"))
        if not a:
            if line.strip() and not line.lstrip().startswith("#") and not re.fullmatch(r"\s*l_\w+:\s*",line):
                raise ValueError(f"Unsupported localisation syntax, line {i}")
            out.append(line);continue
        fragments=TOKEN.split(a[2]); converted=[]
        for j,p in enumerate(fragments):
            if j%2:
                if mode=="encode" and any(c in ALPHABET for c in p): raise ValueError(f"Cyrillic in protected token, line {i}")
                converted.append(p);continue
            if mode=="encode":
                missing=sorted({c for c in p if "\u0400" <= c <= "\u052f" and c not in m})
                if missing: raise ValueError(f"Unverified Cyrillic, line {i}: {missing}")
            converted.append(p.translate(tab))
        out.append(a[1]+"".join(converted)+a[3]+("\r" if line.endswith("\r") else ""))
    return "\n".join(out)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["encode","decode"])
    p.add_argument("source",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args();m=mapping();src=a.source;dst=a.out
    if dst.exists(): raise ValueError("Output must be a new path")
    if src.is_dir() and dst.resolve().is_relative_to(src.resolve()): raise ValueError("Output must be outside source")
    inputs=sorted(src.rglob("*.yml")) if src.is_dir() else [src]
    if not inputs: raise ValueError("No YAML files")
    staged=[]
    for f in inputs:
        txt=f.read_bytes().decode("utf-8-sig")
        target=dst/f.relative_to(src) if src.is_dir() else dst
        staged.append((target,convert(txt,m,a.mode).encode("utf-8-sig")))
    for target,data in staged:
        target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    print(f"Converted {len(staged)} files. Sources unchanged.")
if __name__=="__main__": main()
