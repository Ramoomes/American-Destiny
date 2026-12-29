#!/usr/bin/env python3
"""Offline EU4 reference catalogue search; never modifies source or downloads assets."""
import argparse
import csv
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path, PurePosixPath, PureWindowsPath

SCHEMA = {
    'asset': ('assets.csv', 'source path raw bytes sha256 width height preview preview_status'),
    'sprite': ('sprites.csv', 'source definition line kind name texture frames effect resolved_source raw preview'),
    'gui': ('gui_elements.csv', 'source definition line kind name sprite font text'),
}
CATEGORIES = {
    'buttons': ('button', 'checkbox', 'кнопк'),
    'frames': ('frame', 'border', 'ornament', 'рамк'),
    'backgrounds': ('background', '_bg', 'panel', 'фон'),
    'icons': ('icon', 'икон'),
    'government': ('government', 'reform', 'estate', 'правительств', 'сослов'),
    'missions': ('mission', 'мисси'),
    'typography': ('font', 'textboxtype', 'typography', 'шрифт'),
    'alerts': ('alert', 'notification', 'warning', 'уведомлен'),
}

def norm(value):
    return value.replace('\\', '/').casefold().strip()

def safe_path(root, relative):
    root = Path(root).resolve()
    s = str(relative).replace('\\','/')
    if not s or PurePosixPath(s).is_absolute() or PureWindowsPath(s).drive or '..' in PurePosixPath(s).parts:
        raise ValueError('unsafe relative asset path: '+s)
    dest = (root / s).resolve()
    if not dest.is_relative_to(root):
        raise ValueError('asset path escapes catalogue: '+s)
    return dest

def searchable(row, fields):
    return ' '.join(norm(row.get(key,'') or '') for key in fields)

class Catalog:
    def __init__(self, root):
        self.root = Path(root)
        self.rows = {}
        for kind,(filename,required) in SCHEMA.items():
            try:
                with (self.root/filename).open(encoding='utf-8-sig',newline='') as f:
                    reader=csv.DictReader(f)
                    if not set(required.split()).issubset(reader.fieldnames or []):
                        raise ValueError(f'{filename}: incompatible columns')
                    self.rows[kind] = list(reader)
                    if any(None in row or any(value is None for value in row.values()) for row in self.rows[kind]):
                        raise ValueError(f'{filename}: malformed record')
            except OSError as exc:
                raise ValueError(f'{filename}: {exc}') from exc
        self.sprites = defaultdict(list)
        self.gui = defaultdict(list)
        self.raw_sprites = defaultdict(list)
        self.assets = defaultdict(list)
        for row in self.rows['asset']:
            self.assets[norm(row['raw'])].append(row)
        for row in self.rows['sprite']:
            self.sprites[norm(row['name'])].append(row)
            if row['raw']:
                self.raw_sprites[norm(row['raw'])].append(row)
        for row in self.rows['gui']:
            if row['sprite']:
                self.gui[norm(row['sprite'])].append(row)

    def _refs(self, row):
        matches = self.sprites[norm(row['sprite'])] if row.get('sprite') else []
        return sorted(matches,key=lambda s:(s['source']!=row['source'],s['source'],s['definition'],s['line']))

    def _related_text(self,kind,row):
        if kind=='sprite':
            return ' '.join(searchable(g,('definition','kind','name','text','font')) for g in self.gui.get(norm(row['name']),[]))
        if kind=='gui':
            return ' '.join(searchable(s,('name','texture','definition','raw')) for s in self._refs(row))
        refs=self.raw_sprites.get(norm(row['raw']),[])
        return ' '.join(searchable(s,('name','definition'))+' '+self._related_text('sprite',s) for s in refs)

    def search(self, query, *, kind='all', source=None, category=None, limit=None):
        q=norm(query)
        terms=q.split()
        if kind not in ('all',*SCHEMA) or category and category not in CATEGORIES:
            raise ValueError('invalid search kind/category')
        hits=[]
        for table in (SCHEMA if kind=='all' else [kind]):
            for row in self.rows[table]:
                if source and norm(row['source'])!=norm(source):
                    continue
                direct=searchable(row, ('name','path','raw','texture','definition','kind','sprite','font','text'))
                primary=tuple(norm(row.get(k) or '') for k in ('name','path','raw','sprite','texture'))
                # GUI usage lets a search by purpose discover the sprite and its texture.
                related=self._related_text(table,row)
                combined=direct+' '+related
                if category and not any(term in combined for term in CATEGORIES[category]):
                    continue
                if not all(term in combined for term in terms):
                    continue
                score=120 if q and q in (norm(row.get('name') or ''), norm(row.get('path') or ''), norm(row.get('raw') or '')) else 100 if q and q in primary else 60 if q and any(v.endswith('/'+q) for v in primary) else 30 if q and q in direct else 10 if terms and all(t in direct for t in terms) else 0
                hits.append((score,table,row))
        hits.sort(key=lambda h:(-h[0],h[2]['source']!='base',h[1],h[2].get('name') or h[2].get('path') or '',h[2].get('definition',''),h[2].get('line',''),h[2]['source']))
        output=[]
        for _,table,row in hits[:limit]:
            result={'record':table,**row}
            if table=='gui':
                refs=self._refs(row)
                result['sprites']=[dict(s) for s in refs]
                result['ambiguous']=len(refs)>1
            elif table=='sprite':
                result['gui_uses']=[dict(g) for g in self.gui.get(norm(row['name']),[])]
                result['assets']=[dict(a) for a in self.assets.get(norm(row['raw']),[])]
            else:
                result['sprites']=[dict(s) for s in self.raw_sprites.get(norm(row['raw']),[])]
            output.append(result)
        return output

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('query',nargs='?',default='')
    p.add_argument('--catalog',default=os.environ.get('EU4_ASSET_ROOT'),help='folder containing assets.csv, sprites.csv, gui_elements.csv (or EU4_ASSET_ROOT)')
    p.add_argument('--kind',choices=('all',*SCHEMA),default='all')
    p.add_argument('--source',help='exact source, e.g. base or dlc/... (never merges variants)')
    p.add_argument('--category',choices=CATEGORIES)
    p.add_argument('--limit',type=int,default=20)
    p.add_argument('--json',action='store_true')
    args=p.parse_args(argv)
    if not args.catalog:
        p.error('specify --catalog or EU4_ASSET_ROOT')
    if not 1<=args.limit<=1000:
        p.error('--limit must be 1..1000')
    try:
        results=Catalog(args.catalog).search(args.query,kind=args.kind,source=args.source,category=args.category,limit=args.limit)
    except ValueError as exc:
        p.error(str(exc))
    if args.json:
        print(json.dumps(results,ensure_ascii=False,indent=2))
    else:
        for r in results:
            print(f"[{r['record']}] {r['source']} | {r.get('name') or r.get('path','')} | {r.get('definition','')}:{r.get('line','')}")
            print('  '+str(r.get('raw') or r.get('sprite') or 'unresolved')+' | '+str(r.get('preview') or 'no preview'))
            if r['record']=='gui':
                for s in r['sprites'][:5]:
                    print(f"  -> {s['source']} {s['definition']}:{s['line']} {s['raw']} {s['preview']}")
                if r['ambiguous']:print('  Multiple declarations; inspect active DLC/override order.')
        print(f'{len(results)} result(s); limit {args.limit}',file=sys.stderr)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
