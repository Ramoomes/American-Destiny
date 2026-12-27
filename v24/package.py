from pathlib import Path
import sys, zipfile
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from tools.ad_geks_codec import convert, mapping
from v23.build import sha, safe_name, checksum_manifest, zip_bytes, write_immutable

MOD = 'american_destiny_v24'
LOC = 'localisation/ad_v2_l_english.yml'
PIN = '04ca86eaf0d2e1664179c6bdce13f810d2b2683a'
INPUTS = {line.split()[1]:line.split()[0] for line in (ROOT/'v23/SHA256SUMS').read_text().splitlines()}
if len(INPUTS)!=4 or sha((ROOT/'v23/SHA256SUMS').read_bytes()) != '85a0e1ffa1c6137db5e13bc635a3dfe4dea2cfdaed658d797cf0332692827e96':
    raise ValueError('v2.3 pin mismatch')


def base(path):
    src = ROOT/path
    if sha(src.read_bytes()) != INPUTS[path]:
        raise ValueError(path)
    root = src.stem+'/american_destiny_v23/'
    with zipfile.ZipFile(src) as z:
        if z.testzip() or len(z.namelist()) != len(set(z.namelist())) or not all(map(safe_name,z.namelist())):
            raise ValueError('invalid ZIP')
        return {p[len(root):]:z.read(p) for p in z.namelist() if p.startswith(root)}


def localise(rows, lang):
    lines = []
    for key, pair in sorted(rows.items()):
        value = pair[lang=='RU']
        if not value or any(c in value for c in '"\r\n\t'):
            raise ValueError(key)
        lines.append(f' {key}:0 "{value}"\n')
    text = ''.join(lines)
    result = convert(text, mapping(), 'encode') if lang=='RU' else text
    if lang=='RU' and convert(result, mapping(), 'decode') != text:
        raise ValueError('GEKS round trip')
    return result.encode()
