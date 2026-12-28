"""Generate reviewable fragments from public inputs only. Not an install tree."""
from panel import HERE,panel
from native import idea_body
from union import scripts
import json,sys

def render():
    gui,rules,gfx,labels,_=panel()
    rows={'ad_g10.gui.inc':gui,'ad_g10.txt':rules,'ad_g10.gfx':gfx}
    for variant in ('civic','ports'):
        group,terms=idea_body(variant)
        rows[variant+'.txt']='USA_ideas = {'+group.decode()+'}\n'
        labels.update(terms)
    rows['split.txt'],terms=scripts()
    labels.update(terms)
    rows['labels.json']=json.dumps(labels,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
    return rows

if __name__=='__main__':
    folder=HERE/'review'
    if sys.argv[1:]==['--write']:
        folder.mkdir(exist_ok=True)
        for key,value in render().items():(folder/key).write_bytes(value.encode())
    assert {f.name:f.read_bytes() for f in folder.iterdir()}=={k:v.encode() for k,v in render().items()}
    print('Review fragments match current generators.')
