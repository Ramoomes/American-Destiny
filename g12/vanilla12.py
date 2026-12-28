"""Private numeric index. Never copy the source scripts into this repo."""
import argparse,csv,hashlib,sys,io,tempfile
from registry import KEYS
from common12 import Path,parse
from catalog import DOC,read
WATCH=set(KEYS)|{r['Ключ EU4'] for r in read(DOC/'ideas.csv')}|set('adm_advisor_cost dip_advisor_cost mil_advisor_cost global_manpower_modifier land_maintenance_modifier governing_capacity_modifier yearly_corruption'.split())
KINDS='ideas policies religions church_aspects great_projects government_reforms estate_privileges static_modifiers'.split()
def scan(game,output):
    writer=csv.writer(output,lineterminator='\n')
    writer.writerow(['category','file_sha256','scope_path','key','amount','condition_ids','context_sha256','eligible'])
    def visit(n,path,guards):
        if n.group:
            context=list(guards)
            for c in n.children():
                if c.key in ('allow','potential','can_use_modifiers_trigger','trigger','is_valid','can_select'):
                    context.extend(g.value for g in c.children() if not g.group and g.key in ('full_idea_group','tag','religion','has_dlc','government','has_reform'))
                    context.append(c.key+'@'+str(c.line))
            for c in n.children():
                if c.key not in ('allow','potential','trigger','limit','is_valid','can_select','ai_will_do','can_use_modifiers_trigger','chance'):
                    visit(c,path+([n.key] if n.key else []),context)
        elif n.key in WATCH and n.op=='=':
            try:float(n.value)
            except ValueError:return
            writer.writerow([kind,sha,'/'.join(path),n.key,n.value,'|'.join(guards),hashlib.sha256(repr(guards).encode()).hexdigest(),'unverified'])
    for kind in KINDS:
        files=sorted((game/'common'/kind).glob('*.txt'))
        if not files:print('missing:',kind,file=sys.stderr)
        for f in files:
            raw=f.read_bytes()
            sha=hashlib.sha256(raw).hexdigest()
            visit(parse(raw.removeprefix(b'\xef\xbb\xbf').decode('latin1')),[],[])
def selftest():
    with tempfile.TemporaryDirectory() as d:
        game=Path(d)
        for kind in KINDS:
            p=game/'common'/kind
            p.mkdir(parents=True)
            (p/'probe.txt').write_text('probe = { allow = { full_idea_group = quality_ideas discipline = 1 } discipline = 0.05 }')
        buf=io.StringIO();scan(game,buf)
        rows=list(csv.DictReader(io.StringIO(buf.getvalue())))
        assert len(rows)==len(KINDS) and all(r['amount']=='0.05' and 'quality_ideas' in r['condition_ids'] for r in rows)
        print('8 synthetic source categories. No eligibility assumed.')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('game',type=Path,nargs='?')
    args=cli.parse_args()
    if args.game:scan(args.game.resolve(strict=True),sys.stdout)
    else:selftest()
