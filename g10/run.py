"""Run targeted G10 tests, compare the actual dev1 runner and write a public receipt."""
import os,sys,json,subprocess,tempfile,hashlib
from pathlib import Path
from panel import HERE,ROOT

def run(*args):
    proc=subprocess.run([sys.executable,'-B',*args],cwd=ROOT,capture_output=True,text=True,
                        env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
    if proc.returncode:raise RuntimeError(proc.stdout+proc.stderr)
    return [line for line in proc.stdout.splitlines() if not line.startswith(('USA exclusions','Theme-based'))]

def main():
    if not __debug__:raise RuntimeError('run without -O')
    if 'FOCH_BIN' not in os.environ:raise RuntimeError('BLOCKED: FOCH_BIN required')
    os.environ['FOCH_BIN']=str(Path(os.environ['FOCH_BIN']).resolve(strict=True))
    result={}
    for script in ['export','check','check_native','balance','foch_cases']:
        result[script]=run('g10/'+script+'.py')
        print(script,result[script][-1],flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)/'runner'
        run('tests/autonomous/run.py','--repo','.','--version','2.4','--previous','v23/evidence/autonomous/report.json','--out',out)
        raw=(out/'report.json').read_bytes()
        report=json.loads(raw)
        prior=json.loads((ROOT/'v24/evidence/report.json').read_bytes())
        assert not report['engine_started'] and report['counts'].get('FAIL',0)==0
        for key in ['utc','seconds']:
            prior.pop(key)
            report.pop(key)
        if report!=prior:raise ValueError('dev1 regression or environment drift: inspect standalone runner')
        result['dev1']=dict(counts=report['counts'],packages=report['packages'],engine_started=False,
                            identical_findings=len(report['findings']),raw_report_sha256=hashlib.sha256(raw).hexdigest(),
                            utc=json.loads(raw)['utc'])
    result['inputs']={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted([*HERE.glob('*.py'),*HERE.glob('art/*.dds'),HERE/'preview.svg',HERE/'balance.csv',HERE/'foch.json',ROOT/'v24/SHA256SUMS'])}
    (HERE/'receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('dev1 unchanged. Engine and GEKS runtime blocked.')
if __name__=='__main__':main()
