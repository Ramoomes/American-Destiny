"""Offline acceptance utility. Python 3.10+, Windows. No upload."""
from pathlib import Path
import os,sys,shutil,re,json,hashlib,subprocess,tempfile,zipfile,ctypes,time
HOME=Path(__file__).resolve().parent
MOD='american_destiny_v23'
GAME='Europa Universalis IV'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def documents():
    b=ctypes.create_unicode_buffer(32768)
    if ctypes.windll.shell32.SHGetFolderPathW(None,5,None,0,b)==0:return Path(b.value)
    for home in (Path(os.environ.get('OneDrive',str(Path.home()))),Path.home()):
        if (home/'Documents'/GAME).exists() or (home/'Documents/Paradox Interactive'/GAME).exists():return home/'Documents'
    return Path(input('Путь Documents > ').strip('" '))
def locate():
    import winreg
    roots=[Path(os.environ.get('ProgramFiles(x86)','C:/Program Files (x86)'))/'Steam']
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Software\\Valve\\Steam') as key:roots.insert(0,Path(winreg.QueryValueEx(key,'SteamPath')[0]))
    except OSError:pass
    for r in roots[:]:
        f=r/'steamapps/libraryfolders.vdf'
        if f.exists():roots.extend(Path(x.replace('\\\\','\\')) for x in re.findall(r'"path"\s*"([^"]+)"',f.read_text(errors='ignore')))
    for g in [r/'steamapps/common'/GAME for r in roots]+[Path('E:/Games')/GAME]:
        if (g/'eu4.exe').exists():return g
    return Path(input('Папка с eu4.exe > ').strip('" '))
def version(g):
    for p in [g/'launcher-settings.json',g/'version.txt',g/'game_version.txt']:
        if p.is_file():
            match=re.search(r'1\.\d+\.\d+\b',p.read_text(errors='ignore'))
            if match:return match[0]
    if os.name=='nt':
        r=subprocess.run(['powershell.exe','-NoProfile','-Command',"(Get-Item -LiteralPath $env:AD_EXE).VersionInfo.ProductVersion"],env={**os.environ,'AD_EXE':str(g/'eu4.exe')},capture_output=True,text=True)
        m=re.search(r'1\.\d+\.\d+\b',r.stdout)
        if m:return m[0]
    return 'unknown'
def geks(g,u):
    workshop=g.parent.parent/'workshop/content/236850'
    for f in list((u/'mod').glob('*.mod'))+list(workshop.glob('*/descriptor.mod')):
        if f.is_file() and f.stat().st_size<65536 and re.search('geks.*lite|lite.*geks|гекс.*лайт',f.read_text(errors='ignore'),re.I):return True
    return False
def put(p,data):p.write_text(json.dumps(data,indent=1),encoding='utf8')
def get(p):return json.loads(p.read_text(encoding='utf8'))
def inventory(mods):
    root=mods/MOD
    return {p.relative_to(mods).as_posix():sha(p) for p in [mods/(MOD+'.mod'),*root.rglob('*')] if p.is_file()}
def relocate(mods,target):
    target.mkdir(parents=True,exist_ok=True)
    for name in (MOD,MOD+'.mod'):
        if (mods/name).exists():(mods/name).rename(target/name)
def rollback(u,session):
    mods=u/'mod'
    record=get(session/'state.json')
    backup=u/'AD23-backups'/session.name
    if not backup.is_dir() or record.get('restored'):raise ValueError('Нет активной установки')
    if not record.get('complete'):raise ValueError('Незавершённая установка. Проверьте AD23-backups вручную.')
    if inventory(mods)!=record['files'] and input('Состав изменён. Сохранить изменения и вернуть предыдущую пару? YES > ')!='YES':return
    relocate(mods,backup/'after')
    relocate(backup,mods)
    record['restored']=True
    put(session/'state.json',record)
    print('Откат выполнен. Текущая пара сохранена в AD23-backups.')
def deploy(archive,expected,g,u,session,options):
    if sha(archive)!=expected:raise ValueError('SHA-256 не совпал')
    mods=u/'mod'
    mods.mkdir(parents=True,exist_ok=True)
    if mods.resolve().is_relative_to(g.resolve()):raise ValueError('Неверная папка модов')
    backup=u/'AD23-backups'/session.name
    with tempfile.TemporaryDirectory(dir=session) as tmp:
        with zipfile.ZipFile(archive) as z:
            if z.testzip():raise ValueError('Повреждён ZIP')
            z.extractall(tmp)
        root,=Path(tmp).iterdir()
        staging=Path(tmp)/'staging'/'mod'
        subprocess.run([sys.executable,str(root/'install.py'),str(g),str(staging),*options],check=True)
        expected_files=inventory(staging)
        if not expected_files or MOD+'.mod' not in expected_files:raise ValueError('Нет дескриптора')
        record=dict(start=time.time(),version=version(g),edition=archive.stem,GEKS=geks(g,u),options=options,files=expected_files,complete=False)
        put(session/'state.json',record)
        backup.mkdir(parents=True,exist_ok=False)
        moved=[]
        try:
            for name in (MOD,MOD+'.mod'):
                if (mods/name).exists():
                    (mods/name).rename(backup/name);moved.append(name)
        except Exception:
            for name in moved:(backup/name).rename(mods/name)
            raise
        try:
            for name in (MOD,MOD+'.mod'):shutil.copytree(staging/name,mods/name) if (staging/name).is_dir() else shutil.copy2(staging/name,mods/name)
            if inventory(mods)!=expected_files:raise ValueError('Ошибка проверки установки')
        except Exception:
            relocate(mods,backup/'failed');relocate(backup,mods);raise
        record['complete']=True
        put(session/'state.json',record)
def collect(u,s):
    record=get(s/'state.json')
    report={k:v for k,v in record.items() if k!='files'}
    actual=inventory(u/'mod'); expected=record['files']
    report['integrity']=actual==expected
    report['integrity_diff']={'missing':sorted(set(expected)-set(actual)), 'extra':sorted(set(actual)-set(expected)), 'changed':sorted(k for k in set(expected)&set(actual) if expected[k]!=actual[k])}
    out=s/('AD23_Diagnostics_'+str(time.time_ns())+'.zip')
    with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr(out.stem+'/report.json',json.dumps(report))
        for name in ['error.log','game.log','setup.log']:
            p=u/'logs'/name
            if not p.is_file() or p.is_symlink() or p.stat().st_mtime<record['start']:continue
            lines=[]
            with p.open(errors='replace') as f:
                for line in f:
                    if not re.search(r'\bad_\w+|american_destiny|usa_missions|1\.37\.\d|ad23',line,re.I):continue
                    line=re.sub(r'(?i)[a-z]:[\\/].*','[local path]',line)
                    line=re.sub(r'\b\d{12,}\b|\S+@\S+|\b(?:\d{1,3}\.){3}\d{1,3}\b','[redacted]',line)
                    for key in ('USERNAME','COMPUTERNAME'):
                        val=os.environ.get(key,'')
                        if len(val)>2:line=re.sub(re.escape(val),'[local]',line,flags=re.I)
                    lines.append(line[:1500])
                    if len(lines)>=3000:break
            z.writestr(out.stem+'/'+name,''.join(lines))
        for folder,extensions in [(u/'save games',['.eu4']),(s/'Evidence',['.jpg','.png','.eu4','.txt'])]:
            if folder.is_symlink():continue
            for p in folder.glob('AD23_*'):
                if p.is_symlink() or not p.is_file() or p.suffix.lower() not in extensions or p.stat().st_mtime<record['start']:continue
                if input('Включить '+p.name+'? 1 = да, Enter = нет > ').strip()=='1':z.write(p,out.stem+'/'+folder.name+'/'+p.name)
    print('Проверьте содержимое перед отправкой:',out)
    return out
def main():
    u=documents()/'Paradox Interactive'/GAME
    base=(Path('E:/') if Path('E:/').is_dir() else Path.home())/'AD23-Test'
    base.mkdir(exist_ok=True)
    pointer=base/'current.txt'
    print('Пользовательская папка:',u)
    action=input('1 установить | 2 собрать ZIP | 3 откат | 4 проверить и открыть Steam > ').strip()
    if action=="1":
        g=locate().resolve()
        if not (g/'eu4.exe').is_file():raise ValueError('Нет eu4.exe')
        ver=version(g)
        print('Версия:',ver,'GEKS LITE найден:',geks(g,u))
        if ver!='1.37.5' and (ver!='unknown' or input('Проверьте в лаунчере и введите 1.37.5 > ')!='1.37.5'):raise ValueError('Нужна 1.37.5')
        packages={Path(p).name:h for h,p in (l.split() for l in (HOME/'SHA256SUMS').read_text().splitlines()) if (HOME/Path(p).name).is_file()}
        names=sorted(packages,key=lambda n:'RU_GEKS_Safe' not in n)
        for i,n in enumerate(names,1):print(i,n)
        n=names[int(input('Номер сборки [1] > ') or 1)-1]
        if 'GEKS' in n and not geks(g,u) and input('GEKS LITE не найден. Если установлен, введите GEKS > ')!='GEKS':return
        opts=['--no-art'] if input('Enter — с графикой, 0 — без > ')=='0' else []
        if 'Experimental' in n and input('1 для реформ, Enter без них > ')=='1':opts.append('--reforms')
        s=base/time.strftime('%Y%m%d-%H%M%S')
        s.mkdir();(s/'Evidence').mkdir()
        deploy(HOME/n,packages[n],g,u,s,opts)
        pointer.write_text(s.name)
        print('Установлено. Папка для снимков:',s/'Evidence')
    else:
        s=base/pointer.read_text().strip()
        if action=='2':return collect(u,s)
        if action=='3':return rollback(u,s)
        if action!='4':return
    if get(s/'state.json')['files']!=inventory(u/'mod'):raise ValueError('Файлы изменены')
    print('Создайте отдельный набор в лаунчере. Не включайте другие версии AD.')
    os.startfile('steam://run/236850')
if __name__=='__main__':
    try:main()
    except Exception as e:print('Операция прервана:',e);sys.exit(1)
