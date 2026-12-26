"""Build from immutable v2 inputs. Do not regenerate the old packages."""
import sys
from pathlib import Path
HERE22=Path(__file__).resolve().parent
ROOT=HERE22.parent/"v21"
sys.path.append(str(ROOT))
sys.path.append(str(ROOT.parent/'v2'))
saved_args=sys.argv[:]
if "--art" in sys.argv:sys.argv=sys.argv[:sys.argv.index("--art")]+sys.argv[sys.argv.index("--art")+2:]
from build import *
sys.argv=saved_args
HERE=HERE22
labs={a[6:] for a in sys.argv if a.startswith("--lab-")}
off=set(a[5:] for a in sys.argv if a.startswith('--no-'))
events21=[]
acts=[]
stats={}
procedures=[]
def tr(key,pair):
    assert key not in en or (en[key],ru[key])==pair,key
    label(key,*pair)
    return key
def flag(key):return 'has_country_flag = ad_'+key
def setf(key):return 'set_country_flag = ad_'+key
def notf(key):return 'NOT = { '+flag(key)+' }'
def change(path,marker,repl):
    assert marker in files[path],marker
    files[path]=files[path].replace(marker,repl)
def after(path,key,body):
    mark=setf(key)
    change(path,mark,mark+' '+body)
def mod(id,title,value,days=730,local=False):
    key=tr('ad_21_'+id,title)
    stats[key]=value
    return 'add_'+('province' if local else 'country')+'_modifier = { name = '+key+' duration = '+str(days)+' }'
def act(id,title,desc,pre,allow,action,hint='',repeat=False):
    k='ad_21_'+id
    tr(k+'_title',title)
    tr(k+'_desc',desc)
    if not repeat:
        pre+=' '+notf('21_'+id+'_done')
        action=setf('21_'+id+'_done')+' '+action
    show='provinces_to_highlight = { '+hint+' }' if hint else ''
    acts.append(f'''    {k} = {{
        potential = {{ tag = USA ai = no {pre} }}
        {show}
        allow = {{ {allow} }}
        effect = {{ {action} }}
        ai_will_do = {{ factor = 0 }}
    }}
''')
def call(num,days=0):return 'country_event = { id = american_destiny.'+str(num)+(f' days = {days}' if days else '')+' }'
def event(num,title,desc,options,pre="",immediate="",recipient="tag = USA"):
    k='ad_21_e'+str(num)
    tr(k+'_t',title);tr(k+'_d',desc)
    optionscript=''
    for i,(name,effect,condition) in enumerate(options):
        n=tr(k+'_o'+str(i),name)
        gate='trigger = { '+condition+' }' if condition else ''
        optionscript+=f'    option = {{ name = {n} {gate} {effect} }}\n'
    start='immediate = { '+immediate+' }' if immediate else ''
    events21.append(f'''country_event = {{
    id = american_destiny.{num}
    title = {k}_t
    desc = {k}_d
    is_triggered_only = yes
    trigger = {{ {recipient} {pre} }}
    {start}
{optionscript}}}
''')
def has(v,n):return f'check_variable = {{ which = ad_21_{v} value = {n} }}'
def put(v,n):return f'set_variable = {{ which = ad_21_{v} value = {n} }}'
def move(v,step):
    test=has(v,1) if step<0 else 'NOT = { '+has(v,4)+' }'
    return 'if = { limit = { '+test+' } change_variable = { which = ad_21_'+v+' value = '+str(step)+' } }'
def mission(key,effect):after('missions/ad_v2.txt',key+'_rewarded',effect)
def init():
    import congress
    congress.apply(sys.modules[__name__])
    congress.sessions(sys.modules[__name__])
    import communities
    communities.apply(sys.modules[__name__])
    import states
    states.apply(sys.modules[__name__])
    import enterprise,west
    enterprise.apply(sys.modules[__name__])
    west.apply(sys.modules[__name__])
    import lab
    lab.apply(sys.modules[__name__])
    import links
    links.apply(sys.modules[__name__])
    files['events/ad_21.txt']='namespace = american_destiny\n'+''.join(events21)
    files['decisions/ad_21.txt']='country_decisions = {\n'+''.join(acts)+'}\n'
    files['common/event_modifiers/ad_21.txt']=''.join(f'{k} = {{ {v} }}\n' for k,v in stats.items())
    if procedures:files['common/scripted_effects/ad_21.txt']='\n'.join(procedures)
init()
label('ad_v2_joint_reform','Joint appropriations committee','Согласительная бюджетная комиссия')
label('ad_v2_joint_reform_desc','At equal strength the chambers can share oversight of federal receipts.','При равновесии сил палаты могут совместно контролировать федеральные сборы.')
label('ad_v2_county_reform_desc','A local majority after the party debate may delegate revenue to county conventions.','После партийных дебатов местное большинство может передать часть сборов округам.')
label('ad_v2_treasury_reform_desc','A central majority after the party debate may place collectors under the Treasury.','После партийных дебатов сторонники центра могут подчинить сборщиков казначейству.')
art.root=HERE
if not (HERE/'pack').exists():
    with zipfile.ZipFile(HERE/'Artwork.zip') as z:z.extractall(HERE)
files["missions/ad_v2.txt"]=re.sub(r"(?m)^ +#.*\n","",files["missions/ad_v2.txt"])
assets=art.bind(files,HERE/'pack')
assert len(assets)==92
def package(lang,strings):
    assert en.keys()==ru.keys()
    for path,s in files.items():
        assert s.count('{')==s.count('}'),path
    text='l_english:\n'+''.join(f' {k}:0 "{v}"\n' for k,v in sorted(strings.items()))
    if lang=='RU':
        encoded=convert(text,mapping(),'encode')
        assert convert(encoded,mapping(),'decode')==text
        text=encoded
    name='American_Destiny_2.2_'+lang+('_GEKS' if lang=='RU' else '')+('_Safe' if SAFE else '_Experimental')
    if labs or off:name+='_'+'_'.join(sorted(labs)+['no-'+k for k in sorted(off)])
    mod='american_destiny_v22'
    descriptor=f'name="American Destiny 2.2 {name.split('_')[-1]} {lang}"\nversion="2.2-exp"\nsupported_version="1.37.5"\n'
    payload={mod+'/'+p:s.encode() for p,s in files.items()}
    payload.update({mod+'/'+p:data for p,data in assets.items()})
    payload[mod+'/descriptor.mod']=descriptor.encode()
    payload[mod+'.mod']=(descriptor+f'path="mod/{mod}"\n').encode()
    payload[mod+'/localisation/ad_v2_l_english.yml']=text.encode('utf-8-sig')
    payload['install.py']=(HERE/'install.py').read_bytes()
    if (HERE/'README.md').exists():payload['README.md']=(HERE/'README.md').read_bytes()
    target=HERE.parent/('isolated' if labs or off else 'dist')
    target.mkdir(exist_ok=True)
    with zipfile.ZipFile(target/(name+'.zip'),'w') as z:
        for p,data in sorted(payload.items()):
            z.writestr(zipfile.ZipInfo(name+'/'+p),data,compress_type=zipfile.ZIP_DEFLATED)
    print(name,len(strings),len(payload))
    return target/(name+".zip")
if __name__=='__main__':
    package('EN',en)
    package('RU',ru)
