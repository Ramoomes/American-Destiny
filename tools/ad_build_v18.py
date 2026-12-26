"""Reproduce the full v1.8 QOL packages from published v1.7 EN/RU ZIPs.
Requires Python 3.10+ and Node; no changes to old archives or installed game.
Run from checkout: python tools/ad_build_v18.py --out ../build-v18
"""
import argparse, hashlib, subprocess, tempfile, zipfile
from pathlib import Path, PurePosixPath
ROOT=Path(__file__).resolve().parents[1]
EXPECTED={"EN":"181e7ac8f8d3884143eee08750dfa5e1296ff0a9f914201dc7f04a4b17daae7a","RU":"8632aa15a0f9bd4ecb3ba25d39d8f1225bd54312c373175eeedfb05ec58ea3ac"}
def build(out):
    if out.exists(): raise ValueError("Choose a new output directory")
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        for lang,expected in EXPECTED.items():
            src=ROOT/"releases/lab"/f"AD_1.7_{lang}.zip"
            if hashlib.sha256(src.read_bytes()).hexdigest()!=expected:
                raise ValueError("Unexpected v1.7 source hash "+lang)
            old=tmp/lang/"input";new=tmp/lang/"output";old.mkdir(parents=True)
            with zipfile.ZipFile(src) as z:
                if z.testzip() is not None: raise ValueError("Source CRC failure")
                for info in z.infolist():
                    p=PurePosixPath(info.filename)
                    if p.is_absolute() or ".." in p.parts or "\\" in info.filename or ":" in info.filename:
                        raise ValueError("Unsafe archive path")
                    if not (info.filename=="american_destiny_17_lab.mod" or info.filename.startswith("american_destiny_17_lab/")):
                        raise ValueError("Unexpected file")
                z.extractall(old)
            subprocess.run(["node",str(ROOT/"tools/ad_qol_v18.mjs"),lang,str(old),str(new)],check=True,cwd=ROOT)
            target=tmp/f"AD_1.8_{lang}.zip"
            with zipfile.ZipFile(target,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
                for p in sorted(new.rglob("*")):
                    if p.is_file():
                        info=zipfile.ZipInfo(p.relative_to(new).as_posix(),date_time=(2026,12,26,0,0,0))
                        info.compress_type=zipfile.ZIP_DEFLATED
                        z.writestr(info,p.read_bytes(),compresslevel=9)
            with zipfile.ZipFile(target) as z:
                if z.testzip() is not None or len(z.namelist())!=30: raise ValueError("Output archive invalid")
        out.mkdir(parents=True)
        for p in sorted(tmp.glob("AD_1.8_*.zip")):
            d=out/p.name;d.write_bytes(p.read_bytes());print(hashlib.sha256(d.read_bytes()).hexdigest(),d)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",required=True,type=Path);build(ap.parse_args().out.resolve())
