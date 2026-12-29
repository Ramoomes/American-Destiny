"""Re-use the project's graphics/localisation auditor on actual G13 files; no visual pass."""
import json,subprocess,sys,tempfile
from pathlib import Path
from context import ROOT
import integrate
from check12 import synthetic

def main():
    result={}
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d);game=synthetic(tmp)
        for profile in sorted(integrate.PROFILES):
            sets=[[]] if profile.endswith('_Safe') else [[],['war','law','estate']]
            for i,chosen in enumerate(sets):
                out=tmp/(profile+str(i));integrate.stage(profile,game,out,chosen,fixture=True);report=tmp/'report.json';edition=profile.split('_IP1_')[1]
                cmd=[sys.executable,'-B',str(ROOT/'tests/autonomous/graphics/audit.py'),'--root',str(out/integrate.MOD),'--json',str(report),'--edition',edition,'--release','2.4','--art-registry',str(ROOT/'docs/g13/visual.csv'),'--geks-map',str(ROOT/'data/geks-lt-20261226-map.json')]
                p=subprocess.run(cmd,capture_output=True,text=True,timeout=120);r=json.loads(report.read_text());result[profile+' '+('+'.join(chosen) or 'base')]={'counts':r['counts'],'metrics':r['metrics'],'nonpasses':[x for x in r['findings'] if x['status']!='STATIC PASS']}
                if p.returncode or r['counts'].get('FAIL'):print(profile,chosen,[x for x in r['findings'] if x['status']=='FAIL']);raise RuntimeError('graphics/localization static audit failed')
    (ROOT/'docs/g13/art-checks.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,sort_keys=True)+'\n');print('Graphics/localisation static checks:',len(result),'profiles; no engine or rendered UI test')
if __name__=='__main__':main()
