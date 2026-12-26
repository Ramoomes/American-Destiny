"""Production handoff keyed by type and ID, never writes the visual branch."""
import csv,re
from pathlib import Path
root=Path(__file__).parent
def rows(files,en,ru):
    with (root.parent/'v2/visual.csv').open() as f:
        old={(r['type'],r['id']):(r['sprite'],r['path']) for r in csv.DictReader(f)}
    for path,script in sorted(files.items()):
        if path.startswith('events/'):
            for id,title in re.findall(r'^    id = (\S+)\s+title = (\w+)',script,re.M):
                key='ad_21_event_'+id.split('.')[-1]
                sprite,dds=old.get(('event',id),(key+'_eventPicture','gfx/event_pictures/'+key+'.dds'))
                yield ('event',id,sprite,dds,en[title],ru[title],path)
        if path.startswith('missions/'):
            for k in re.findall(r'^    (ad_\w+) = \{',script,re.M):
                yield ('mission',k,*old['mission',k],en[k+'_title'],ru[k+'_title'],path)
        if path.startswith('decisions/') or 'event_modifiers' in path:
            decision=path.startswith('decisions/')
            for k in re.findall(r'^(?:    )?(ad_\w+) = \{',script,re.M):
                title=k+'_title' if decision else k
                yield ('decision' if decision else 'modifier',k,'ad_ref_'+k,'',en.get(title,''),ru.get(title,''),path)
    for k in ('treasury','county','joint'):
        id='ad_v2_'+k+'_reform'
        yield ('reform',id,'ad_ref_'+id,'',en[id],ru[id],'install.py')
def write(files,en,ru):
    data=list(rows(files,en,ru))
    assert len({r[:2] for r in data})==len(data)
    with (root/'visual.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f)
        w.writerow('type id sprite path english russian source'.split())
        w.writerows(data)
if __name__=='__main__':
    from main import files,en,ru
    write(files,en,ru)
