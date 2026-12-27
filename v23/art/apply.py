"""Idempotent picture-only overlay, portable and stdlib-only. Operates on mod-relative file bytes."""
from pathlib import Path
import re,json
HERE=Path(__file__).resolve().parent
DEF=re.compile(r'(?ms)^(?:country|province)_event[ \t]*=[ \t]*\{\s*id[ \t]*=[ \t]*(?P<event>[\w.]+)[ \t]*\r?\n.*?^\}')
GFX=re.compile(r'\bname\s*=\s*"([^"]+)"\s+texturefile\s*=\s*"([^"]+)"',re.I)
PICT=re.compile(r'(?m)^[ \t]+picture\s*=\s*([\w]+)[ \t]*$')
def apply(files:dict[str,bytes],edition:str,lang:str):
    """Retains all mission scripts and existing pictures. Call after any gameplay changes."""
    bindings={o['event']:o['sprite'] for o in json.loads((HERE/'bindings.json').read_text('utf-8'))}
    art={('ad_23_'+o['key']+'_eventPicture'):'ad_23_'+o['key']+'.dds' for o in json.loads((HERE/'sources.json').read_text('utf-8'))}
    path='interface/ad_v2.gfx'
    if path not in files:raise ValueError('v22 base missing: '+path)
    txt=files[path].decode('utf-8')
    txt=re.sub(r'(?<=name = ")GFX_(?=ad_)','',txt)
    used=set()
    for f,b in list(files.items()):
        if not f.startswith('events/') or not f.endswith('.txt'):continue
        def transform(m):
            block=m.group(0);key=m['event'];prev=PICT.search(block)
            if prev:
                if key in bindings and prev[1]!=bindings[key]:
                    raise ValueError('conflicting picture assignment: '+key+' '+prev[1])
                used.add(prev[1]);return block
            if key not in bindings:return block
            name=bindings[key];used.add(name)
            pos=block.index('\n')+1
            # Visual-only addition after the header ID; preserve indent/newlines and every gameplay byte.
            pos=block.index('\n',block.index(key)+len(key))+1
            newline='\r\n' if block[pos-2:pos]=='\r\n' else '\n'
            return block[:pos]+'    picture = '+name+newline+block[pos:]
        text=b.decode('utf-8')
        new=DEF.sub(transform,text)
        if new!=text:files[f]=new.encode('utf-8')
    table=dict(GFX.findall(txt));newlines=[]
    for name in sorted(used.intersection(art)):
        fn=art[name];dst='gfx/event_pictures/'+fn
        if name in table and table[name]!=dst:raise ValueError('conflicting sprite: '+name)
        if name not in table:newlines.append(f'    spriteType = {{ name = "{name}" texturefile = "{dst}" }}')
        panel=(HERE/'panels'/fn).read_bytes()
        if dst in files and files[dst]!=panel:raise ValueError('conflicting DDS: '+dst)
        files[dst]=panel
    if newlines:
        end=txt.rindex('}')
        txt=txt[:end]+'\n'.join(newlines)+'\n'+txt[end:]
    files[path]=txt.encode('utf-8')
    # No requirement that an edition include invisible or Experimental-only events.
    unresolved=sorted(n for n in used if n.startswith('ad_') and n not in dict(GFX.findall(txt)))
    if unresolved:raise ValueError('unresolved sprite: '+','.join(unresolved))
    return files
