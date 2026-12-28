"""Offline assertions against actual game package bytes and the generated controls."""
import io, itertools, tempfile, copy, re, json, sys
from pathlib import Path
from PIL import Image
from panel import HERE,ROOT,ASSETS,LEDGER,loc,panel
from art import Screen
from stage import PINS, stage, digest, MOD, LAYOUT, attach
from verify import parse, T,E,H, simulate

HOST=b'\xef\xbb\xbfguiTypes = { windowType = { name = "countrygovernmentview" # }\n iconType = { name = "child" } text = "x}#" } }'
def rejected(fn,*args,**kw):
    try:fn(*args,**kw)
    except (FileExistsError,ValueError):return
    raise AssertionError('negative control accepted')

def setup(tmp):
    game=tmp/'game'
    path=game/LAYOUT
    path.parent.mkdir(parents=True)
    path.write_bytes(HOST)
    (game/'missions').mkdir()
    (game/'missions/USA_Missions.txt').write_bytes(b'usa_missions_main = { potential = { tag = USA } } other = { slot = 3 }')
    return game,path

def check_bindings(gui,rules,gfx,rows,root):
    window,=parse(gui).children('windowType')
    elems={c.scalar('name'):c for c in window.children() if c.scalar('scripted')=='yes'}
    nodes=parse(rules).children()
    r={c.scalar('name'):c for c in nodes}
    assert len(r)==len(nodes)==len(elems)+1 and set(r)==set(elems)|{window.scalar('name')}
    assert window.scalar('scripted')=='yes'
    sprites=parse(gfx).first('spriteTypes').children()
    assert len(sprites)==len(ASSETS)
    seen=set()
    for sprite in sprites:
        path=sprite.scalar('texturefile')
        k=Path(path).stem.removeprefix('ad_g10_')
        assert sprite.scalar('name')=='GFX_ad_g10_'+k and sprite.scalar('name')+'"' in gui
        with Image.open(root/path) as im:
            im.load()
            assert im.format=='DDS' and im.size==ASSETS[k] and im.getbbox()
        seen.add(k)
    assert seen==set(ASSETS)
    events={n.scalar('id'):n for n in parse((root/H).read_text()).children('country_event')}
    tree=tuple(parse((root/p).read_text()) for p in (T,E))+(events,)
    keys=set()
    for name,c in elems.items():
        rule=r[name]
        assert rule.key=={'guiButtonType':'custom_button','instantTextBoxType':'custom_text_box','iconType':'custom_icon'}[c.key]
        for key in [c.scalar('text'),c.scalar('buttonText'),rule.scalar('tooltip')]:
            if key:keys.add(key)
        if rule.key!='custom_button':continue
        action,=rule.first('effect').children()
        limit,call=action.children()
        assert action.key=='if' and limit.key=='limit' and limit.scalar('tag')=='USA' and limit.scalar('ai')=='no' and limit.scalar('has_country_flag')=='ad_g2_federal_act_done'
        if 'pay_' in name:
            k=name.split('pay_')[1]
            assert call.key=='ad_24_do_'+k and call.value=='yes' and rule.first('trigger').scalar('ad_24_can_'+k)=='yes'
            guard=tree[0].first('ad_24_can_'+k)
            price=guard.scalar('treasury')
            assert all(label.endswith(' · '+price) for label in rows[c.scalar('buttonText')])
            assert tree[1].first(call.key).first('if').first('limit').scalar('ad_24_can_'+k)=='yes'
        else:
            assert call.key=='country_event' and call.scalar('days') is None
            event=events[call.scalar('id')]
            assert event.first('trigger').scalar('ai')=='no' and event.first('trigger').scalar('tag')=='USA' and not event.first('immediate')
    assert keys==set(rows)
    return tree,r

def exercise(tree,r,layout):
    simulate(tree)
    count=0
    for h,s,case in itertools.product(range(5),range(5),range(10)):
        f=Screen(tree,h,s)
        state=f.s
        if case==1:state['treasury']=24
        if case==2:state['is_at_war']='yes'
        if case==3:state['flags'].remove('ad_federal_laws_rewarded')
        if case==4:state['mods']['ad_exp_law_federal']=365
        if case==5:state['flags'].update(['ad_21_break','ad_v04_union_crisis','ad_v04_union_convention'])
        if case==6:state['flags'].update(['ad_v12_republican_program','ad_v04_union_resolved'])
        if case==7:state['mods'].update({'ad_21_impasse':1,'ad_21_bond':1,'ad_21_compact':1})
        if case==8:state['stability']=0
        if case==9:state['ad_v09_registered_3']='no'
        before=copy.deepcopy(state)
        visible={n for n,v in r.items() if f.match(v.first('potential'))}
        assert 'ad_g10_panel' in visible
        assert f'ad_g10_house{h}' in visible and f'ad_g10_rift{s}' in visible
        assert len(visible)==34,len(visible)
        boxes=[]
        for n,kind,x,y,w,height,tex in layout:
            if n not in visible:continue
            assert x>=0 and y>=0 and x+w<=480 and y+height<=512
            assert all(x+w<=u or u+a<=x or y+height<=v or v+b<=y for u,v,a,b in boxes),n
            boxes.append((x,y,w,height))
            if '_pay_' in n:
                index=(y-192)//57*2+(x==244)
                ready=f.match(r[n].first('trigger'))
                assert ready==(f'ad_g10_reason{index}_0' in visible)
                if not ready:assert not any(q.startswith(f'ad_g10_reason{index}_') and q.endswith('_'+str(len([z for z in r if z.startswith(f'ad_g10_reason{index}_')])-1)) for q in visible)
        assert state==before
        for key,value in [('tag','FRA'),('ai','yes'),('flags',set())]:
            state[key]=value
            assert not f.match(r['ad_g10_panel'].first('potential'))
            for n in visible:
                if r[n].key=='custom_button':assert not f.match(r[n].first('effect').first('if').first('limit'))
            state[key]=before[key]
        count+=1
    return count

def main():
    assert __debug__
    gui,rules,gfx,rows,layout=panel()
    bad=[HOST+HOST,HOST[:-1],HOST.replace(b'windowType',b'iconType'),HOST.replace(b'name = "child"',b'name = "ad_g10_board"'),
         HOST.replace(b'countrygovernmentview',b'other'),attach(HOST,gui),HOST+b'"',HOST.replace(b'# }',b'name = "duplicate" # }')]
    for data in bad:rejected(attach,data,gui)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        game,path=setup(tmp)
        for profile in PINS:
            out=tmp/profile
            args=profile,game,out,path,digest(HOST)
            rejected(stage,*args,scale=1.5)
            rejected(stage,profile,game,out,path,'bad')
            rejected(stage,profile,game,game/'nested',path,digest(HOST))
            stage(*args)
            rejected(stage,*args)
            root=out/MOD
            assert (root/LAYOUT).read_bytes().replace(b'\n'+gui.encode(),b'')==path.read_bytes()==HOST
            assert (root/'common/custom_gui/ad_g10.txt').read_text()==rules
            assert (root/'interface/ad_g10.gfx').read_text()==gfx
            assert (root/'localisation/ad_g10_l_english.yml').read_bytes()==loc(rows,'RU' if 'GEKS' in profile else 'EN')
            tree,r=check_bindings(gui,rules,gfx,rows,root)
            for mutant in [rules.replace('ad_24_do_bond','ad_24_do_compact'),rules.replace('id = american_destiny.4500','id = american_destiny.4000 days = 1')]:
                try:check_bindings(gui,mutant,gfx,rows,root)
                except AssertionError:continue
                raise AssertionError('mutation not detected')
            print(profile,len(r),'bindings',len(rows),'labels',exercise(tree,r,layout),'projection cases')
    print('H11 static and finite simulation OK. Synthetic host only.')

if __name__=='__main__':main()
