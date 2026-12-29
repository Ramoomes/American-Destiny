"""Offline G15 helper. Pair transaction adapted from g13/helper.py."""
import os,datetime,uuid
from stage15 import *
from integrate import HERE,validate_game,locate_version,readzip
def verify_pair(folder,receipt):
    root,descriptor=target_pair(folder)
    if any(p.is_symlink() for p in (root,descriptor,receipt)) or any(p.is_symlink() for p in root.rglob('*')):raise ValueError('symlink in installation')
    info=json.loads(receipt.read_bytes())
    if info.get('version')!='G15' or hashes(root)!=info['files'] or sha(descriptor)!=info['descriptor_sha256']:raise ValueError('installation checksum mismatch')
    return 'STATIC PASS'

BACKUP='AD_G15_Backups'

def candidates():
    locations=[]
    roots=[Path(os.environ[k])/'Steam' for k in ('ProgramFiles(x86)','ProgramFiles','PROGRAMFILES') if os.environ.get(k)]
    for root in roots:
        locations.append(root/'steamapps/common/Europa Universalis IV')
        libraries=root/'steamapps/libraryfolders.vdf'
        if libraries.is_file() and libraries.stat().st_size<2*1024**2:
            try:
                for raw in re.findall(r'"path"\s+"([^"]+)"',libraries.read_text(encoding='utf-8-sig',errors='replace')):
                    locations.append(Path(raw.replace('\\\\','\\'))/'steamapps/common/Europa Universalis IV')
            except OSError:pass
    return sorted({p.resolve() for p in locations if (p/'missions/USA_Missions.txt').is_file()},key=str)

def documents():
    if sys.platform=='win32':
        # SHGetFolderPath retrieves the actual redirected Documents known folder.
        import ctypes
        buf=ctypes.create_unicode_buffer(32768)
        if ctypes.windll.shell32.SHGetFolderPathW(None,5,None,0,buf)==0:return Path(buf.value)
    return Path.home()/'Documents'

def target_pair(mods):return mods/MOD,mods/(MOD+'.mod')
def guard_mods(mods,game=None):
    if mods.is_symlink():raise ValueError('mod — символическая ссылка; выберите обычный каталог')
    mods=mods.resolve()
    if mods.name.lower()!='mod' or (game and (mods.is_relative_to(game.resolve()) or game.resolve().is_relative_to(mods))):raise ValueError('укажите пользовательскую папку mod вне игры')
    for p in target_pair(mods):
        if p.is_symlink():raise ValueError('символическая ссылка G15')
    return mods

def new_backup(mods):
    folder=mods.parent/BACKUP
    if folder.is_symlink():raise ValueError('папка резервных копий является ссылкой')
    folder.mkdir(exist_ok=True,parents=True);p=folder/(datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:8]);p.mkdir();return p

def move_pair(a,b):
    # Move exclusively; roll back first rename if the second fails.
    sources=target_pair(a);dest=target_pair(b)
    for s,d in zip(sources,dest):
        if s.is_symlink() or d.exists() or d.is_symlink():raise ValueError('небезопасная или занятая пара')
    if not sources[0].is_dir() or not sources[1].is_file():raise ValueError('неполная пара G15')
    sources[0].rename(dest[0])
    try:sources[1].rename(dest[1])
    except BaseException:dest[0].rename(sources[0]);raise

def install_profile(profile,game,mods,requested=(),confirmed=None,replace=False,display=(1920,1080,100),fixture=False):
    game=Path(game).resolve(strict=True);mods=guard_mods(Path(mods),game);validate_game(game,confirmed,fixture);selection(profile,requested,display)
    mods.mkdir(parents=True,exist_ok=True)
    existing=[p.exists() for p in target_pair(mods)]
    if any(existing) and not all(existing):raise ValueError('неполная предыдущая установка; переместите её вручную, ничего не удалено')
    if any(existing) and not replace:raise ValueError('уже установлен G15; замена требует явного согласия на локальном запуске')
    if any(existing):verify_pair(mods,mods.parent/'AD_G15_receipt.json')
    if shutil.disk_usage(mods).free<200*1024**2:raise ValueError('недостаточно свободного места (200 МиБ минимум для временной копии и резервирования)')
    with tempfile.TemporaryDirectory(prefix='AD15-',dir=mods.parent) as temp:
        dest=Path(temp)/'stage';r=stage(profile,game,dest,requested,confirmed,display,fixture)
        backup=None;receipt=mods.parent/'AD_G15_receipt.json';pending=Path(temp)/'receipt.json'
        if receipt.is_symlink():raise ValueError('небезопасная ссылка на квитанцию')
        if any(existing):backup=new_backup(mods)
        r.update(installed=True,backup=backup.name if backup else None);pending.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
        if backup:
            if receipt.is_file():shutil.copyfile(receipt,backup/'receipt.json')
            move_pair(mods,backup)
        installed=False
        try:
            move_pair(dest,mods);installed=True;os.replace(pending,receipt)
        except BaseException:
            if installed:move_pair(mods,dest)
            if backup:move_pair(backup,mods)
            raise

        return r

def rollback(mods,backup=None):
    mods=guard_mods(Path(mods));base=mods.parent/BACKUP
    if base.is_symlink():raise ValueError('небезопасный каталог резервных копий')
    choices=sorted((p for p in base.iterdir() if p.is_dir() and not p.is_symlink() and all(x.exists() for x in target_pair(p))),reverse=True) if base.is_dir() else []
    if backup is None:raise ValueError('укажите имя резервной копии: '+', '.join(p.name for p in choices))
    src=base/backup
    if Path(backup).name!=backup or src not in choices:raise ValueError('резервная копия не найдена')
    verify_pair(src,src/"receipt.json")
    present=[p.exists() for p in target_pair(mods)]
    if any(present) and not all(present):raise ValueError('неполная активная пара')
    stash=new_backup(mods) if all(present) else None;receipt=mods.parent/'AD_G15_receipt.json';saved=src/'receipt.json'
    if receipt.is_symlink() or saved.is_symlink():raise ValueError('небезопасная ссылка на квитанцию')
    if stash:
        if receipt.is_file():shutil.copyfile(receipt,stash/'receipt.json')
        move_pair(mods,stash)
    placed=False
    try:
        move_pair(src,mods);placed=True
        # If the previous installation had no receipt, explicitly label that limitation.
        tmp=mods.parent/('.AD15-receipt-'+uuid.uuid4().hex+'.partial')
        if saved.is_file():shutil.copyfile(saved,tmp)
        else:tmp.write_text(json.dumps({'restored':backup,'receipt':'missing for earlier local install; verify active files'},indent=2))
        os.replace(tmp,receipt)
    except BaseException:
        if placed:move_pair(mods,src)
        if stash:move_pair(stash,mods)
        raise

    return {'restored':backup,'previous_preserved':stash.name if stash else None}

def diagnostic(game,mods,packages=None):
    game=Path(game);mods=Path(mods);packages=Path(packages or HERE/'dist')
    # No path strings, logs, Steam usernames or save contents in exported diagnostic.
    info={'game_exists':game.is_dir(),'version':locate_version(game) if game.is_dir() else None,'version_ok':locate_version(game)=='1.37.5' if game.is_dir() else False,'usa_missions':(game/'missions/USA_Missions.txt').is_file(),'g15_pair':[p.exists() for p in target_pair(mods)],'free_mib':shutil.disk_usage(mods if mods.exists() else mods.parent).free//1024**2 if mods.exists() or mods.parent.exists() else None,'effective_geks_order':'NOT TESTED','geks_visible_candidates':0,'packages':{}}
    # Only inspect descriptor name; do not include path or raw playset.
    ge=set()
    if mods.is_dir():
        for p in mods.glob('*.mod'):
            if p.is_symlink() or p.stat().st_size>1024*1024:continue
            try:
                if re.search(r'(?i)GEKS|ГЕКС',p.read_text(encoding='utf-8-sig',errors='replace')):info['geks_visible_candidates']+=1;ge.add(p.name.casefold())
            except OSError:pass
    load=mods.parent/'dlc_load.json'
    if load.is_file() and not load.is_symlink() and load.stat().st_size<1024*1024:
        try:
            enabled=json.loads(load.read_text(encoding='utf-8-sig')).get('enabled_mods',[])
            if isinstance(enabled,list) and all(isinstance(x,str) for x in enabled):
                names=[x.replace('\\','/').rsplit('/',1)[-1].casefold() for x in enabled];gi=[i for i,n in enumerate(names) if n in ge];ai=[i for i,n in enumerate(names) if n==MOD+'.mod'];info['last_launcher_geks_enabled']=len(gi);info['last_launcher_g15_enabled']=len(ai);info['effective_geks_order']=('last launcher list: GEKS before G15' if gi[0]<ai[0] else 'last launcher list: G15 before GEKS') if len(gi)==len(ai)==1 else 'NOT TESTED: ambiguous or missing descriptor';info['active_runtime_order']='NOT TESTED'
        except (ValueError,OSError):pass
    if sha(packages/"manifest.json")!=PIN:raise ValueError("bad distribution manifest")
    man=json.loads((packages/'manifest.json').read_text())
    for k,v in man['profiles'].items():
        try:readzip(packages/(k+'.zip'),v['sha256']);info['packages'][k]='STATIC PASS'
        except (OSError,ValueError):info['packages'][k]='FAIL'
    info['integrity']=verify_pair(mods,mods.parent/'AD_G15_receipt.json') if all(p.exists() for p in target_pair(mods)) else 'absent or incomplete'
    return info

def ask(prompt,default=''):
    return input(prompt+(' ['+str(default)+']' if default else '')+' > ').strip().strip('"') or str(default)
def yes(prompt):return ask(prompt+' (y/N)').lower() in ('y','д','да','yes')
def menu():
    print('American Destiny G15 · EU4 1.37.5 · локальный тест')
    mode=ask('1 — диагностика, 2 — установка, 3 — откат, 4 — отключить','1')
    if mode not in ('1','2','3','4'):raise ValueError('неизвестный режим')
    mods=guard_mods(Path(ask('Папка mod тестового профиля',documents()/'Paradox Interactive/Europa Universalis IV/mod')))
    if mode in ('3','4'):
        if mode=='4':
            receipt=mods.parent/'AD_G15_receipt.json'
            verify_pair(mods,receipt)
            if yes('Переместить текущую пару G15 в резерв'):
                dest=new_backup(mods)
                shutil.copyfile(receipt,dest/'receipt.json')
                move_pair(mods,dest)
                print('Резерв',dest.name)
            return
        folder=mods.parent/BACKUP
        if folder.is_symlink() or not folder.is_dir():raise ValueError('нет резервных копий')
        print('Копии',*[p.name for p in folder.iterdir() if not p.is_symlink() and (p/MOD).is_dir()])
        key=ask('Имя копии')
        if yes('Восстановить выбранную пару G15'):print(rollback(mods,key))
        return
    paths=candidates()
    for path in paths:print(path)
    raw=ask('Корень EU4',paths[0] if len(paths)==1 else '')
    if not raw:raise ValueError('укажите корень игры')
    game=Path(raw).resolve(strict=True)
    guard_mods(mods,game)
    if mode=='1':
        print(json.dumps(diagnostic(game,mods),ensure_ascii=False,indent=2))
        return
    confirmed=None if locate_version(game) else ask('Нет метаданных. Введите проверенную версию игры')
    lang=ask('EN / RU','EN').upper()
    if lang not in ('EN','RU'):raise ValueError('язык')
    choice=ask('1 — Safe, 2 — Experimental, 3 — Full, 4 — свои компоненты Experimental','1')
    if choice not in '1234' or len(choice)!=1:raise ValueError('профиль')
    layers=FULL.copy() if choice=='3' else []
    if choice=='4':
        print('law реформы, estate привилегии, civic программы, foreign договоры, war 5 или south 33 округа, gui панель, province кнопки')
        layers=ask('Компоненты через пробел','civic foreign').split()
    if choice!='1' and 't1' not in layers and yes('Отдельный опыт T1 с торговой сетью, нужен Node.js'):layers.append('t1')
    if 'gui' in layers:
        display=tuple(map(int,ask('Ширина высота масштаб в процентах','1920 1080 100').split()))
        if len(display)!=3 or any(v<=0 for v in display):raise ValueError('параметры экрана')
        if not fits(*display):
            print('Панель не помещается. Сохраняется событийный доступ.')
            layers=[x for x in layers if x not in ('gui','province')]
    else:display=(1920,1080,100)
    profile='American_Destiny_2.4_IP1_'+('EN' if lang=='EN' else 'RU_GEKS')+('_Safe' if choice=='1' else '_Experimental')
    selection(profile,layers,display)
    print(profile,sorted(layers),mods)
    if not yes('Установить G15 с резервированием прежней пары G15'):return
    result=install_profile(profile,game,mods,layers,confirmed,True,display)
    print('Установка завершена. Резерв',result['backup'])
    print(verify_pair(mods,mods.parent/'AD_G15_receipt.json'))
if __name__=='__main__':
    try:menu()
    except (OSError,ValueError,AssertionError,RuntimeError,subprocess.CalledProcessError,KeyError) as e:
        print('Операция остановлена.',type(e).__name__,e)
        sys.exit(1)
