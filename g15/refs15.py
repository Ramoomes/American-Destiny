"""Verify selected exact sources locally. Publish only metadata, never original bytes."""
from style import *
import sys,struct
SPRITES=['GFX_choose_language_bg',TAB,'GFX_button_straight_152_32','GFX_standard_button_224',
         'GFX_piety_bar_bg','GFX_statist_vs_orangist_frame','GFX_war_overview_indicator',
         'GFX_text_adm','GFX_text_mil','GFX_text_dip','GFX_icon_gold_font_medium',STAR,FRAME,'GFX_shield_small']
def audit_refs(path,flat=False):
    def rows(n):return list(csv.DictReader((path/(n+'.csv')).open(encoding='utf-8-sig')))
    allassets=rows('assets')
    index={r['path']:r for r in allassets if r['source']=='base'}
    sprites=rows('sprites')
    gui=rows('gui_elements')
    assert len(allassets)==17339 and len(sprites)==9361 and len(gui)==8857
    hashes={}
    def check(k):
        r=index[k]
        p=path/(Path(k).name if flat else r['raw'])
        assert sha(p)==r['sha256'] and p.stat().st_size==int(r['bytes']),k
        hashes[k]=r['sha256']
        return p
    matrix=[]
    for name in SPRITES:
        variants=[s for s in sprites if s['name']==name and s['source']=='base']
        assert variants,name
        textures=set()
        for s in variants:
            k=s['texture']
            src=check(s['definition']).read_bytes().decode('latin1')
            i=int(s['line'])
            definition='\n'.join(src.splitlines()[i-1:i+16]).split('}')[0]
            assert name in definition and k in re.sub(r'[/\\]+','/',definition),(name,i,k)
            raw=check(k)
            textures.add(k)
            r=index[k]
            image=path/(Path(r['preview']).name if flat else r['preview'])
            assert struct.unpack('>II',image.read_bytes()[16:24])==(int(r['width']),int(r['height'])),k
            if raw.suffix=='.dds':assert struct.unpack_from('<II',raw.read_bytes(),12)==(int(r['height']),int(r['width']))
            matrix.append([name,s['kind'],s['source'],s['definition'],i,k,r['width'],r['height'],s['frames'] or 1,sha(raw),sha(image)])
        if name!='GFX_shield_small':assert len(textures)==1
    for k in ['common/custom_gui/example.txt','common/custom_gui/mission_previews.txt','interface/provinceview.gui','interface/countrygovernmentview.gui','interface/achievements.gui','gfx/interface/client_state_symbols_mini.dds']:
        check(k)
    for tag in ['USA','GBR','NED','SPA','JAP','POR','MEX','BRA']:
        k='gfx/flags/'+tag+'.tga'
        r=index[k]
        img=path/(Path(r['preview']).name if flat else r['preview'])
        matrix.append([tag,'flag','base','GFX_shield_small','',k,128,128,1,sha(check(k)),sha(img)])
    csvout('ASSET_PROVENANCE','name kind origin definition line texture width height frames sha256 preview_sha256',matrix)
    (ROOT/'g15/native.json').write_text(json.dumps({'sprites':SPRITES,'files':hashes},indent=2,sort_keys=True)+'\n')
    print(len(hashes),'exact original files',len(matrix),'bindings')
if __name__=='__main__':audit_refs(Path(sys.argv[1]),'--flat' in sys.argv)
