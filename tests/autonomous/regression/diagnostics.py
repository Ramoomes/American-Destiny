"""Optional local, read-only import of a redacted v22 Helper diagnostic archive (no saves/images)."""
import json
import re
import zipfile
import zlib
from pathlib import PurePosixPath
from package import PIN, record, relname

# Log claims are classified only for specific historical symptoms. No raw log text, user IDs,
# absolute paths, screenshots, or game saves enter the machine-readable report.
RULES = {
    "ship_cost": (re.compile(r'\bship_cost\b',re.I),re.compile(r'unknown|unrecogniz|unrecognis|unsupported|not valid|invalid|unexpect|malformed',re.I)),
    "ad_ext_open_door": (re.compile(r'\bad_ext_open_door\b',re.I),re.compile(r'unknown|unrecogniz|unrecognis|not valid|invalid|unexpect|malformed',re.I)),
    "mission_parse": (re.compile(r'\bmissions[/\\]ad_[^\s:]+',re.I),re.compile(r'parse error|unexpected token|unexpected end|malformed|unexpected eof',re.I)),
    "missing_custom_gfx": (re.compile(r'\b(?:GFX_)?ad_\w+',re.I),re.compile(r'could not find.*(?:sprite|texture|\.dds)|(?:sprite|texture|\.dds).*not found|failed to (?:load|open).*\.dds',re.I)),
}

def check(path,out):
    def add(status,name,f,msg,line=None):record(out,"historical_diagnostics",status,"diagnostics."+name,f,msg,line)
    try:
        with zipfile.ZipFile(path) as z:
            infos=z.infolist()
            if len(infos)>4096:raise ValueError("Too many members")
            selected={}
            for i in infos:
                n=i.orig_filename
                base=PurePosixPath(n).name
                if base not in ("report.json","error.log"):continue
                pp=PurePosixPath(n)
                if not relname(n) or len(pp.parts)!=2 or not pp.parts[0].startswith("AD22_Diagnostics_") or base in selected:
                    raise ValueError("Ambiguous or nonstandard diagnostic path")
                if i.file_size>(128*1024 if base=="report.json" else 8*1024*1024):
                    raise ValueError("Diagnostic member exceeds read bound")
                selected[base]=i
            if "report.json" not in selected:raise ValueError("No unique report.json")
            meta=json.loads(z.read(selected["report.json"]).decode("utf-8-sig"))
            if (not isinstance(meta,dict) or meta.get("version")!="1.37.5" or
                not isinstance(meta.get("edition"),str) or meta["edition"]+".zip" not in PIN or
                meta.get("complete") is not True):
                raise ValueError("Edition/1.37.5/complete does not match v22 factory Helper report")
            integ=meta.get("integrity")
            if type(integ) is not bool:raise ValueError("Missing Boolean integrity result")
            add("STATIC PASS" if integ else "FAIL","recorded_integrity","report.json",
                "Recorded Helper inventory result was "+str(integ).lower()+" at collection time; not an independent re-hash of the installed pair.")
            if "error.log" not in selected:
                add("BLOCKED","log","error.log","No filtered engine log in this diagnostic archive.");return
            if selected["error.log"].filename.split("/")[0]!=selected["report.json"].filename.split("/")[0]:
                raise ValueError("Report and log from different session roots")
            log=z.read(selected["error.log"]).decode("utf-8-sig",errors="replace")
            hits=set()
            for n,l in enumerate(log.splitlines(),1):
                for rule,pats in RULES.items():
                    if all(p.search(l) for p in pats):
                        hits.add(rule)
                        add("FAIL",rule,"error.log",
                            "Recorded diagnostic line matches a named failure signature; no fresh game run or attribution to current installation.",n)
            for rule in RULES:
                if rule not in hits:add("NOT TESTED",rule,"error.log","No matching signature in retained filtered log; absence does not clear this hypothesis.")
    except (ValueError,OSError,KeyError,RuntimeError,EOFError,zipfile.BadZipFile,zlib.error) as e:
        add("BLOCKED","input","diagnostics.zip","Unable to authenticate expected diagnostic format: "+type(e).__name__+".")

