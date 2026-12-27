"""Read-only v2.2 release/Helper inventory checks; never extracts or executes archives."""
import hashlib
import json
import re
import stat
import zipfile
import zlib
from pathlib import Path

MOD = "american_destiny_v22"
PRE = "American_Destiny_2.2_"
PIN = {PRE + k + ".zip": v for k, v in {
    "EN_Experimental": "d77a9c07c9bf6e0943496d411720a6ffbf15a2be4f7484415f20ee8024677401",
    "EN_Safe": "c9320f64d91e668e0e7b97e9990d5d9f50e4f4dbe78f0ba00c5d54ace38c7c03",
    "RU_GEKS_Experimental": "a7924b7556ed3c1a90af6de83e6587dd89558a4bfb9c9c46628a7eef0507feaf",
    "RU_GEKS_Safe": "cb5a839ca292d441bf1dfe267cb18baf261823d14c797ea03507344a9311f9cd",
}.items()}
# Independently observed in bf8ae89109de36afdf747ec9dcc2f6fee10a7d3c,
# git blob 258387aa2de108d29a18c29496ae8d1ed37d9855. Test.cmd is packaged CRLF.
HELPER_PIN = "71e4d4fa3a3bf40fd28cbd9d88eabc012ab4809b8d42ac2d0ce23276c646adea"
HELPER_MEMBERS = {
    "Helper.py":"a8e29ec74ceb8aa6794b3b661a378b80a91e66e6979243481963d1ef9ece35e6",
    "Test.cmd":"c277a7adf7108cd1b6d9b2e748fc50ae0c6ef27b63d46d240dcf218c368296f9",
    "START.md":"88d07040fdc92c36fdc71a02b23ecaeb710fe88649e3d05b828db7d53ce71f31",
    "SHA256SUMS":"9d66aa41e436fc463f50f56a0dd15dfcf44074cc7028aa7040223ce12dc09adb",
    PRE+"RU_GEKS_Safe.zip":PIN[PRE+"RU_GEKS_Safe.zip"],
}
# JSON exact payload plan v2.2 only. Safe envelope, no extraction.
MAX_BYTES = 512 * 1024 * 1024
HEX = re.compile(r"[a-f0-9]{64}\Z")
BADPATH = re.compile(r'[<>:"|?*\\\x00-\x1f]')


def relname(s):
    return (isinstance(s, str) and bool(s) and not BADPATH.search(s) and
            not any(x in (".", "..", "") or x.endswith((".", " ")) or
                    x.split('.')[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))}
                    for x in s.split("/")))


def digest(p):
    with p.open("rb") as f:
        return hashfile(f)


def hashfile(f):
    h=hashlib.sha256()
    for chunk in iter(lambda: f.read(1024*1024),b""):
        h.update(chunk)
    return h.hexdigest()


def record(out, category, status, check, f, msg, line=None):
    out.append(dict(category=category, status=status, check=check, file=str(f), line=line, message=msg))


def safe_read(root, rel):
    if not relname(rel):
        raise ValueError("invalid relative path: " + repr(rel))
    p=root/rel
    if any(q.is_symlink() for q in [p,*p.parents] if q==root or root in q.parents):
        raise ValueError("symbolic link: " + rel)
    return p


def release(root, out):
    def add(s,c,p,m,l=None):
        record(out,"package",s,c,p,m,l)
    sums=root/"v22/SHA256SUMS"
    try:
        rows=sums.read_text(encoding="ascii").splitlines()
        entries={}
        for n,row in enumerate(rows,1):
            m=re.fullmatch(r"([a-f0-9]{64})  (dist/[^/]+)",row)
            if not m or not relname(m[2]) or m[2] in entries:
                raise ValueError(f"invalid or duplicate line {n}")
            entries[m[2]]=m[1]
        expected={"dist/"+n:s for n,s in PIN.items()}
        if entries!=expected: raise ValueError("does not match the four independently pinned v2.2 archive paths and SHA-256 values")
        add("STATIC PASS","release.manifest","v22/SHA256SUMS","Four paths/digests agree with build commit bcb3527ef2358c0d8bd70ccaeda1515e5710cfd9.")
    except (OSError,ValueError) as e:
        add("FAIL","release.manifest","v22/SHA256SUMS",str(e))
    for name,sha in PIN.items():
        loc="dist/"+name
        try:
            path=safe_read(root,loc)
            if not path.is_file(): raise ValueError("missing archive")
            if digest(path)!=sha: raise ValueError("archive SHA-256 disagrees with independent release pin")
            add("STATIC PASS","release.archive_hash",loc,sha)
            verify_zip(path,name[:-4],loc,add)
        except (OSError,ValueError) as e:
            add("FAIL","release.archive_hash",loc,str(e))
    helper=PRE+"Test_Helper"
    loc="dist/"+helper+".zip"
    path=root/loc
    try:
        path=safe_read(root,loc)
        actual=digest(path)
        if actual!=HELPER_PIN: add("FAIL","release.helper_hash",loc,"Helper archive SHA-256 disagrees with pinned bf8ae891.")
        else: add("STATIC PASS","release.helper_hash",loc,actual)
        verify_zip(path,helper,loc,add,helper=True)
    except (ValueError,OSError) as e:
        add("FAIL","release.helper",loc,str(e))


def verify_zip(path, folder, loc, add, helper=False):
    try:
        with zipfile.ZipFile(path) as z:
            infos=z.infolist()
            if len(infos)>8192 or sum(i.file_size for i in infos)>MAX_BYTES:
                add("BLOCKED","release.zip",loc,"zip exceeds deterministic validation size limit")
                return
            seen=set(); names=set()
            for i in infos:
                original=i.orig_filename
                n=original[:-1] if original.endswith("/") else original
                if (not relname(n) or (n!=folder and not n.startswith(folder+"/")) or
                    n.casefold() in seen or stat.S_ISLNK(i.external_attr>>16) or i.flag_bits&1):
                    raise ValueError("duplicate, unsafe, encrypted or unexpected ZIP member "+repr(original))
                seen.add(n.casefold())
                if not i.is_dir(): names.add(n)
            if helper:
                inner=PRE+"RU_GEKS_Safe.zip"
                req={folder+"/"+n for n in ("Helper.py","Test.cmd","START.md","SHA256SUMS",inner)}
                if names!=req: raise ValueError("helper member set differs")
                for n,sha in HELPER_MEMBERS.items():
                    with z.open(folder+"/"+n) as f:
                        if hashfile(f)!=sha: raise ValueError("Helper member SHA-256 disagrees with bf8ae891: "+n)
                lines=z.read(folder+"/SHA256SUMS").decode("ascii").splitlines()
                if sorted(lines)!=sorted(v+"  dist/"+k for k,v in PIN.items()):
                    raise ValueError("helper's embedded release manifest differs")
            else:
                req={folder+"/"+n for n in (MOD+"/descriptor.mod", MOD+".mod", "install.py",MOD+"/missions/ad_v2.txt",MOD+"/localisation/ad_v2_l_english.yml")}
                if req-names: raise ValueError("missing required members: "+str(sorted(req-names)))
                if any(not(n.startswith(folder+"/"+MOD+"/") or n in {folder+"/"+a for a in (MOD+".mod","install.py","README.md")}) for n in names):
                    raise ValueError("unexpected file outside mod payload")
            bad=z.testzip()
            if bad: raise ValueError("CRC error: "+bad)
            add("STATIC PASS","release.helper" if helper else "release.zip",loc,
                f"{len(names)} files, bounded safe paths, readable CRCs and required entries; "+
                ("all five embedded member SHA-256s and four hash rows match; no engine/installer run." if helper else "archive layout only."))
    except (OSError,ValueError,RuntimeError,EOFError,KeyError,zlib.error,zipfile.BadZipFile,NotImplementedError) as e:
        add("FAIL","release.helper" if helper else "release.zip",loc,str(e))


def inventory(root, state, out):
    """Compare actual installed AD pair to separately retained complete Helper state.json."""
    name="install.inventory"
    def add(s,f,m): record(out,"package",s,name,f,m)
    try:
        def unique(pairs):
            a={}
            for k,v in pairs:
                if k in a: raise ValueError("duplicate JSON key")
                a[k]=v
            return a
        obj=json.loads(state.read_text(encoding="utf-8-sig"),object_pairs_hook=unique)
        if not isinstance(obj,dict) or obj.get("complete") is not True or obj.get("restored"):
            raise ValueError("receipt is not for a completed, active installation")
        files=obj.get("files")
        if not isinstance(files,dict) or MOD+".mod" not in files or MOD+"/descriptor.mod" not in files:
            raise ValueError("receipt lacks the installed descriptor pair")
        for rel,sha in files.items():
            if not relname(rel) or not isinstance(sha,str) or not HEX.fullmatch(sha) or not(rel==MOD+".mod" or rel.startswith(MOD+"/")):
                raise ValueError("invalid receipt member/digest")
        if len({p.casefold() for p in files})!=len(files): raise ValueError("case collision in receipt")
    except (OSError,ValueError) as e:
        add("FAIL","state.json","Invalid installation receipt: "+str(e))
        return
    if root.name==MOD: root=root.parent
    try:
        files_on_disk={}
        scope=safe_read(root,MOD)
        launcher=safe_read(root,MOD+".mod")
        candidates=[launcher,*sorted(scope.rglob("*"))]
        for p in candidates:
            rel=p.relative_to(root).as_posix()
            safe_read(root,rel)
            if p.is_file(): files_on_disk[rel]=digest(p)
        for p in sorted(files.keys()|files_on_disk.keys()):
            if p not in files: add("FAIL",p,"Unrecorded file in installed AD pair.")
            elif p not in files_on_disk: add("FAIL",p,"Recorded file absent from installed AD pair.")
            elif files[p]!=files_on_disk[p]: add("FAIL",p,"Installed file SHA-256 differs from retained receipt.")
        if files==files_on_disk: add("STATIC PASS","state.json",f"{len(files)} files in the installed AD pair match receipt exactly (no extras); integrity is relative to this receipt.")
    except (ValueError,OSError) as e:
        add("FAIL","state.json",str(e))
