"""python -B tools/ad_build.py [--grid] [--without states programmes history]
Requires git fetch origin lab/g29-integrated. Use one archive on a new save."""
from ad_content import Content,finance,data
from pathlib import Path
import argparse,subprocess,re,zipfile,io,hashlib
from graphlib import TopologicalSorter

BASE='fd6fab4b76aa53809835b4e21d2d16ef78ca7082'
VERSION='1.7'
from ad_states import states
from ad_programmes import programmes,institutions
from ad_history import history
MODULES={'states':states,'programmes':programmes,'history':history}
def git(*args):
    return subprocess.check_output(['git',*args])

def grid(text,extra):
    layout={x['id']:x for x in data('mission-layout-v11')['nodes']}
    layout.update(extra)
    usa={k:x for k,x in layout.items() if x.get('scope','USA')=='USA'}
    unique((x['slot'],x['row']) for x in usa.values())
    header,body=text.rsplit('\n}',1)[0].split('\n    ad_',1)
    series=re.search(r'^(ad_\w+)_5 =',header,re.M)[1]
    columns={}
    for block in ('ad_'+body).split('\n    ad_'):
        if not block.startswith('ad_'):block='ad_'+block
        key=block.split()[0]
        pos=layout[key]
        for parent in re.findall(r"ad_\w+", "".join(re.findall(r"required_missions = \{([^}]*)",block))):
            assert layout[parent]["row"] < pos["row"],(key,parent)
        columns.setdefault(pos['slot'],[]).append((pos['row'],block))
    out=[]
    for slot,blocks in sorted(columns.items()):
        out.append(header.replace(series+'_5',series+'_'+str(slot)).replace('slot = 5','slot = '+str(slot)))
        for row,block in sorted(blocks):
            out.append('    '+re.sub(r'position = \d+',f'position = {row}',block))
        out.append('}')
    return '\n'.join(out)+'\n'

def assemble(lang,wide,skip):
    root=f'{lang}/american_destiny_g29_lab/'
    files={p[len(root):]:git('show',BASE+':'+p).decode('utf8') for p in git('ls-tree','-r','--name-only',BASE,root).decode().splitlines()}
    for v in (11,12):
        src=Path(f'prototype/g2-lab-v{v}-expansion')
        for p in sorted(src.rglob('*')):
            if not p.is_file():continue
            k=p.relative_to(src).as_posix()
            if v==11 and not k.startswith('common/'):continue
            if k.startswith(('localisation/','geks-source/')):
                if (lang=='RU')!=k.startswith('geks-source/'):continue
                k='localisation/'+p.name
            files[k]=p.read_text(encoding='utf8')
    if 'programmes' not in skip:institutions(files,lang)
    c=Content()
    finance(c)
    for name,fn in MODULES.items():
        if name not in skip:fn(c)
    k='missions/ad_g2_native_missions.txt'
    files[k]=files[k].rstrip()[:-1]+'\n'.join(c.nodes.values())+'\n}\n'
    if wide:
        for k in files:
            if k.startswith('missions/'):files[k]=grid(files[k],c.layout)
    files['common/event_modifiers/ad_lab.txt']=''.join(f'{k} = {{ {v} }}\n' for k,v in c.mods.items())
    files['localisation/ad_lab_l_english.yml']='\ufeffl_english:\n'+''.join(f' {k}:0 "{v[int(lang=="RU")]}"\n' for k,v in c.loc.items())
    if c.decisions:files['decisions/ad_lab.txt']='country_decisions = {\n'+'\n'.join(c.decisions.values())+'\n}\n'
    if c.events:files['events/ad_lab.txt']='namespace = american_destiny\n'+'\n'.join(c.events.values())+'\n'
    files['descriptor.mod']=f'name="American Destiny {VERSION} LAB {lang} (UNTESTED)"\nversion="{VERSION}-lab"\nsupported_version="1.37.5"\n'
    # Limit simultaneous relief to 2 points including reconstruction.
    for k in files:
        if k.startswith('common/event_modifiers/'):
            files[k]=files[k].replace('global_unrest = -0.5 ', 'global_unrest = -0.25 ').replace('global_unrest = -1 ', 'global_unrest = -0.5 ')
    return files

def unique(items):
    seen=set()
    for i in items:
        assert i not in seen,i
        seen.add(i)
    return seen

def check(files):
    for k,s in files.items():
        if k.endswith('.yml'):
            assert s.startswith('\ufeffl_english:'),k
            continue
        depth=0
        for b in re.findall('[{}]',re.sub('#.*','',s)):
            depth+=1 if b=='{' else -1
            assert depth>=0,k
        assert depth==0,k
    def group(prefix):
        return '\n'.join(s for k,s in files.items() if k.startswith(prefix))
    loc=unique(re.findall(r'^\s*([\w.]+):',group('localisation'),re.M))
    missions=group('missions')
    graph={}
    for series in re.split('(?m)^ad_\\w+ = ',missions)[1:]:
        unique(re.findall(r'position = (\d+)',series))
        for key,body in re.findall(r'^    (ad_\w+) = \{(.*?)^    \}',series,re.M|re.S):
            assert key not in graph,key
            graph[key]=re.findall(r'ad_\w+', ''.join(re.findall(r'required_missions = \{([^}]*)',body)))
    assert len(graph)>=68,len(graph)
    assert set(TopologicalSorter(graph).static_order())==set(graph)
    decisions=unique(re.findall(r'^    (ad_\w+) =',group('decisions'),re.M))
    mods=unique(re.findall(r'^(ad_\w+) =',group('common/event_modifiers'),re.M))
    events=unique(re.findall(r'^    id = ([\w.]+)',group('events'),re.M))
    script=group('decisions')+missions+group('events')+group('common/scripted_triggers')
    def refs(pattern,allowed):
        missing=set(re.findall(pattern,script))-allowed
        assert not missing,missing
    refs(r'add_(?:country|province)_modifier\s*=\s*\{\s*name\s*=\s*(\w+)',mods)
    refs(r'country_event\s*=\s*\{\s*id\s*=\s*([\w.]+)',events)
    refs(r'has_country_flag = (ad_\w+)',set(re.findall('set_country_flag = (ad_\\w+)',script)))
    refs(r'has_country_modifier = (ad_\w+)',mods)
    refs(r'(ad_\w+) = yes',unique(re.findall(r'^(ad_\w+) =',group('common/scripted_triggers'),re.M)))
    unique(list(graph)+list(decisions))
    needed={k+s for k in set(graph)|decisions for s in ('_title','_desc')}|mods
    needed.update(re.findall(r'(?:title|desc|name) = (ad_\w+)',group('events')))
    assert not needed-loc,needed-loc
    print(len(graph),'missions',len(decisions),'decisions',len(events),'events',len(mods),'modifiers',len(loc),'keys')
    return loc

def archive(files):
    buf=io.BytesIO()
    name='american_destiny_'+VERSION.replace('.','')+'_lab'
    entries={name+'/'+k:v for k,v in files.items()}
    entries[name+'.mod']=files['descriptor.mod']+f'path="mod/{name}"\n'
    with zipfile.ZipFile(buf,'w') as z:
        for k,v in sorted(entries.items()):
            z.writestr(zipfile.ZipInfo(k),v.encode('utf8'),compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(buf) as z:
        assert z.testzip() is None and set(z.namelist())==set(entries)
        assert all(z.read(k).decode()==v for k,v in entries.items())
    return buf.getvalue()

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--grid',action='store_true',help='experimental replacement of vanilla slots, separate save only')
    ap.add_argument('--without',nargs='+',choices=list(MODULES),default=[])
    ap.add_argument('--out',type=Path,default=Path('../build'))
    a=ap.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    for lang in ('EN','RU'):
        f=assemble(lang,a.grid,a.without)
        keys=check(f)
        if lang=='EN':baseline=keys
        else:assert keys==baseline
        b=archive(f)
        assert b==archive(f)
        path=a.out/('AD_'+VERSION+'_'+lang+('_grid' if a.grid else '')+''.join('_no_'+k for k in a.without)+'.zip')
        path.write_bytes(b)
        print(hashlib.sha256(b).hexdigest(),path)
