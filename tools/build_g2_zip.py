"""Build an English-only, untested G2 candidate ZIP; never installs it."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"prototype/g2-static"
def build(out):
    if out.exists(): raise FileExistsError(out)
    if ROOT/"prototype" in out.resolve().parents: raise ValueError("Choose output outside prototype")
    name="american_destiny_g2"
    desc='name="American Destiny G2 Static (UNTESTED)"\nsupported_version="1.37.*"\n'
    files=sorted(p for folder in ("missions","events","localisation") for p in (SOURCE/folder).rglob("*") if p.is_file())
    if not files: raise ValueError("No candidate files")
    with ZipFile(out,"x",ZIP_DEFLATED) as z:
        z.writestr(name+".mod",desc+'path="mod/'+name+'"\n')
        z.writestr(name+"/descriptor.mod",desc)
        for p in files: z.write(p,name+"/"+p.relative_to(SOURCE).as_posix())
    with ZipFile(out) as z:
        if z.testzip() is not None: raise ValueError("CRC failure")
    print("UNTESTED candidate:",out,"files:",len(files)+2)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=Path);build(p.parse_args().out)
