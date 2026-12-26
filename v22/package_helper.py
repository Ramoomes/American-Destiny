"""Run from repository root after building both profiles."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
root='American_Destiny_2.2_Test_Helper'
home=Path('v22/helper')
build=Path('dist/American_Destiny_2.2_RU_GEKS_Safe.zip')
sums=Path('v22/SHA256SUMS').read_bytes()
assert (sha256(build.read_bytes()).hexdigest()+'  '+build.as_posix()).encode() in sums
(home/'SHA256SUMS').write_bytes(sums)
out=Path('dist')/(root+'.zip')
with ZipFile(out,'w') as z:
    for p in [home/x for x in ('Helper.py','Test.cmd','START.md','SHA256SUMS')]+[build]:
        data=p.read_bytes()
        if p.suffix=='.cmd':data=data.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
        z.writestr(ZipInfo(root+'/'+p.name),data,compress_type=ZIP_DEFLATED)
with ZipFile(out) as z:
    assert z.testzip() is None and z.read(root+'/'+build.name)==build.read_bytes()
    print(out,sha256(out.read_bytes()).hexdigest())
