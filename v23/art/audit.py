"""Standalone four-package static graphics audit. Compare against the frozen v2.2 inputs.
    python v23/art/audit.py --base dist --out docs/v23/art [--archives <v2.3 dist>]
Pillow 13 was used in the recorded environment; gameplay and visual runtime are not simulated here.
"""
import argparse,csv,hashlib,json,re,struct,sys,zipfile
from collections import Counter
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat
sys.path.insert(0,str(Path(__file__).resolve().parent))
from apply import apply, DEF,PICT,GFX
HERE=Path(__file__).resolve().parent
SHA=lambda b:hashlib.sha256(b).hexdigest()
def readzip(fp,ver):
    with zipfile.ZipFile(fp) as z:
        assert z.testzip() is None
        marker='/american_destiny_v'+ver+'/'
        return {n.split(marker,1)[1]:z.read(n) for n in z.namelist() if marker in n and not n.endswith('/')}
def decoded(fn,blob,important=True):
    assert blob[:4]==b'DDS ' and struct.unpack_from('<I',blob,4)[0]==124,fn
    with Image.open(BytesIO(blob)) as im:
        im.load()
        if 'missions/' in fn:
            assert im.size==(59,63) and blob[84:88]==bytes(4) and struct.unpack_from('<I',blob,88)[0]==32 and len(blob)==128+im.width*im.height*4,fn
            assert im.convert('RGBA').getchannel('A').getextrema()==(0,255),fn
            assert struct.unpack_from('<IIII',blob,92)==(0xff0000,0xff00,0xff,0xff000000),fn
        else:
            assert im.size==(512,132) and blob[84:88]==b'DXT1' and len(blob)==128+(im.width*im.height)//2,fn
        if important:assert max(ImageStat.Stat(im.convert('RGB')).stddev)>6,fn
        return im.convert('RGBA').copy()
def font(sz):
    try:return ImageFont.truetype('DejaVuSans.ttf',sz)
    except OSError:return ImageFont.load_default()
def sheet(p,kind,entries):
    icons=kind=='missions'; cols=6 if icons else 3; w,h=(164,103) if icons else (326,115);margin=20
    im=Image.new('RGB',(margin*2+w*cols,72+margin+h*((len(entries)+cols-1)//cols)),(33,38,40));d=ImageDraw.Draw(im)
    d.text((margin,12),'AMERICAN DESTINY  /  VISUAL REGISTER',font=font(20),fill=(236,223,193))
    d.text((margin,39),f'{kind.upper()}    •    {len(entries)} textures / actual decoded DDS',font=font(13),fill=(189,185,169))
    for i,(name,bitmap) in enumerate(entries):
        x=margin+i%cols*w;y=70+i//cols*h
        if icons:
            im.paste(bitmap,(x+(w-59)//2,y),bitmap)
            lab=name.removeprefix('ad_').replace('_',' ')
            if len(lab)>22:
                sep=lab.rfind(' ',0,22)
                lines=(lab[:sep],lab[sep+1:]) if sep>0 else (lab[:22],lab[22:])
            else:lines=[lab]
            for j,ln in enumerate(lines):d.text((x+w/2,y+68+13*j),ln,font=font(11),fill='white',anchor='mt')
        else:
            thumb=bitmap.resize((314,81),Image.Resampling.LANCZOS)
            im.paste(thumb,(x,y),thumb)
            d.text((x,y+84),name.replace('_eventPicture',''),font=font(12),fill='white')
    im.save(p,quality=89,optimize=True)
def events(files):
    pairs={}
    for f,b in files.items():
        if f.startswith('events/') and f.endswith('.txt'):
            for m in DEF.finditer(b.decode('utf-8')):
                assert m['event'] not in pairs,m['event']
                art=PICT.search(m[0]); hidden=bool(re.search(r'(?m)^    (?:hidden|hide_window)\s*=\s*yes\s*$',m[0]))
                pairs[m['event']]=(art[1] if art else None,hidden)
    return pairs
def mission_pairs(files):
    pairs={}
    for f,b in files.items():
        if f.startswith('missions/') and f.endswith('.txt'):
            text=b.decode()
            for m in re.finditer(r'(?ms)^    (\w+)\s*=\s*\{[^{}]*?^    \}|^    (ad_\w+)\s*=\s*\{\n.*?^    \}',text):
                sub=m.group(); t=re.search(r'(?m)^        icon\s*=\s*(\w+)\s*$',sub)
                if t:pairs[m[1] or m[2]]=t[1]
    return pairs
def audit(base,out,archives=None):
    out.mkdir(parents=True,exist_ok=True)
    counts={};base_art=set();assets={};reg_union={};active={}
    known_sources=json.loads((HERE/'sources.json').read_text('utf-8')); known_bind=json.loads((HERE/'bindings.json').read_text('utf-8'))
    copyright_ids={x['object_id'] for x in known_sources};assert len(copyright_ids)==len(known_sources)
    for source in known_sources:
        assert SHA((HERE/source['master']).read_bytes())==source['master_sha256']
    for edition in ['Safe','Experimental']:
        for lang in ['EN','RU_GEKS']:
            variant=lang+'_'+edition;orig=readzip(base/('American_Destiny_2.2_'+variant+'.zip'),'22')
            layer=orig.copy();apply(layer,edition,lang); second=layer.copy();apply(second,edition,lang);assert layer==second
            files=readzip(archives/('American_Destiny_2.3_'+variant+'.zip'),'23') if archives else layer
            reg_entries=GFX.findall(files['interface/ad_v2.gfx'].decode());catalog=dict(reg_entries);assert len(catalog)==len(reg_entries)
            assert len({t for _,t in reg_entries})==len(reg_entries)
            base_pairs=events(orig);events_now=events(files);icons=mission_pairs(files);base_icons=mission_pairs(orig)
            assert set(icons)==set(base_icons) and len(icons)==78,(variant,len(icons))
            oldpics={k:s for k,(s,h) in base_pairs.items() if s}; noart_before=sum(1 for s,h in base_pairs.values() if not s and not h)
            assert {k:events_now[k][0] for k in oldpics}==oldpics
            missing={k for k,(s,h) in events_now.items() if not s and not h}
            hidden=sorted(k for k,(s,h) in events_now.items() if h);assert not missing,missing
            rows={('mission',i):(s,catalog[s]) for i,s in icons.items()}
            rows.update({('event',i):(s,catalog[s]) for i,(s,h) in events_now.items() if s})
            assert all(name in catalog for name,path in rows.values())
            for name,fn in reg_entries:
                assert fn in files and fn.lower()==fn,fn
                assert name.startswith('ad_') and fn.startswith('gfx/'),name
                im=decoded(fn,files[fn]); sum_=SHA(files[fn]);assert fn not in assets or assets[fn]['sha256']==sum_
                assets[fn]={'sprite':name,'width':im.width,'height':im.height,'sha256':sum_}
                if fn in orig:assert files[fn]==orig[fn];base_art.add(fn)
                if fn not in active:active[fn]=im
            old_dds={q for q in orig if q.endswith('.dds')};assert len(old_dds)==92 and not (old_dds-set(catalog.values()))
            for f,b in orig.items():
                if not f.startswith('events/') or not f.endswith('.txt'):continue
                a=re.sub(rb'(?m)^[ \t]*picture[ \t]*=[ \t]*\w+[ \t]*\r?\n',b'',b)
                c=re.sub(rb'(?m)^[ \t]*picture[ \t]*=[ \t]*\w+[ \t]*\r?\n',b'',layer[f])
                assert a==c,('nonvisual difference in overlay',f)
            for k,v in rows.items():assert reg_union.setdefault(k,v)==v
            counts[variant]=dict(mission_icons=len(icons),preserved_original_dds=len(old_dds),preserved_event_assignments=len(oldpics),visible_events=len(events_now)-len(hidden),illustrated_visible=sum(bool(s) and not h for s,h in events_now.values()),missing_previously=noart_before,internal_hidden_events=hidden,unique_sprites=len(reg_entries),new_DDS=len(reg_entries)-len(old_dds),assignments_by_sprite=dict(Counter(s for s,h in events_now.values() if s)))
    assert len(base_art)==92
    assert len(known_bind)==101
    # Union table is v2.3's contract. On Safe check only IDs present in that edition.
    with (out/'visual.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['type','id','sprite','path'])
        for (kind,i),(s,fn) in sorted(reg_union.items()):w.writerow([kind,i,s,fn])
    for kind,subset in [('missions',lambda fn:'missions/' in fn),('events-legacy',lambda fn:'event_pictures/' in fn and '/ad_23_' not in fn),('events-historical',lambda fn:'/ad_23_' in fn)]:
        records=sorted((assets[fn]['sprite'],im) for fn,im in active.items() if subset(fn));sheet(out/(kind+'.jpg'),kind,records)
    report=dict(scope='actual final v2.3 ZIPs' if archives else 'graphics overlay applied to each frozen v2.2 ZIP; not final integrated packages',edition=counts,distinct_textures=len(assets),unique_legacy_unchanged=len(base_art),cc0_originals=len(known_sources),active_rows=len(reg_union),files=assets,runtime='NOT TESTED — no EU4, DLC, GEKS LITE, UI or GPU pipeline')
    (out/'graphics_qa.json').write_text(json.dumps(report,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
    print({k:{i:v for i,v in row.items() if i!='assignments_by_sprite'} for k,row in counts.items()})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--archives',type=Path);a=p.parse_args();audit(a.base,a.out,a.archives)
