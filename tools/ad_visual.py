"""Run from repository root, Python 3.11+, Pillow 13. No game access required."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
import argparse,csv,json,hashlib,struct,re,zipfile,io
from collections import Counter

def check(ok,why):
    if not ok: raise ValueError(why)

def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def tile(source,index=1,cols=1,rows=1,margin=0):
    with Image.open(source) as im:
        check(0<index<=cols*rows and rows>0 and cols>0 and margin>=0,'grid')
        y,x=divmod(index-1,cols)
        a,b=im.width/cols,im.height/rows
        check(2*margin<min(a,b),'margin')
        return im.crop((round(x*a)+margin,round(y*b)+margin,round((x+1)*a)-margin,round((y+1)*b)-margin)).convert('RGBA')

def fit(im,dims):
    return ImageOps.fit(im,dims,method=Image.Resampling.LANCZOS)

def render(im,dims,mask=None,frame=None):
    out=fit(im,dims)
    if mask:
        from PIL import ImageChops
        alpha=fit(Image.open(mask).convert('L'),dims)
        out.putalpha(ImageChops.multiply(alpha,out.getchannel('A')))
    if frame:out=Image.alpha_composite(out,fit(tile(frame),dims))
    return out

def verify(data,dims):
    check(data[:4]==b'DDS ' and data[84:88]==b'DXT5','DDS BC3')
    check(struct.unpack_from('<II',data,12)==dims[::-1] and struct.unpack_from('<I',data,28)[0]<=1,'dimensions/mip')
    check(len(data)==128+16*((dims[0]+3)//4)*((dims[1]+3)//4),'length')
    im=Image.open(io.BytesIO(data)).convert('RGBA')
    check(im.size==dims and im.getchannel('A').getextrema()[1]>0,'empty texture')
    return im

def encode(im):
    buf=io.BytesIO()
    im.save(buf,format='DDS',pixel_format='DXT5')
    data=buf.getvalue()
    return data,verify(data,im.size)

def contact(out,icons,events,solo,size,font):
    sheet=Image.new('RGB',(1120,868),'#132127')
    d=ImageDraw.Draw(sheet)
    def label(x,y,s,n=16,color='#e8dcc3'):
        d.text((x,y),s,font=ImageFont.truetype(font,n),fill=color)
    label(32,18,'AMERICAN DESTINY     /     LAB 1.7                                  VISUAL STUDIES     01',23)
    label(32,65,'МИССИИ    /    пакет 3 × 2     •     исходный фрагмент и DDS в масштабе 1:1',17,'#e7af68')
    for i,(name,src,dds) in enumerate(icons):
        x=32+i*178
        sheet.paste(fit(src,(156,156)),(x,101))
        label(x,265,name,14)
        sheet.paste(dds,(x,297),dds)
    label(32,411,'СРАВНЕНИЕ',17,'#e7af68')
    for i,(src,dds) in enumerate([solo,icons[0][1:]]):
        x=224+i*430
        sheet.paste(fit(src,(133,133)),(x,404))
        sheet.paste(dds,(x+148,411),dds)
        sheet.paste(fit(dds,(32,32)),(x+272,411))
        label(x+148,512,('A   отдельно','B   в пакете')[i]+f'   /   {size} и 32 px')
    label(32,554,'СОБЫТИЯ    /    DDS 512 × 256     •     1:1',17,'#e7af68')
    for i,(name,im) in enumerate(events):
        x=32+544*i
        sheet.paste(im,(x,586))
        label(x,844,name,15)
    sheet.save(out/'contact.png')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--prompt')
    p.add_argument('--out',type=Path,default=Path('build/visual'))
    p.add_argument('--size',type=int,default=64,choices=range(32,97))
    p.add_argument('--font',default='DejaVuSans.ttf')
    p.add_argument('--frame');p.add_argument('--mask')
    p.add_argument('--recipes',type=Path,default=Path('visual/pilot.json'))
    p.add_argument('--inspect',type=Path)
    a=p.parse_args()
    if a.inspect:
        data=a.inspect.read_bytes()[:128]
        check(data[:4]==b'DDS ','DDS required')
        print('width, height, mip count, FourCC, alpha mask',*struct.unpack_from('<II',data,12)[::-1],struct.unpack_from('<I',data,28)[0],data[84:88],data[104:108].hex())
        return
    bank=json.loads(Path('data/visual_prompt_bank.json').read_text('utf8'))
    if a.prompt:
        obj=bank['items'][a.prompt]
        print(bank['style']+bank[obj['template']]+obj['subject'])
        return
    raw=read('data/visual_asset_registry.csv')
    check(Counter(x['type'] for x in raw)==dict(mission=78,event=64,decision=154,modifier=95),'LAB counts')
    check(len({(x['type'],x['id']) for x in raw})==391,'registry key')
    reg={x['id']:x for x in raw if x['unique']=='Да'}
    check(len(reg)==142 and reg.keys()==bank['items'].keys(),'bank')
    src=Path('releases/lab/AD_1.7_RU.zip').read_bytes()
    check(hashlib.sha256(src).hexdigest()=='8632aa15a0f9bd4ecb3ba25d39d8f1225bd54312c373175eeedfb05ec58ea3ac','wrong LAB')
    z=zipfile.ZipFile(io.BytesIO(src))
    scripts={f.split('/',1)[1]:z.read(f).decode('utf-8-sig').splitlines() for f in z.namelist() if f.endswith('.txt') and '/' in f}
    for obj in raw:
        f,i=obj['code'].split(':')
        check(scripts[f][int(i)-1].split('=')[0].strip()==obj['id'] if obj['type']!='event' else scripts[f][int(i)-1].strip()=='id = '+obj['id'],obj['code'])
    recipes=json.loads(a.recipes.read_text('utf8'))
    out=a.out
    out.mkdir(exist_ok=False,parents=True)
    module=out/'ad_visual'
    hashes={};gfx=[];icons=[];events=[];manifest=[];images={}
    for k,recipe in recipes.items():
        obj=reg[k]
        m=obj['type']=='mission'
        sprite=k if m else k.replace('american_destiny.','ad_event_').replace('.','_')+'_eventPicture'
        check(sprite==obj['sprite'] and sprite not in images,k)
        master=tile(Path('visual/masters')/recipe[0],*recipe[1:])
        dims=(a.size,a.size) if m else (512,256)
        data,im=encode(render(master,dims,a.mask if m else None,a.frame if m else None))
        digest=hashlib.sha256(data).hexdigest()
        check(digest not in hashes,'duplicate '+str(hashes.get(digest))+' / '+k)
        hashes[digest]=k
        path=obj['file']
        check(path.startswith('gfx/') and '..' not in path and path.endswith('.dds'),path)
        dest=module/path
        dest.parent.mkdir(exist_ok=True,parents=True)
        with dest.open('xb') as h:h.write(data)
        images[sprite]=im
        gfx.append(f'    spriteType = {{ name = "{sprite}" texturefile = "{path}" }}')
        manifest.append(dict(id=k,sha256=digest,file=path,code=obj['code'],binding=obj['field']+' = '+sprite,size=dims))
        if m: icons.append((obj['symbol_ru'],master,im))
        else: events.append((obj['title_ru'],im))
    (module/'interface').mkdir()
    (module/'interface/ad_visual.gfx').write_text('spriteTypes = {\n'+'\n'.join(gfx)+'\n}\n',encoding='ascii')
    (out/'bindings.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    (out/'ad_visual.mod').write_text('name="American Destiny Visual Probe"\npath="mod/ad_visual"\nsupported_version="1.37.*"\n',encoding='ascii')
    if a.recipes==Path('visual/pilot.json'):
        solo=tile('visual/masters/solo.png')
        # Compare the batch version against the selected single master.
        batch=tile('visual/masters/grid.png',1,3,2,3)
        icons[0]=(icons[0][0],batch,encode(render(batch,(a.size,a.size),a.mask,a.frame))[1])
        contact(out,icons,events,(solo,images['ad_constitution']),a.size,a.font)
    with zipfile.ZipFile(out/'ad_visual.zip','w',8) as pack:
        for path in sorted([out/'ad_visual.mod',*module.rglob('*')]):
            if path.is_file():
                entry=zipfile.ZipInfo(path.relative_to(out).as_posix())
                pack.writestr(entry,path.read_bytes(),compress_type=8)
    # A reviewable patch for a disposable copy, never applied here.
    import difflib
    edits={}
    for item in manifest:
        f,i=item['code'].split(':')
        edits.setdefault(f,[]).append((int(i),item))
    diff=[]
    for f,changes in edits.items():
        before=scripts[f]
        after=before.copy()
        for i,item in sorted(changes,reverse=True):
            if f.startswith('missions/'):
                check(after[i].strip()=='icon = mission_assemble_an_army',f)
                after[i]='        '+item['binding']
            else:
                after.insert(i,'    '+item['binding'])
        diff.extend(difflib.unified_diff(before,after,'a/'+f,'b/'+f,lineterm=''))
    (out/'visual.patch').write_bytes(('\n'.join(diff)+'\n').encode('utf8'))
    print('LAB links',len(raw),'briefs',len(reg),'verified DDS',len(hashes))
if __name__=='__main__':main()
