"""Focused G15 regression: the final war layer uses its own CB, not G11's CB."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from check15 import synthetic,snapshot
from stage15 import stage,base,FULL,MOD

def require_rejection(fn,expected):
    try:
        fn()
    except (ValueError,FileNotFoundError) as exc:
        if expected not in str(exc): raise
    else:
        raise AssertionError('unexpected success: '+expected)

def run():
    results=[]
    with TemporaryDirectory() as d:
        root=Path(d)
        game=synthetic(root)
        (game/'interface/provinceview.gui').write_text('guiTypes = { windowType = { name = "provinceview" windowType = { name = "province_window" } } }')
        cb=game/'common/cb_types/fixture.txt'
        raw=cb.read_bytes()
        profiles=sorted(p for p in base.PROFILES if p.endswith('_Experimental'))
        for profile in profiles:
            for layers in (['war'],FULL):
                label=profile+':'+','.join(layers)
                cb.write_bytes(raw)
                orig=snapshot(game)
                good=stage(profile,game,root/('with-'+str(len(results))),layers,fixture=True)
                assert snapshot(game)==orig
                cb.unlink()
                orig=snapshot(game)
                out=root/('without-'+str(len(results)))
                other=stage(profile,game,out,layers,fixture=True)
                assert snapshot(game)==orig
                assert good['files']==other['files'],label
                assert good['events']==other['events']
                base.validate_war_replacement(out/MOD)
                # Negative controls fail even though normal staging has no legacy CB.
                probe=out/MOD/'events/legacy_probe.txt'
                probe.write_text('probe = { casus_belli = cb_reconquest }')
                require_rejection(lambda:base.validate_war_replacement(out/MOD),'legacy reconquest CB still referenced')
                probe.unlink()
                custom=out/MOD/'common/cb_types/ad_12.txt'
                custom.write_text('ad_12_restore = { war_goal = invalid }')
                require_rejection(lambda:base.validate_war_replacement(out/MOD),'replacement CB missing or invalid')
                # The historical G11 entry still retains its original default check.
                require_rejection(lambda:base.union.split(game,root/'unbuilt'),'reconquest CB not found')
                results.append(dict(profile=profile,layers=layers,events=good['events'],
                                    payload_equal=True,source_unchanged=True,negative_controls=3,
                                    files=other['files']))
                print(label,'STATIC PASS',good['events'],flush=True)
    return results

if __name__=='__main__':
    results=run()
    print(json.dumps({'profiles':len(results),'negative_controls':sum(x['negative_controls'] for x in results),
                      'engine':'NOT TESTED','visual':'NOT TESTED'}))
