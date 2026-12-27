"""Isolated control -> deliberate error -> restored; nothing generated in mod directories."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZIP_STORED,ZipFile
from check import main
from package import digest, MOD, PIN, release, verify_zip

def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding="utf8")
    return p

class Controls(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.tmp=Path(t.name)
        self.mod=self.tmp/"installed"/MOD
        self.ext=self.tmp/"reference"
        self.report=self.tmp/"result.json"
        write(self.mod/"descriptor.mod", 'name = "Synthetic AD"\nsupported_version="1.37.5"\n')
        write(self.mod.parent/(MOD+".mod"), 'path="mod/'+MOD+'"\n')
        self.payload=write(self.mod/"common/scripted_effects/ad.txt",'ad_demo = { set_country_flag = ad_flag }\n')
        write(self.ext/"launcher-settings.json",'{"version":"1.37.5"}')
        write(self.ext/"missions/aa.txt",'test_series = { slot=1 }\n')
        write(self.ext/"events/aa.txt",'namespace=synthetic\ncountry_event = { id = synthetic.1 }\n')
        self.g=self.tmp/"geks"
        write(self.g/"descriptor.mod",'name="Synthetic GEKS LITE control"')
        write(self.g/"localisation/x.yml",'l_english:\n demo:0 "demo"\n')
    def run_check(self,*args):
        with contextlib.redirect_stdout(io.StringIO()):
            rc=main(["--root",str(self.mod),"--json",str(self.report),*(str(x) for x in args)])
        return rc,json.loads(self.report.read_text())["findings"]
    def status(self, pair,check,s):
        code,rows=pair
        self.assertIn((check,s),[(x["check"],x["status"]) for x in rows])
        self.assertEqual(code,int(any(x["status"]=="FAIL" for x in rows)))
    def test_receipt(self):
        scope=self.mod.parent
        receipt={p.relative_to(scope).as_posix():digest(p) for p in scope.rglob("*") if p.is_file()}
        state=write(self.tmp/"state.json",json.dumps(dict(complete=True,files=receipt)))
        orig=self.payload.read_bytes()
        self.status(self.run_check("--state",state),"install.inventory","STATIC PASS")
        self.payload.write_bytes(orig+b"# byte difference\n")
        self.status(self.run_check("--state",state),"install.inventory","FAIL")
        self.payload.write_bytes(orig)
        self.status(self.run_check("--state",state),"install.inventory","STATIC PASS")
        extra=write(self.mod/"events/extra.txt","demo = yes")
        self.status(self.run_check("--state",state),"install.inventory","FAIL")
        extra.unlink()
        self.status(self.run_check("--state",state),"install.inventory","STATIC PASS")
    def test_duplicate_id(self):
        def run():return self.run_check("--vanilla",self.ext)
        self.status(run(),"compat.duplicate_id","STATIC PASS")
        p=write(self.mod/"common/scripted_effects/z.txt",'# ad_demo = {}\nother = { text = "ad_demo = {" }\nad_demo = {}\n')
        result=run();self.status(result,"compat.duplicate_id","FAIL")
        self.assertEqual(next(r["line"] for r in result[1] if r["check"]=="compat.duplicate_id" and r["status"]=="FAIL"),3)
        p.unlink();self.status(run(),"compat.duplicate_id","STATIC PASS")
    def test_file_override(self):
        args=("--vanilla",self.ext)
        r="common/scripted_effects/ad.txt"
        p=write(self.ext/r,self.payload.read_text())
        self.status(self.run_check(*args),"compat.vanilla","STATIC PASS")
        p.write_bytes(p.read_bytes()+b"# diff\n")
        self.status(self.run_check(*args),"compat.vanilla.path_override","FAIL")
        # A reviewed exception must be bound to both digests; later edits invalidate it.
        allow=write(self.tmp/"allow.json",json.dumps([dict(reference="vanilla",path=r,reference_sha256=digest(p),mod_sha256=digest(self.payload))]))
        self.status(self.run_check(*args,"--allow",allow),"compat.vanilla","STATIC PASS")
        self.payload.write_bytes(self.payload.read_bytes()+b"# unreviewed")
        self.status(self.run_check(*args,"--allow",allow),"compat.vanilla.path_override","FAIL")
        p.write_bytes(self.payload.read_bytes())
        self.status(self.run_check(*args),"compat.vanilla","STATIC PASS")
    def test_cross_file_localisation(self):
        args=("--geks",self.g)
        fixture=write(self.mod/"localisation/ad.yml",'l_english:\n private:0 "not shared"\n')
        self.status(self.run_check(*args),"compat.geks","STATIC PASS")
        write(fixture,'l_english:\n demo:0 "literal difference"\n')
        self.status(self.run_check(*args),"compat.geks.id_collision","FAIL")
        write(fixture,'l_french:\n demo:0 "different language"\n')
        self.status(self.run_check(*args),"compat.geks","STATIC PASS")
    def test_blocked_not_pass(self):
        for name in ("compat.geks","compat.vanilla","install.inventory"):
            self.status(self.run_check(),name,"BLOCKED")
        write(self.ext/"launcher-settings.json",'{"version":"1.37.50"}')
        self.status(self.run_check("--vanilla",self.ext),"compat.vanilla","BLOCKED")
    def test_distro_manifest(self):
        repo=self.tmp/"repo"
        raw="".join(f"{h}  dist/{k}\n" for k,h in PIN.items())
        f=write(repo/"v22/SHA256SUMS",raw)
        def selected():
            out=[];release(repo,out)
            return next(x["status"] for x in out if x["check"]=="release.manifest")
        self.assertEqual(selected(),"STATIC PASS")
        f.write_text(raw.replace(list(PIN.values())[0],"0"*64))
        self.assertEqual(selected(),"FAIL")
        f.write_text(raw);self.assertEqual(selected(),"STATIC PASS")
    def test_historical_import(self):
        report=dict(complete=True,edition="American_Destiny_2.2_RU_GEKS_Safe",version="1.37.5",integrity=True)
        zpath=self.tmp/"AD22_Diagnostics_control.zip"
        def run(log):
            with ZipFile(zpath,"w") as z:
                z.writestr("AD22_Diagnostics_1/report.json",json.dumps(report))
                z.writestr("AD22_Diagnostics_1/error.log",log)
                z.writestr("AD22_Diagnostics_1/test.eu4","ignored")
            return self.run_check("--diagnostics",zpath)
        pair=run("unrelated warning")
        self.status(pair,"diagnostics.recorded_integrity","STATIC PASS")
        self.status(pair,"diagnostics.ship_cost","NOT TESTED")
        pair=run("path PRIVATE_PATH: Unknown modifier: ship_cost")
        self.status(pair,"diagnostics.ship_cost","FAIL")
        self.assertNotIn("PRIVATE_PATH",self.report.read_text())
        self.status(run("harmless"),"diagnostics.ship_cost","NOT TESTED")
        report["version"]="1.36.1"
        self.status(run("Unknown modifier: ship_cost"),"diagnostics.input","BLOCKED")
    def test_helper_member_mutation(self):
        import package
        zpath=self.tmp/"helper.zip"; folder=package.PRE+"Test_Helper"
        entries={"Helper.py": b"synthetic verified helper", "Test.cmd":b"synthetic cmd", "START.md":b"fixture",
                 "SHA256SUMS": "".join(v+"  dist/"+k+"\n" for k,v in PIN.items()).encode(),
                 package.PRE+"RU_GEKS_Safe.zip":b"synthetic payload"}
        digests={k:hashlib.sha256(v).hexdigest() for k,v in entries.items()}
        original=entries["Helper.py"]
        def get(edited):
            with ZipFile(zpath,"w") as z:
                for k,v in entries.items():
                    z.writestr(folder+"/"+k, edited if k=="Helper.py" else v)
            out=[]
            with patch.object(package,"HELPER_MEMBERS",digests):
                verify_zip(zpath,folder,"synthetic_helper.zip",lambda status,*rest:out.append(status),helper=True)
            return out
        self.assertEqual(get(original),["STATIC PASS"])
        self.assertEqual(get(b"changed helper code"),["FAIL"])
        self.assertEqual(get(original),["STATIC PASS"])

    def test_release_zip_crc(self):
        zpath=self.tmp/"control.zip"; folder="control"
        with ZipFile(zpath,"w",ZIP_STORED) as z:
            for n in (MOD+"/descriptor.mod",MOD+".mod","install.py",MOD+"/missions/ad_v2.txt",MOD+"/localisation/ad_v2_l_english.yml"):
                z.writestr(folder+"/"+n,("unique-payload:"+n).encode())
        def status():
            out=[]
            verify_zip(zpath,folder,"control.zip",lambda s,*rest:out.append(s))
            return out
        self.assertEqual(status(),["STATIC PASS"])
        original=zpath.read_bytes()
        zpath.write_bytes(original.replace(b"unique-payload:",b"broken-payload:",1))
        self.assertEqual(status(),["FAIL"])
        zpath.write_bytes(original)
        self.assertEqual(status(),["STATIC PASS"])

if __name__=="__main__":unittest.main(verbosity=2)
