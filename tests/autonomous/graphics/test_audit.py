#!/usr/bin/env python3
"""Golden -> deliberately broken -> recovered, via the public CLI; fixtures are temporary."""
import argparse,codecs,csv,json,math,shutil,struct,subprocess,sys,tempfile
from pathlib import Path
from PIL import Image
from audit import ALPHABET

HERE=Path(__file__).resolve().parent
GFX='''spriteTypes = {
spriteType = { name = "GFX_ad_a" texturefile = "gfx/interface/missions/ad_a.dds" }
spriteType = { name = "GFX_ad_e" texturefile = "gfx/event_pictures/ad_e.dds" }
spriteType = { name = "GFX_ad_gui" texturefile = "gfx/interface/ad_gui.tga" }
}'''
EVENT='''country_event = {
 id = american_destiny.100
 title = ad_e_title
 desc = ad_e_desc
 picture = ad_e
 option = { name = ad_accept }
}
country_event = { id = american_destiny.101 title = ad_e_title desc = ad_e_desc option = { name = ad_accept } }
'''
BASE_LOCAL='l_english:\n ad_a_title:0 "Start"\n ad_a_desc:0 "See $ad_hint$"\n ad_hint:0 "Find a fresh lake."\n ad_e_title:0 "Lake"\n ad_e_desc:0 "A freshwater lake."\n ad_accept:0 "Accept"\n'
MISSION='ad_series = { slot = 1 ad_a = { required_missions = { } icon = ad_a trigger = { always = yes } effect = { } } }'
GUI='guiTypes = { iconType = { name = "ad_button" spriteType = "GFX_ad_gui" } }'
LOC='localisation/ad_l_english.yml';ART='gfx/interface/missions/ad_a.dds';IMG='gfx/event_pictures/ad_e.dds';TGA='gfx/interface/ad_gui.tga'
SREG='interface/ad.gfx';SGUI='interface/ad.gui';SEVENT='events/ad.txt';SMISS='missions/ad.txt'
def dds(size=(59,63),mission=True,opaque=False):
    w,h=size;vals=[0]*31
    vals[:7]=[124,0x100f if mission else 0x81007,h,w,w*4 if mission else math.ceil(w/4)*math.ceil(h/4)*8,0,0]
    if mission:
        vals[18:26]=[32,65,0,32,0xff0000,0xff00,0xff,0xff000000]
        data=b''.join(bytes([70,115,150,255 if opaque or i%2 else 0]) for i in range(w*h))
    else:
        vals[18:26]=[32,4,struct.unpack('<I',b'DXT1')[0],0,0,0,0,0];data=bytes(math.ceil(w/4)*math.ceil(h/4)*8)
    vals[26]=0x1000
    return b'DDS '+struct.pack('<31I',*vals)+data
def write(root,name,b):
    f=root/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b if isinstance(b,bytes) else b.encode())
def setup(root):
    for path,s in [(SREG,GFX),(SGUI,GUI),(SEVENT,EVENT),(SMISS,MISSION),(LOC,codecs.BOM_UTF8+BASE_LOCAL.encode()),(ART,dds()),(IMG,dds((512,132),False))]:write(root,path,s)
    Image.new('RGBA',(8,8),(0,40,60,180)).save(root/TGA)
def runner(root,out,reg,mp,edition):
    args=[sys.executable,str(HERE/'audit.py'),'--root',str(root),'--edition',edition,'--json',str(out),'--art-registry',str(reg),'--geks-map',str(mp)]
    p=subprocess.run(args,capture_output=True,text=True,timeout=30)
    if p.returncode not in (0,1) or not out.is_file(): raise RuntimeError(f'Invalid audit exit {p.returncode}: {p.stderr}')
    doc=json.loads(out.read_text());out.unlink()
    return (p.returncode,doc)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--json',type=Path);opts=ap.parse_args()
    results=[]
    with tempfile.TemporaryDirectory() as td:
        work=Path(td);root=work/'mod';out=work/'run.json';reg=work/'registry.csv';mp=work/'mapping.json'
        reg.write_text('type,id,sprite,path\nmission,ad_a,ad_a,'+ART+'\nevent,american_destiny.100,ad_e,'+IMG+'\n',encoding='utf-8')
        # Synthetic bijection for mutation testing only, not the project's authentic GEKS map.
        mapping={c:0xe000+i for i,c in enumerate(sorted(ALPHABET))};mapping['К']=11;mp.write_text(json.dumps(mapping),encoding='utf-8')
        setup(root)
        golden=runner(root,out,reg,mp,'EN_Safe')
        assert golden[0]==0,golden
        assert golden[1]['metrics']['images_decoded']==3
        assert golden[1]['metrics']['events_without_explicit_picture']==1
        assert golden[1]['metrics']['sprite_refs_resolved']==3
        mutations=[
         ('localization_mandatory_key',LOC,lambda b:b.replace(b'ad_a_title:',b'ad_a_not_title:'),'loc.mission'),
         ('localization_inline_link',LOC,lambda b:b.replace(b'$ad_hint$',b'$ad_absent$'),'loc.inline'),
         ('localization_duplicate',LOC,lambda b:b+b' ad_hint:0 "Duplicate"\n','loc.duplicate'),
         ('localization_invalid_utf8',LOC,lambda b:b.replace(b'Start',b'\xff'),'loc.encoding'),
         ('localization_missing_bom',LOC,lambda b:b[len(codecs.BOM_UTF8):],'loc.bom'),
         ('localization_unterminated_line',LOC,lambda b:b.replace(b'Start"',b'Start'),'loc.line'),
         ('localization_unreplaced_marker',LOC,lambda b:b.replace(b'Start',b'{{TODO}}'),'loc.placeholder'),
         ('unregistered_mission_icon',SMISS,lambda b:b.replace(b'icon = ad_a',b'icon = ad_missing'),'mission.icon'),
         ('unregistered_event_picture',SEVENT,lambda b:b.replace(b'picture = ad_e',b'picture = ad_unknown'),'event.picture'),
         ('removed_active_event_override',SEVENT,lambda b:b.replace(b'picture = ad_e',b''),'art.registry.binding'),
         ('gui_unknown_sprite',SGUI,lambda b:b.replace(b'GFX_ad_gui',b'GFX_ad_missing'),'gui.sprite'),
         ('gfx_duplicate_sprite',SREG,lambda b:b.replace(b'GFX_ad_gui',b'GFX_ad_a'),'sprite.duplicate'),
         ('gui_unbalanced',SGUI,lambda b:b.strip()[:-1],'asset.structure'),
         ('registered_texture_absent',SREG,lambda b:b.replace(b'ad_gui.tga',b'ad_absent.tga'),'texture.path'),
         ('texture_tga_truncated',TGA,lambda b:b[:40],'texture.decode'),
         ('texture_dds_truncated',IMG,lambda b:b[:256],'texture.decode'),
         ('icon_wrong_dimensions',ART,lambda b:dds((58,62)),'texture.dimensions'),
         ('icon_without_transparency',ART,lambda b:dds(opaque=True),'texture.alpha'),
         ('format_mismatch',TGA,lambda b:dds(),'texture.decode'),
        ]
        for case,path,mutate,expected in mutations:
            f=root/path;orig=f.read_bytes();f.write_bytes(mutate(orig))
            rc,broken=runner(root,out,reg,mp,'EN_Safe');f.write_bytes(orig)
            rc2,repaired=runner(root,out,reg,mp,'EN_Safe')
            hits=[x for x in broken['findings'] if x['status']=='FAIL' and x['check']==expected]
            assert rc==1 and hits and rc2==0 and repaired==golden[1],(case,rc,broken)
            results.append({'case':case,'detector':expected,'good_rc':0,'bad_rc':rc,'restored_rc':rc2,'finding':hits[0]})
        # A missing vanilla sprite is not proof of a broken mod without vanilla resources.
        p=root/SGUI;orig=p.read_bytes();p.write_bytes(orig.replace(b'GFX_ad_gui',b'GFX_vanilla_icon'))
        rc,doc=runner(root,out,reg,mp,'EN_Safe');assert rc==0 and any(r['status']=='BLOCKED' and r['check']=='gui.sprite' for r in doc['findings'])
        p.write_bytes(orig)
        # VT is a legal GEKS glyph. It must not be mistaken for a newline.
        p=root/LOC;src=p.read_bytes();p.write_bytes(src.replace(b'Start','Кот'.translate({ord(k):chr(v) for k,v in mapping.items()}).encode()))
        rc,base=runner(root,out,reg,mp,'RU_GEKS_Safe');assert rc==0 and base['metrics']['entries_with_geks_glyphs']==1,base
        encoded=p.read_bytes();p.write_bytes(encoded.replace(b'\x0b','К'.encode()))
        br,doc=runner(root,out,reg,mp,'RU_GEKS_Safe');p.write_bytes(encoded)
        rr,new=runner(root,out,reg,mp,'RU_GEKS_Safe');assert br==1 and rr==0 and base==new
        hit=next(r for r in doc['findings'] if r['status']=='FAIL' and r['check']=='geks.unencoded')
        results.append(dict(case='geks_unencoded_russian',detector=hit['check'],good_rc=0,bad_rc=br,restored_rc=rr,finding=hit))
        # Absent external data must stay explicitly blocked, not fail or pass.
        mp.unlink();rc,doc=runner(root,out,reg,mp,'RU_GEKS_Safe');assert rc==0 and any(r['status']=='BLOCKED' and r['check']=='geks.codepoints' for r in doc['findings'])
    receipt={'status':'STATIC PASS','mutation_triplets':len(results),'mutations':results,
             'negative_controls':['vanilla sprite unresolved = BLOCKED, not FAIL','event without assigned custom art counted as fallback, not FAIL','missing GEKS map = BLOCKED, not PASS'],
             'scope':'Self-tests of the offline validator only; no game, no GUI display or compatibility evidence.'}
    if opts.json:opts.json.parent.mkdir(parents=True,exist_ok=True);opts.json.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'{len(results)} matched good→broken→restored trials; 3 evidence-boundary controls passed')
if __name__=='__main__':main()
