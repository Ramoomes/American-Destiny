#!/usr/bin/env python3
"""Read-only static checks for one installed/unpacked American Destiny edition (no EU4)."""
import argparse
import codecs
import csv
import json
import re
import struct
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

PASS, FAIL, BLOCK, UNSUP = "STATIC PASS", "FAIL", "BLOCKED", "UNSUPPORTED"
OWN = re.compile(r"^(?:GFX_)?(?:ad_|american_destiny[._])", re.I)
FORMATS = {".dds":"DDS", ".tga":"TGA", ".png":"PNG", ".bmp":"BMP", ".jpg":"JPEG", ".jpeg":"JPEG"}
KEY = re.compile(r'^[A-Za-z_][A-Za-z0-9_.-]*$')
LANG = re.compile(r'l_([A-Za-z_]+):\s*(?:#.*)?')
ENTRY = re.compile(r'^\s*([\w.-]+):\d*\s+"((?:\\.|[^"\\])*)"\s*(?:#.*)?$')
TOKEN = re.compile(r'#[^\r\n]*|"(?:\\.|[^"\\])*"|[{}=]|[^\s#{}="]+|"')
PROTECTED = re.compile(r'\$[^$\r\n]+\$|\[[^\]\r\n]+\]|£[^£\r\n]+£|§.|\\.')
ALPHABET = set("АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя")
class N:
    def __init__(self,key='',value=None,line=1):
        self.k,self.v,self.line,self.children=key,value,line,[]
    def direct(self,k):
        return [n for n in self.children if n.k.lower()==k]
    def scalar(self,k):
        return next((n.v for n in self.direct(k) if n.v is not None),'')
    def walk(self):
        for c in self.children:
            yield c
            yield from c.walk()
def parse(s):
    """Read lexical assignments/groups, not game semantics. Keep line numbers and repeated keys."""
    toks=[]; ln=1; end=0
    for m in TOKEN.finditer(s):
        ln+=s.count('\n',end,m.start()); w=m[0]; start=ln; ln+=w.count('\n'); end=m.end()
        if w.startswith('#'): continue
        if w=='"': raise ValueError(f"line {start}: unterminated quote")
        if w.startswith('"'): w=w[1:-1]
        toks.append((w,start,m[0] in ('{','}','=')))
    tree=N(); stack=[tree]; i=0
    while i<len(toks):
        t,l,op=toks[i]
        if op and t=='}':
            if len(stack)==1: raise ValueError(f"line {l}: unexpected closing brace")
            stack.pop();i+=1
        elif i+1<len(toks) and toks[i+1][0]=='=' and toks[i+1][2]:
            if i+2>=len(toks) or (toks[i+2][2] and toks[i+2][0] in ('}','=')):
                raise ValueError(f"line {l}: value missing after {t} =")
            val,_,sym=toks[i+2]; group=sym and val=='{'
            n=N(t,None if group else val,l);stack[-1].children.append(n)
            if group: stack.append(n)
            i+=3
        elif op and t=='{':
            n=N('',None,l); stack[-1].children.append(n);stack.append(n);i+=1
        else: i+=1
        if len(stack)>190: raise ValueError(f"line {l}: nesting exceeds scanner depth 190")
    if len(stack)>1: raise ValueError(f"line {stack[-1].line}: unclosed block")
    return tree

class Audit:
    def __init__(self,root,edition='',mapping=None,registry=None,literal=False):
        self.literal=literal
        self.root=Path(root);self.edition=edition;self.mapping=mapping;self.registry=registry
        self.rows=[];self.metrics=Counter();self.types=Counter();self.loc={};self.sprites={};self.gfxrefs=[];self.texrefs=[]
        self.locrefs=[];self.sourceloc=[];self.owner_assets={};self.named_art={};self.seenfiles=set()
    def put(self,c,status,k,p,l,m):
        self.rows.append(dict(category=c,status=status,check=k,file=str(p),line=l,message=m))
    def files(self,d,exts):
        return sorted(p for p in (self.root/d).rglob('*') if p.suffix.lower() in exts and p.is_file() and not p.is_symlink())
    def rel(self,p):return p.relative_to(self.root).as_posix()
    def groupstat(self,key,count):self.metrics[key]+=count
    def read_doc(self,p):
        raw=p.read_bytes()
        try:s=raw.decode('utf-8-sig')
        except UnicodeDecodeError:s=raw.decode('cp1252','replace') # Script assets can be legacy ANSI; opcodes/paths are ASCII.
        try:return parse(s)
        except ValueError as e:
            line=re.search(r'line (\d+)',str(e));self.put('graphics',FAIL,'asset.structure',self.rel(p),int(line[1]) if line else 0,str(e))
            return N()
    def scripts(self):
        for d,exts in [('interface',{'.gfx','.gui'}),('missions',{'.txt'}),('events',{'.txt'}),('decisions',{'.txt'}),
                       ('common/event_modifiers',{'.txt'}),('common/government_reforms',{'.txt'})]:
            for p in self.files(d,exts):
                r=self.rel(p);doc=self.read_doc(p);self.metrics[d+'_files']+=1
                if d=='interface':
                    if p.suffix.lower()=='.gfx':
                        for n in doc.walk():
                            if n.v is None and n.k.lower().endswith('spritetype'):
                                val=n.scalar('name')
                                if not val:
                                    self.put('graphics',FAIL,'sprite.name',r,n.line,'Sprite declaration has no literal name');continue
                                if val in self.sprites:
                                    self.put('graphics',FAIL,'sprite.duplicate',r,n.line,f'{val} also in {self.sprites[val][0]}:{self.sprites[val][1]}')
                                tex=n.scalar('texturefile');self.sprites[val]=(r,n.line,tex)
                    for n in doc.walk():
                        if n.v is None:continue
                        if n.k.lower() in {'texturefile','texturefilename'}:self.texrefs.append((n.v,r,n.line))
                        if p.suffix.lower()=='.gui' and n.k.lower() in {'spritetype','quadtexturesprite','sprite','buttontexture','texturefile'} and n.v.startswith('GFX_'):
                            self.gfxrefs.append((n.v,r,n.line,'gui.sprite'))
                if d=='missions':
                    for slot in doc.children:
                        for n in slot.children:
                            if n.v is not None or not OWN.match(n.k):continue
                            self.metrics['missions']+=1
                            for suf in ('_title','_desc'): self.locrefs.append((n.k+suf,r,n.line,'mission'))
                            icon=n.scalar('icon');self.named_art[('mission',n.k)]=(icon,r,n.line)
                            if icon:self.gfxrefs.append((icon,r,n.line,'mission.icon'))
                            else:self.put('graphics',FAIL,'mission.icon',r,n.line,'Project mission has no explicit icon: '+n.k)
                if d=='events':
                    for n in doc.children:
                        if n.k not in ('country_event','province_event') or n.v is not None:continue
                        self.metrics['events']+=1
                        pic=n.scalar('picture');eid=n.scalar('id');self.named_art[('event',eid)]=(pic,r,n.line)
                        if pic:self.gfxrefs.append((pic,r,n.line,'event.picture'))
                        elif n.direct('picture'):
                            self.put('graphics',UNSUP,'event.picture.dynamic',r,n.line,eid+': conditional picture not evaluated')
                        else:self.metrics['events_without_explicit_picture']+=1
                        for typ in ('title','desc'):
                            for x in n.direct(typ):
                                if x.v is not None:self.locrefs.append((x.v,r,x.line,'event.'+typ))
                                else:
                                    for y in x.walk():
                                        if y.k=='text' and y.v is not None:self.locrefs.append((y.v,r,y.line,'event.'+typ))
                        for opt in n.direct('option'):
                            for y in opt.direct('name'):
                                if y.v is not None:self.locrefs.append((y.v,r,y.line,'event.option'))
                if d=='decisions':
                    for grp in doc.children:
                        for n in grp.children:
                            if n.v is None and OWN.match(n.k):
                                for suf in ('_title','_desc'):self.locrefs.append((n.k+suf,r,n.line,'decision'))
                if d=='common/event_modifiers':
                    for n in doc.children:
                        if n.v is None and OWN.match(n.k):self.locrefs.append((n.k,r,n.line,'modifier'))
                if d=='common/government_reforms':
                    for n in doc.children:
                        if n.v is None and OWN.match(n.k):
                            for suf in ('','_desc'):self.locrefs.append((n.k+suf,r,n.line,'reform'))
                if d!='interface':
                    for n in doc.walk():
                        if n.k in ('custom_tooltip','tooltip') and n.v is not None and KEY.fullmatch(n.v):
                            self.locrefs.append((n.v,r,n.line,'tooltip'))
    def resolve_art(self):
        for value,r,line,kind in self.gfxrefs:
            name=value if self.literal or value.startswith('GFX_') else 'GFX_'+value
            self.metrics[kind+'_references']+=1
            if name in self.sprites: self.metrics['sprite_refs_resolved']+=1
            else:
                self.put('graphics',FAIL if OWN.match(name) else BLOCK,kind,r,line,
                         ('Missing project sprite: ' if OWN.match(name) else 'Not in package; base/DLC/load order unavailable: ')+name)
        for val,r,line in self.texrefs:
            if val.startswith('GFX_'):continue
            v=val.replace('\\','/'); p=PurePosixPath(v)
            if not v or v.startswith('/') or '..' in p.parts or ':' in v or not p.parts:
                self.put('graphics',FAIL,'texture.path',r,line,'Unsafe or empty resource path: '+v);continue
            target=self.root.joinpath(*p.parts);self.metrics['texture_paths']+=1
            if target.is_file() and not target.is_symlink(): self.metrics['texture_paths_resolved']+=1
            else:
                own=any(OWN.match(piece) for piece in p.parts)
                self.put('graphics',FAIL if own else BLOCK,'texture.path',r,line,
                         ('Project texture missing (case-sensitive path): ' if own else 'Non-project texture absent locally; base/DLC unavailable: ')+v)
        if self.literal and not self.registry:
            self.put('graphics',BLOCK,'art.registry.source','',0,'No version-matched art registry; independent contract check not performed')
        if self.registry:
            with self.registry.open(encoding='utf-8-sig',newline='') as f:
                for row in csv.DictReader(f):
                    pair=(row['type'],row['id']);expected=row['sprite'];texture=row['path'];name=expected if self.literal else 'GFX_'+expected
                    if pair not in self.named_art:continue
                    # Registry includes artwork candidates never packed. Only enforce active art.
                    if not self.literal and name not in self.sprites and texture not in self.seenfiles:continue
                    actual,r,line=self.named_art[pair]
                    if (actual if self.literal else actual.removeprefix('GFX_'))!=expected:
                        self.put('graphics',FAIL,'art.registry.binding',r,line,
                                 f'{pair[1]} expected {expected}, found {actual or "(no override)"}')
                    if name in self.sprites and self.sprites[name][2].replace('\\','/')!=texture:
                        sr,sl,got=self.sprites[name];self.put('graphics',FAIL,'art.registry.texture',sr,sl,f'{name}: registered {got}, expected {texture}')
        self.metrics['sprite_definitions']=len(self.sprites)
    def decode(self):
        try:from PIL import Image,UnidentifiedImageError
        except ImportError:Image=None
        files=self.files('gfx',set(FORMATS));self.seenfiles={self.rel(p) for p in files}
        if not Image:
            self.put('graphics',BLOCK,'texture.decode','gfx',0,'Pillow is not installed; no texture decoded');return
        for p in files:
            r=self.rel(p);self.metrics['image_files']+=1; suf=p.suffix.lower();self.types[suf]+=1
            try:
                with Image.open(p) as im:
                    if im.format!=FORMATS[suf]:raise ValueError(f'{suf} contains {im.format}')
                    if im.width*im.height>16_777_216:raise NotImplementedError('Image exceeds offline decoder safety limit (16 megapixels)')
                    im.load();self.metrics['images_decoded']+=1
                    mission=r.startswith('gfx/interface/missions/ad_') and suf=='.dds'
                    event=r.startswith('gfx/event_pictures/ad_') and suf=='.dds'
                    if mission or event:
                        exp=(59,63) if mission else (512,132)
                        if im.size!=exp: self.put('graphics',FAIL,'texture.dimensions',r,0,f'project art contract {exp}, found {im.size}')
                        with p.open('rb') as ff:h=ff.read(128)
                        if len(h)!=128 or h[:4]!=b'DDS ' or struct.unpack_from('<I',h,4)[0]!=124:raise ValueError('Invalid DDS header')
                        if mission:
                            if struct.unpack_from('<7I',h,80)!=(65,0,32,0xff0000,0xff00,0xff,0xff000000):
                                self.put('graphics',FAIL,'texture.pixel_format',r,0,'Project icon must use declared 32-bit BGRA + alpha format')
                            a=im.getchannel('A').getextrema() if 'A' in im.getbands() else (255,255)
                            if a[0]==255 or a[1]==0:self.put('graphics',FAIL,'texture.alpha',r,0,'Project icon needs visible and transparent pixels')
                        elif h[84:88]!=b'DXT1':
                            self.put('graphics',FAIL,'texture.pixel_format',r,0,'Project event panorama must use DXT1/BC1')
            except NotImplementedError as e:self.put('graphics',UNSUP,'texture.decode',r,0,str(e))
            except (OSError,ValueError,struct.error,Image.DecompressionBombError) as e:self.put('graphics',FAIL,'texture.decode',r,0,str(e))
        if not files:self.put('graphics','NOT TESTED','texture.decode','gfx',0,'No local raster assets')
    def localization(self):
        found=self.files('localisation',{'.yml','.yaml'})
        profile=self.edition.upper()
        if not profile:
            descriptor=self.root/'descriptor.mod'
            if descriptor.is_file():
                title=descriptor.read_text(encoding='utf-8-sig',errors='replace')
                if re.search(r'(?im)^\s*name\s*=\s*"[^"\r\n]*\bRU\b',title):profile='RU_GEKS'
        ge='RU' in profile or 'GEKS' in profile
        glyphs={}
        if ge:
            if self.mapping and self.mapping.is_file():
                m=json.loads(self.mapping.read_text(encoding='utf-8-sig'))
                if set(m)!=ALPHABET or not all(type(v) is int and 0<=v<=0x10ffff for v in m.values()) or len(set(m.values()))!=66:
                    self.put('localization',FAIL,'geks.mapping','',0,'Expected a bijection across 66 Russian glyphs')
                else:glyphs={v:k for k,v in m.items()}
            if not glyphs:self.put('localization',BLOCK,'geks.codepoints','localisation',0,'Verified GEKS glyph mapping absent or invalid')
        if not found:self.put('localization',FAIL,'loc.inventory','localisation',0,'No localization file found')
        for p in found:
            r=self.rel(p);data=p.read_bytes();self.metrics['localization_files']+=1
            if not data.startswith(codecs.BOM_UTF8):self.put('localization',FAIL,'loc.bom',r,1,'Missing UTF-8 BOM')
            try:s=data.decode('utf-8-sig')
            except UnicodeDecodeError as e:self.put('localization',FAIL,'loc.encoding',r,data[:e.start].count(b'\n')+1,'Invalid UTF-8');continue
            lang=None
            for i,raw in enumerate(s.split('\n'),1): # GEKS uses vertical tab; splitlines() corrupts words.
                raw=raw.removesuffix('\r')
                if not raw.strip() or raw.lstrip().startswith('#'):continue
                if lang is None:
                    h=LANG.fullmatch(raw.strip())
                    if not h:self.put('localization',FAIL,'loc.header',r,i,'Invalid language header');break
                    lang=h[1]
                    if (ge and lang!='english') or not p.stem.endswith('_l_'+lang):
                        self.put('localization',FAIL,'loc.language',r,i,'Filename/header or required RU GEKS English slot mismatch')
                    continue
                m=ENTRY.fullmatch(raw)
                if not m:self.put('localization',FAIL,'loc.line',r,i,'Malformed key/version/quoted localization entry');continue
                key,val=m.groups();ix=(lang,key)
                if ix in self.loc:
                    prev=self.loc[ix];self.put('localization',FAIL,'loc.duplicate',r,i,f'{key} already declared in {prev[0]}:{prev[1]}')
                self.loc[ix]=(r,i);self.metrics['localization_entries']+=1
                rawtext=PROTECTED.sub('',val)
                bad={ord(c) for c in val if c in '\ufffd\ufeff\x00' or (ord(c)<32 and c!='\t' and not (ge and (ord(c) in glyphs or not glyphs)))}
                if bad:self.put('localization',FAIL,'loc.codepoint',r,i, key+': '+','.join(f'U+{n:04X}' for n in sorted(bad)))
                trans=rawtext.translate(glyphs) if ge else rawtext
                if ge and glyphs:
                    if any('\u0400'<=c<='\u052f' for c in val):
                        self.put('localization',FAIL,'geks.unencoded',r,i,'Raw Cyrillic in GEKS edition: '+key)
                    if any(ord(c) in glyphs for c in rawtext):self.metrics['entries_with_geks_glyphs']+=1
                if val.strip()==key or re.search(r'\b(?:TODO_TRANSLATE|MISSING_LOCALI[ZS]ATION|UNTRANSLATED_KEY)\b|\{\{[^{}]+\}\}',trans):
                    self.put('localization',FAIL,'loc.placeholder',r,i,'Unreplaced technical key/placeholder: '+key)
                for ref in re.findall(r'\$([A-Za-z_][\w.-]*)\$',val):
                    if OWN.match(ref):self.sourceloc.append((lang,ref,r,i))
                    else:self.metrics['external_or_runtime_dollar_tokens']+=1
            if lang is None and not any(x['file']==r and x['check']=='loc.header' for x in self.rows):
                self.put('localization',FAIL,'loc.header',r,1,'No language header')
        langs=sorted({k[0] for k in self.loc}) or ['english']
        for lang,ref,r,line in self.sourceloc:self.ensure_loc(lang,ref,r,line,'loc.inline')
        for ref,r,line,typ in self.locrefs:
            if not KEY.fullmatch(ref):
                self.put('localization',UNSUP,'loc.dynamic',r,line,typ+' dynamic/literal text');continue
            for lang in langs:self.ensure_loc(lang,ref,r,line,'loc.'+typ)
        self.metrics['unique_localization_keys']=len(self.loc)
        if ge and glyphs and self.loc and not self.metrics['entries_with_geks_glyphs']:
            self.put('localization',FAIL,'geks.russian_text','localisation',0,'RU-labelled package has no Russian glyphs in ordinary localized text')
        self.put('compatibility',BLOCK,'external.engine_sources','',0,'EU4 1.37.5 and installed GEKS files, fonts, load order and runtime not established. No rendering or compatibility claim.')
    def ensure_loc(self,lang,ref,r,line,typ):
        self.metrics['loc_refs_checked']+=1
        if (lang,ref) in self.loc:self.metrics['loc_refs_resolved']+=1
        else:
            self.put('localization',FAIL if OWN.match(ref) else BLOCK,typ,r,line,
                     f'{lang}: {ref} missing '+('from project' if OWN.match(ref) else 'locally; base/DLC unavailable'))
    def run(self):
        self.scripts();self.decode();self.resolve_art();self.localization()
        for cat,check,n,desc in [('graphics','texture.decode.summary',self.metrics['images_decoded'],'raster files fully decoded; not rendered'),
                                ('graphics','sprite.resolve.summary',self.metrics['sprite_refs_resolved'],'references resolved to local registrations'),
                                ('graphics','texture.paths.summary',self.metrics['texture_paths_resolved'],'exact registered texture paths found'),
                                ('localization','loc.references.summary',self.metrics['loc_refs_resolved'],'references resolved to local keys')]:
            if n:self.put(cat,PASS,check,'',0,f'{n} {desc}')
        self.rows.sort(key=lambda x:(x['category'],x['file'],x['line'],x['check'],x['message']))
        return {'schema':1,'scope':'unpacked_mod','edition':self.edition,'metrics':dict(sorted(self.metrics.items())),
                'formats':dict(sorted(self.types.items())),'counts':dict(Counter(r['status'] for r in self.rows)),
                'findings':self.rows}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--json',type=Path,required=True)
    ap.add_argument('--edition',default='',help='e.g. RU_GEKS_Safe or EN_Experimental')
    ap.add_argument('--geks-map',type=Path,help='data/geks-lt-20261226-map.json')
    ap.add_argument('--art-registry',type=Path,help='v22, v23 or v24/visual.csv for the selected release')
    ap.add_argument('--release',choices=['2.2','2.3','2.4'],default='2.2',help='Candidate script icon and picture names must match registered names literally; historical 2.2 behavior is reproducible.')
    a=ap.parse_args();root=a.root
    regpath='v'+a.release.replace('.','')+'/visual.csv'
    if not (root/'missions').is_dir():
        matches=list(root.glob('*/missions'))
        if len(matches)==1:root=matches[0].parent
    if not (root/'missions').is_dir():
        out={'schema':1,'scope':'unpacked_mod','edition':a.edition,'metrics':{},'formats':{},'counts':{BLOCK:1},
             'findings':[dict(category='inputs',status=BLOCK,check='root.mod',file='',line=0,message='Pass the unpacked active edition (directory containing missions, events and interface).')]}
    else:
        # Try an adjacent repository only; do not scan unrelated folders.
        local_repo=next((p for p in [Path(__file__).resolve().parent,*Path(__file__).resolve().parents[:4],root] if (p/regpath).is_file()),None)
        mapping=a.geks_map or (local_repo/'data/geks-lt-20261226-map.json' if local_repo else None)
        registry=a.art_registry or (local_repo/regpath if local_repo else None)
        out=Audit(root,a.edition,mapping,registry,literal=a.release!='2.2').run()
    a.json.parent.mkdir(parents=True,exist_ok=True)
    a.json.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'counts':out['counts'],'metrics':out['metrics']},sort_keys=True));return int(bool(out['counts'].get(FAIL)))
if __name__=='__main__':raise SystemExit(main())
