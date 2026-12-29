"""One offline Test Helper bundle from the exact public project files; no game data."""
import argparse,hashlib,zipfile,sys
from pathlib import Path
from context import ROOT,zip_bytes,write_immutable,checksum_manifest
from integrate import HERE

# Only code actually needed by the local adapter and its explicit provenance. No raw diagnostics, cache, game host or saves.
REQUIRED=['g13/README.md','g13/Test.cmd','g13/PACKAGE.md','g13/context.py','g13/dev2.py','g13/lifecycle.py','g13/reconstruction.py','g13/ideas.py','g13/integrate.py','g13/helper.py','v24/transactions.json','v24/SHA256SUMS','v24/package.py','v24/domain.py','v24/congress.py','v24/states.py','v24/verify.py','v24/pilot.py','v24/install.py','v23/build.py','v23/SHA256SUMS','g10/panel.py','g11/panel.py','g11/native.py','g11/options.py','g11/balance.py','g11/stage.py','g11/union.py','g11/recovery.py','g12/common12.py','g12/stage12.py','g12/conflict.py','g12/peace.py','g12/domestic.py','data/geks-lt-20261226-map.json','data/state-anchors-v03.json','tools/ad_geks_codec.py','tests/autonomous/script/static.py','docs/g12/ideas.csv','docs/g12/ideas.xlsx','docs/g12/external.csv','docs/g12/reforms.csv','docs/g12/estates.csv','docs/g12/TESTS.md','docs/g12/REPORT.md','docs/g11/countries.csv','progress/American_Destiny_Progress.xlsx','progress/PROGRESS.csv','progress/CHANGE_LOG.csv']

def build(out):
    chosen=set(REQUIRED)|{p.relative_to(ROOT).as_posix() for p in sorted((HERE/'dist').iterdir()) if p.suffix=='.zip' or p.name in ('manifest.json','SHA256SUMS')}|{p.relative_to(ROOT).as_posix() for p in sorted((ROOT/'docs/g13').iterdir()) if p.is_file()}
    files={p:(ROOT/p).read_bytes() for p in sorted(chosen)}
    files['START.txt']='American Destiny v2.4 Integrated Preview 1\r\nРаспакуйте в новую папку. Запуск: g13\\Test.cmd. Читайте g13\\README.md; игра и GEKS не включены. Не RC1.\r\nДля воспроизводимой пересборки исходных четырёх ZIP используйте репозиторий feature/g13-integrated-preview, поскольку в этот установочный комплект прежние dev1 ZIP не включены.\r\n'.encode('utf-8-sig')
    files['BUNDLE_SHA256SUMS.txt']=checksum_manifest(files)
    prefix='American_Destiny_G13_Test_Helper/'
    data=zip_bytes({prefix+k:v for k,v in files.items()});write_immutable(out,data)
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None and {n.removeprefix(prefix):z.read(n) for n in z.namelist()}==files
    print(len(files),'files',len(data),'bytes',hashlib.sha256(data).hexdigest());return out
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);build(p.parse_args().output)
