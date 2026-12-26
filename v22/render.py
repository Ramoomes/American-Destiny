"""Technical atlas slicing and DDS export using ImageMagick 6."""
import subprocess as sp,json,csv,os
from pathlib import Path
os.chdir(Path(__file__).parent)
recipes=json.load(open('pilot.json'))
for i,k in enumerate(json.load(open('order.json'))):recipes[k]=[str(i//24+1)+'.png',1+i%24,6,4,8]
for i,k in enumerate(['2100','ad_lab_v04.3','ad_lab_v04.4','ad_lab_v04.1','2101','2102','2110','2111','ad_lab_v04.2','2401','25','31']):
    recipes[k if '.' in k else 'american_destiny.'+k]=[str(4+i//4)+'.png',1+i%4,1,4,8]
groups={'mission':[],'event':[]}
for row in csv.DictReader(open('../v21/visual.csv')):
    typ,k=row['type'],row['id']
    if typ not in groups or k not in recipes:continue
    file,*grid=recipes[k]
    src='masters/'+file
    dest=Path('pack')/row['path']
    dest.parent.mkdir(parents=True,exist_ok=True)
    icon=typ=='mission'
    size='59x63' if icon else '512x132'
    args=['convert',src]
    if grid:
        n,x,y,b=grid
        w,h=map(int,sp.check_output(['identify','-format','%w %h',src]).split())
        w//=x;h//=y
        args+=['-crop',f'{w-2*b}x{h-2*b}+{(n-1)%x*w+b}+{(n-1)//x*h+b}','+repage']
    args+=['-resize',size+'^','-gravity','center','-extent',size]
    if icon:args+=['-alpha','on','-channel','A','-fx','min(1,max(0,min(min(i,w-i-1),min(j,h-j-1))/2))','+channel']
    else:args+=['-alpha','off']
    sp.run(args+['-define','dds:mipmaps=0','-define','dds:compression='+('none' if icon else 'dxt1'),str(dest)],check=True)
    with dest.open('r+b') as f:f.seek(28);f.write(bytes(48))
    groups[typ].append(str(dest))
for typ,paths in groups.items():
    sp.run(['montage',*paths,'-background','#171f27','-tile','13x6' if typ=='mission' else '2x7','-geometry','89x95+4+4' if typ=='mission' else '512x132+4+4',typ+'.jpg'],check=True)
    print(typ,len(paths))
