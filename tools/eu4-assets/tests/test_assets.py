import csv, tempfile, unittest, sys, json, subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import asset_find as af

class AssetSearchTests(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.root = Path(self.t.name)
        fixtures = {
          'assets': (['source','path','raw','bytes','sha256','width','height','preview','preview_status'], [
            ['base','gfx/interface/ok.dds','raw/base/gfx/interface/ok.dds','8','a'*64,'80','20','preview/001.png','ok'],
            ['dlc/a','gfx/interface/ok.dds','raw/dlc/a/gfx/interface/ok.dds','8','b'*64,'80','20','preview/002.png','ok']]),
          'sprites': (['source','definition','line','kind','name','texture','frames','effect','resolved_source','raw','preview'],[
            ['base','interface/main.gfx','2','spriteType','GFX_ok','gfx/interface/ok.dds','2','','base','raw/base/gfx/interface/ok.dds','preview/001.png'],
            ['dlc/a','interface/main.gfx','3','spriteType','GFX_ok','gfx/interface/ok.dds','2','','dlc/a','raw/dlc/a/gfx/interface/ok.dds','preview/002.png']]),
          'gui_elements': (['source','definition','line','kind','name','sprite','font','text'],[
            ['base','interface/main.gui','7','guiButtonType','confirm','GFX_ok','vic_29s','OK']])}
        for name,(fields,rows) in fixtures.items():
            with (self.root/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
                w=csv.writer(f);w.writerow(fields);w.writerows(rows)
    def tearDown(self): self.t.cleanup()
    def test_exact_sprite_keeps_dlc_variants(self):
        result=af.Catalog(self.root).search('GFX_ok',kind='sprite')
        self.assertEqual({r['source'] for r in result},{'base','dlc/a'})
        self.assertTrue(all(r['frames']=='2' for r in result))
    def test_exact_name_ranks_declaration_before_gui_usage(self):
        result=af.Catalog(self.root).search("GFX_ok",limit=1)
        self.assertEqual(result[0]["record"],"sprite")
    def test_gui_purpose_links_base_and_marks_ambiguous(self):
        result=af.Catalog(self.root).search('confirm',kind='gui')[0]
        self.assertEqual(result['sprites'][0]['source'],'base')
        self.assertEqual(len(result['sprites']),2)
        self.assertTrue(result['ambiguous'])
    def test_path_source_filter(self):
        result=af.Catalog(self.root).search('gfx\\interface\\ok.dds',kind='asset',source='base')
        self.assertEqual(len(result),1);self.assertEqual(result[0]['preview'],'preview/001.png')
    def test_category_buttons(self):
        result=af.Catalog(self.root).search('',kind='gui',category='buttons')
        self.assertEqual(result[0]['kind'],'guiButtonType')
    def test_empty_and_missing(self):
        self.assertEqual(af.Catalog(self.root).search('not_present'),[])
        with self.assertRaises(ValueError): af.Catalog(self.root/'missing')
    def test_safe_path(self):
        self.assertEqual(af.safe_path(self.root,'preview/001.png'),self.root/'preview/001.png')
        for bad in ['../evil','/etc/passwd','C:/oops','preview/../../bad']:
            with self.assertRaises(ValueError): af.safe_path(self.root,bad)
    def test_cli(self):
        result=subprocess.run([sys.executable,str(Path(af.__file__)),'--catalog',str(self.root),'GFX_ok','--kind','sprite','--json','--limit','1'],capture_output=True,text=True,check=True)
        self.assertEqual(len(json.loads(result.stdout)),1)

if __name__=='__main__': unittest.main()
