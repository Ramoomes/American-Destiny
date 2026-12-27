"""Separate positive and negative controls for the read-only ZIP inventory."""
import argparse, shutil, sys, tempfile, warnings, zipfile
from pathlib import Path
import inventory as inv

def main(repo,old,new,pins):
    sys.path.insert(0,str(repo/'tests/autonomous/script'))
    from static import parse
    def reject(func,needle):
        try:func()
        except ValueError as e:
            if needle not in str(e):raise
        else:raise AssertionError('negative accepted: '+needle)
    def pack(body):return {'mod/events/x.txt':body.encode()}
    ev='country_event={id=a.1 picture=a trigger={had_country_flag={flag=ad_seen days=7}} option={name=a.y if={limit={has_country_flag=ad_ready} set_country_flag=ad_seen change_variable={which=ad_x value=-1} add_treasury=-30 country_event={id=a.2 days=730}} }}'
    a=inv.declarations(pack(ev),parse)
    s,r,rew,eff,_,_=inv.summaries(a)
    assert sorted((x[1],x[2]) for x in s)==sorted([('ad_seen','read'),('ad_ready','read'),('ad_seen','set'),('ad_x','change')])
    assert any(x[4:] == ('country_event','event','a.2') for x in r)
    assert any(x[-1]=='add_treasury = -30' and x[-3]=='if' for x in rew)
    inv.verify_state_coverage(pack(ev),parse,s)
    badfiles={**pack(ev),'mod/common/on_actions/a.txt':b'on_some_day={set_country_flag=ad_new}'}
    reject(lambda:inv.verify_state_coverage(badfiles,parse,s),'Unattributed/duplicate')
    assert ('event','a.1','trigger',0) in inv.gate_map(a)
    assert len(eff)==1 and 'days = 730' in eff[0][-1]
    key='event','a.1'
    b=inv.declarations(pack(ev.replace('picture=a','picture=b')),parse)
    assert inv.key_class(key,a[key],b[key])=='art_only'
    b=inv.declarations(pack(ev.replace('set_country_flag=ad_seen','custom_tooltip=ad_info set_country_flag=ad_seen')),parse)
    assert inv.key_class(key,a[key],b[key])=='presentation_only'
    c=inv.declarations(pack(ev.replace('-30','-45')),parse)
    assert inv.key_class(key,a[key],c[key])=='script_change'
    reject(lambda:inv.declarations(pack(ev+ev),parse),'bad event ID')
    with tempfile.TemporaryDirectory() as t:
        t=Path(t)
        for kind,names in [('slash',['a/../b']),('duplicates',['a/m','a/m'])]:
            f=t/'a.zip'
            with warnings.catch_warnings(),zipfile.ZipFile(f,'w') as z:
                warnings.filterwarnings('ignore',message='Duplicate name:.*',category=UserWarning)
                for n in names:z.writestr(n,b'x')
            reject(lambda:inv.source_zip(f,'2.3'),'unexpected ZIP path' if kind=='slash' else 'duplicate')
        def calc(out,dist=new,sums=pins):return inv.run(repo,old,dist,out,sums)
        o=t/'one';o2=t/'two';c=calc(o);calc(o2)
        assert set(c)=={'Safe','Experimental'} and c['Safe']['current']['mission']>=1
        assert {p.name:p.read_bytes() for p in o.iterdir()}=={p.name:p.read_bytes() for p in o2.iterdir()}
        assert 'v2.3' in (o/'SUMMARY.md').read_text()
        check=t/'badpin';check.write_text(pins.read_text().replace(inv.HASH((new/'American_Destiny_2.3_EN_Safe.zip').read_bytes()),'0'*64))
        reject(lambda:calc(t/'bad',sums=check),'Archive identity mismatch')
        replica=t/'bad-payload';replica.mkdir()
        bad='American_Destiny_2.3_RU_GEKS_Safe.zip'
        for f in new.glob('American_Destiny_2.3_*.zip'):
            if f.name!=bad:shutil.copyfile(f,replica/f.name)
        f=replica/bad;src=new/bad
        with zipfile.ZipFile(src) as zin,zipfile.ZipFile(f,'w',compression=zipfile.ZIP_DEFLATED) as out:
            target=next(n for n in zin.namelist() if '/events/' in n and n.endswith('.txt'))
            for n in zin.namelist():out.writestr(n,zin.read(n)+(b'\n# mismatch' if n==target else b''))
        newpins=t/'rehash';newpins.write_text(pins.read_text().replace(inv.HASH(src.read_bytes()),inv.HASH(f.read_bytes())))
        reject(lambda:calc(t/'parity',replica,newpins),'EN/RU non-localisation parity')
    print('PASS: real releases byte-reproducible; named reads/writes, nested option, delayed refs, negative prices, cosmetic vs game script; duplicate ID/path, traversal, bad hash and re-pinned language drift rejected.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=Path,default=Path('.'))
    for arg in ('old-dist','new-dist','pins'):p.add_argument('--'+arg,type=Path)
    a=p.parse_args();r=a.repo.resolve();main(r,a.old_dist or r/'dist',a.new_dist or r/'dist',a.pins or r/'v23/SHA256SUMS')
