"""Reproducible project-only helper. Never include a staged mod or a host GUI."""
from stage15 import *
from bundle import REQUIRED,zip_bytes,checksum_manifest
import zipfile
PREFIX='American_Destiny_G15_Test_Helper/'
def bundle(out):
    for profile in base.PROFILES:check_package(profile)
    names=set(REQUIRED)-{'g13/Test.cmd','progress/American_Destiny_Progress.xlsx','progress/CHANGE_LOG.csv','progress/PROGRESS.csv'}
    names.update(['tools/patch_trade_t1.mjs','tools/eu4-assets/selection.json','tools/eu4-assets/visual-receipt.json','data/ad_projects.psv','v21/corridors.tsv','docs/g14/TRANSACTIONS.csv'])
    for pattern in ['g1[0-5]/*.py','g11/art/ad_g10_*.dds','g15/Test.cmd','g15/README.md','docs/g15/*','g13/dist/*.zip','g13/dist/manifest.json','g13/dist/SHA256SUMS']:
        names.update(p.relative_to(ROOT).as_posix() for p in ROOT.glob(pattern) if p.is_file() and not p.is_symlink())
    files={p:(ROOT/p).read_bytes() for p in sorted(names)}
    files['START.txt']=('American Destiny G15 · локальный кандидат для EU4 1.37.5\r\nРаспакуйте архив целиком. Прочитайте g15/README.md и запустите g15/Test.cmd.\r\nДанные игры, GEKS и снимки интерфейса не включены. Сборки создаются локально.\r\n').encode('utf-8-sig')
    files['BUNDLE_SHA256SUMS.txt']=checksum_manifest(files)
    with out.open('xb') as dest:dest.write(zip_bytes({PREFIX+k:v for k,v in files.items()}))
    with zipfile.ZipFile(out) as z:
        assert not z.testzip() and {n.removeprefix(PREFIX):z.read(n) for n in z.namelist()}==files
    print(sha(out),len(files),out.stat().st_size)
if __name__=='__main__':bundle(Path(sys.argv[1]))
