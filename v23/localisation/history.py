"""Apply narrative replacements and optional *explicitly supplied* additions to a v2.3 payload.

files keys are mod-relative POSIX paths and values are bytes. Does not read or rewrite v2.2.
Use `apply(files, edition, lang)` with adjacent ../gameplay/notes.json. For an
isolated narrative test pass notes={}; supplying a dict injects those notes instead.
Return the original, mutated mapping.
"""
from pathlib import Path
import codecs
import csv
import importlib.util
import json
import re

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FILE = 'localisation/ad_v2_l_english.yml'
KEY = re.compile(r'^[a-zA-Z0-9_.-]+$')
ROW = re.compile(r'^( [^: ]+):0 "(.*)"$')

def _codec():
    spec = importlib.util.spec_from_file_location('ad23_existing_geks_codec', REPO/'tools/ad_geks_codec.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def load_rows():
    with (HERE/'narratives.tsv').open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        if reader.fieldnames != ['key','source','en','ru']:
            raise ValueError('Bad narrative schema')
        rows = list(reader)
    if len({r['key'] for r in rows}) != len(rows):
        raise ValueError('Duplicate narrative keys')
    for r in rows:
        if not KEY.fullmatch(r['key']) or not all(r.values()) or not re.fullmatch(r'(?:HB-[A-K][0-9]{2}|CO-[0-9]{2})(?:;(?:HB-[A-K][0-9]{2}|CO-[0-9]{2}))*',r['source']):
            raise ValueError(f'Bad narrative key/source: {r}')
        for v in (r['en'], r['ru']):
            if any(c in v for c in '"\r\n\t'):
                raise ValueError(r['key'])
    return rows

def _language(lang):
    return {'EN':'en','RU':'ru','RU_GEKS':'ru'}[lang.upper()]

def apply(files, edition, lang, notes=None):
    lang = _language(lang)
    original = files[FILE]
    if not original.startswith(codecs.BOM_UTF8):
        raise ValueError('Missing UTF-8 BOM')
    raw = original.decode('utf-8-sig')
    if not raw.startswith('l_english:\n'):
        raise ValueError('Unexpected GEKS/EN header')
    codec = _codec()
    mp = codec.mapping()
    text = codec.convert(raw, mp, 'decode') if lang == 'ru' else raw
    rows = {r['key']:r[lang] for r in load_rows()}
    seen, applied = set(), set()
    # GEKS includes a vertical-tab glyph; split at literal LF only.
    lines = text.split('\n')
    for i,line in enumerate(lines):
        if i==0 or not line: continue
        m = ROW.fullmatch(line)
        if not m: raise ValueError(f'Invalid localisation line {i+1}')
        key = m.group(1).strip()
        if key in seen: raise ValueError('Existing duplicate '+key)
        seen.add(key)
        if key in rows:
            new = rows[key]
            if codec.TOKEN.findall(m.group(2)) != codec.TOKEN.findall(new):
                raise ValueError('Protected tokens differ: '+key)
            lines[i] = f' {key}:0 "{new}"'
            applied.add(key)
    expected_missing = {'ad_21_e2500_d', 'ad_21_e2502_d'} if edition.lower() == 'safe' else set()
    if set(rows) - applied != expected_missing:
        raise ValueError(f'Unexpected narrative coverage in {edition}: {sorted(set(rows)-applied)}')
    if notes is None:
        notes = json.loads((HERE.parent/'gameplay/notes.json').read_text(encoding='utf-8'))
    for key,pair in sorted(notes.items()):
        if key in seen or not KEY.fullmatch(key): raise ValueError('Invalid or duplicate tooltip: '+key)
        val = pair[lang.upper()]
        if not val or any(c in val for c in '"\t\r\n'): raise ValueError('Invalid tooltip: '+key)
        lines.insert(len(lines)-1 if lines[-1]=='' else len(lines),f' {key}:0 "{val}"')
    final = '\n'.join(lines)
    if lang == 'ru':
        encoded = codec.convert(final, mp, 'encode')
        if codec.convert(encoded, mp, 'decode') != final:
            raise ValueError('GEKS round-trip failed')
        final = encoded
    files[FILE] = final.encode('utf-8-sig')
    return files
